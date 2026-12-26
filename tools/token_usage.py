"""按模型汇总本地文本响应的最终用量。仅使用标准库，无需 Key。"""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "billing-calculator"))
from calculator import CalculationError, load_json, normalize_usage  # noqa: E402


def summarize(record):
    if not isinstance(record, dict) or not isinstance(record.get("usage"), dict):
        raise ValueError("需要包含 usage 的单次最终响应")
    model = record.get("model_id") or record.get("model")
    if not isinstance(model, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._:/-]{0,127}", model):
        raise ValueError("缺少有效 model 或 model_id")
    if record.get("object") not in (None, "chat.completion", "response") or record.get("type") not in (None, "message"):
        raise ValueError("请使用完整的最终响应，勿传入流式事件")
    usage = record["usage"]
    fmt = record.get("usage_format")
    if fmt is None:
        if record.get("type") == "message":
            fmt = "anthropic"
        elif "prompt_tokens" in usage:
            fmt = "openai-chat"
        elif record.get("object") == "response" or "input_tokens_details" in usage:
            fmt = "openai-responses"
    if fmt not in ("openai-chat", "openai-responses", "anthropic"):
        raise ValueError("请指定 usage_format 为 openai-chat、openai-responses 或 anthropic")
    # SDK 序列化时可能把未报告的可选明细写成 null。
    fields = {k: v for k, v in usage.items() if v is not None}
    for name in ("prompt_tokens_details", "completion_tokens_details", "input_tokens_details",
                 "output_tokens_details", "cache_creation"):
        if isinstance(fields.get(name), dict):
            fields[name] = {k: v for k, v in fields[name].items() if v is not None}
    counts = normalize_usage(fields, fmt)
    written = sum(counts[k] for k in ("cache_write", "cache_write_5m", "cache_write_1h"))
    return model, dict(requests=1, input=counts["input_total"], cache_read=counts["cache_read"],
                       cache_write=written, output=counts["output"], total=counts["input_total"] + counts["output"])


def aggregate(stream, jsonl):
    models = defaultdict(Counter)
    total = Counter()
    records = enumerate(stream, 1) if jsonl else [(1, stream.read())]
    for line, text in records:
        if not text.strip():
            continue
        try:
            model, row = summarize(load_json(text))
        except CalculationError as exc:
            raise ValueError(f"第 {line} 条输入校验失败（{exc.code}），请检查最终用量或明细字段") from None
        except ValueError as exc:
            raise ValueError(f"第 {line} 条输入无效（{exc}）") from None
        models[model].update(row)
        total.update(row)
    if not models:
        raise ValueError("没有可统计的记录")
    return {"models": dict(models), "total": total}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", help="UTF-8 JSON 文件，使用 - 从标准输入读取")
    parser.add_argument("--jsonl", action="store_true", help="每行一条独立请求的最终响应")
    parser.add_argument("--json", action="store_true", help="输出 JSON")
    args = parser.parse_args()
    try:
        if args.file == "-":
            report = aggregate(sys.stdin, args.jsonl)
        else:
            with open(args.file, encoding="utf-8-sig") as source:
                report = aggregate(source, args.jsonl)
    except (OSError, UnicodeError):
        parser.exit(2, "无法读取文件，请检查路径、权限和 UTF-8 编码。\n")
    except ValueError as exc:
        parser.exit(2, f"{exc}\n")
    if args.json:
        print(json.dumps(report))
        return
    print("模型\t请求数\t输入\t其中缓存读\t其中缓存写\t输出\t总计")
    for model, row in [*report["models"].items(), ("合计", report["total"])]:
        print(model, row["requests"], row["input"], row["cache_read"], row["cache_write"],
              row["output"], row["total"], sep="\t")


if __name__ == "__main__":
    main()
