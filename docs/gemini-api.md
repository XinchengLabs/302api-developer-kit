# Gemini API 的 Python 调用示例

[Gemini 模型与价格](https://302api.com/models#vendor-google) · [接口对照](https://302api.com/docs#model-routes) · [示例源码](../examples/python/gemini_chat.py)

在 302API 上，`gemini-3.8-flash` 通过 OpenAI 兼容的 `POST /v1/chat/completions` 接入。要用 Gemini 原生接口生成图片，请另看[原生接口与适用型号](https://302api.com/docs#gemini-native)。

## 发一个短问题

先在仓库根目录完成[鉴权检查](api-test.md)，在同一个终端安装依赖。每次执行 `gemini_chat.py` 都会发起一次计费请求。

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
export GEMINI_MODEL_ID=gemini-3.8-flash
python examples/python/gemini_chat.py "用一句话说明月相为什么会变化。"
```

终端先显示回复，再列出输入和输出 Token。脚本关闭 SDK 自动重试，设置 256 个输出 Token 的预算。换模型前请确认协议和 Key 权限。

## 只看用量

如只需要统计，可用下面的命令**替代**上面的最后一行。运行两条命令会调用两次。管道只传递模型 ID 与计数，不保存对话。

```bash
python examples/python/gemini_chat.py --usage-only | python tools/token_usage.py -
```

如果未返回完整用量，先到控制台查看记录。想免费体验统计功能，可运行[本地示例](token-usage.md)。
