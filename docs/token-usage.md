# 本地 Token 统计工具

调用前可用[在线 Token 计算器](https://302api.com/guides/token-counter/)在浏览器本地按 o200k_base 分词，并将数量带到成本计算器。调用后可按下文统计实际返回的用量。

[用量字段说明](https://302api.com/docs#usage) · [模型价格](https://302api.com/models) · [工具源码](../tools/token_usage.py)

用 Python 3.10+ 按模型汇总文本请求的最终 `usage`。整个统计过程在本机完成，无需 Key 或第三方库。适用于调用后的用量核对，不能从一段尚未发送的文字推算 Token。

## 先用三条虚构记录试算

在仓库根目录执行以下任一命令。

```bash
python3 tools/token_usage.py --jsonl tools/sample-usage.jsonl
python3 tools/token_usage.py --json billing-calculator/examples/gpt-long-context.json
```

第一条命令读取[示例数据](../tools/sample-usage.jsonl)，应得到下表。缓存读写是输入的子项。

| 模型 | 请求数 | 输入 | 其中缓存读 | 其中缓存写 | 输出 | 总计 |
|---|---:|---:|---:|---:|---:|---:|
| demo-chat | 2 | 150 | 80 | 0 | 40 | 190 |
| demo-claude | 1 | 70 | 40 | 10 | 5 | 75 |
| 合计 | 3 | 220 | 120 | 10 | 45 | 265 |

## 换成自己的数据

单条 JSON 用 `python3 tools/token_usage.py usage.json`，多条用 `--jsonl` 并保证每行一笔。用 `-` 可读标准输入，例如[只传用量的 Gemini 示例](gemini-api.md)。建议仅保留以下字段，文件存放在仓库外。

```json
{
  "model": "demo-chat",
  "usage_format": "openai-chat",
  "usage": {"prompt_tokens": 100, "completion_tokens": 30, "total_tokens": 130}
}
```

| 协议 | `usage_format` | 统计方式 |
|---|---|---|
| Chat Completions | `openai-chat` | `prompt_tokens` 加 `completion_tokens`，缓存命中和推理已包含在相应计数里 |
| Responses | `openai-responses` | `input_tokens` 加 `output_tokens`，保留 `object: response` 可自动识别 |
| Anthropic Messages | `anthropic` | 普通输入加缓存读取和写入，再加输出。保留 `type: message` 可自动识别。写入总量与时长明细只算一次 |

仅有 `input_tokens` 和 `output_tokens` 时应写明协议。未提供的可选缓存明细显示为 0，不能据此判断是否命中。每次请求只放一份最终用量，工具不对重复行去重。不要传入 SSE、流式累计片段、图片或音频用量。缺少必要计数、合计冲突或包含不支持的用量项时会中止，退出码为 2。

需要计算费用时，把每笔原始用量和对应价格分别交给[成本计算器](../billing-calculator/README.md)。汇总 Token 不能反映每笔请求的单价和长上下文倍率。
