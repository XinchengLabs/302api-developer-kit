"""通过 302API 的 Chat Completions 调用 Gemini。每次运行会产生调用费用。"""
import argparse
import json
import os

from openai import APIError, OpenAI


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("prompt", nargs="?", default="用一句话解释光合作用。")
    parser.add_argument("--usage-only", action="store_true", help="仅输出模型 ID 和文本用量，方便本地统计")
    args = parser.parse_args()
    key = os.getenv("API_302API_KEY", "").strip()
    model = os.getenv("GEMINI_MODEL_ID", "").strip() or "gemini-3.8-flash"
    if not key:
        parser.exit(1, "请先设置环境变量 API_302API_KEY。\n")
    if not args.prompt.strip():
        parser.error("请输入问题")
    client = OpenAI(api_key=key, base_url="https://api.302api.com/v1", max_retries=0, timeout=90)
    try:
        result = client.chat.completions.create(
            model=model, messages=[{"role": "user", "content": args.prompt}], max_tokens=256,
        )
    except APIError as exc:
        status = getattr(exc, "status_code", None) or "连接或响应异常"
        parser.exit(1, f"调用失败（{status}）。请先核对控制台调用记录，再决定是否重试。\n")
    if not args.usage_only:
        text = result.choices[0].message.content if result.choices else None
        if not text:
            parser.exit(1, "未收到文本，请检查结束原因和控制台调用记录。\n")
        print(text)
    if result.usage is None:
        parser.exit(1, "未返回用量，请到控制台查看。无需重复请求。\n")
    usage = result.usage.model_dump(exclude_none=True)
    if args.usage_only:
        # 只传递计数字段，不转存提示词、回复、请求头或自定义诊断字段。
        counts = {k: usage[k] for k in ("prompt_tokens", "completion_tokens", "total_tokens") if k in usage}
        for name, keys in (("prompt_tokens_details", ("cached_tokens", "cache_write_tokens")),
                           ("completion_tokens_details", ("reasoning_tokens",))):
            if name in usage:
                counts[name] = {k: usage[name][k] for k in keys if k in usage[name]}
        print(json.dumps({"model": model, "usage": counts}))
    else:
        print(f"输入 {result.usage.prompt_tokens}，输出 {result.usage.completion_tokens} Token")


if __name__ == "__main__":
    main()
