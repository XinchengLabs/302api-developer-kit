# Claude Code 接入 302API

[图文教程与 PowerShell 配置](https://302api.com/guides/claude-code/) · [Claude 模型与价格](https://302api.com/models#vendor-anthropic) · [获取 API Key](https://dashboard.302api.com/login)

先安装 Claude Code，运行 `claude --version` 确认客户端可用。按[接入自检](../../docs/api-test.md)配置 `API_302API_KEY`，确认 Key 可访问下方主模型及后台模型。受限 Key 请把映射换成已授权且支持 Anthropic Messages 的 Claude 型号。

## 在当前终端试用

在同一个 Bash 终端执行。括号内的变量只在本次启动时生效，不改写已有配置文件。建议在无敏感文件的空目录试用。

```bash
(
  unset ANTHROPIC_AUTH_TOKEN
  export ANTHROPIC_BASE_URL=https://api.302api.com
  export ANTHROPIC_API_KEY="${API_302API_KEY:?请先完成接入自检}"
  export ANTHROPIC_DEFAULT_OPUS_MODEL=claude-opus-5-6
  export ANTHROPIC_DEFAULT_SONNET_MODEL=claude-sonnet-5-6
  export ANTHROPIC_DEFAULT_HAIKU_MODEL=claude-haiku-5-5
  claude --model "$ANTHROPIC_DEFAULT_SONNET_MODEL"
)
```

## 核对一次调用

1. 如客户端询问是否使用检测到的 API Key，确认来源后选择使用。用 `/model` 核对当前模型。
2. 发送「只回复 OK，不调用工具」。模型调用会计费，客户端后台任务也可能发起请求。
3. 到[控制台](https://dashboard.302api.com/login)按时间查看模型与费用。退出会话后，本次临时映射随子 Shell 结束。

| 现象 | 排查方法 |
|---|---|
| 401 或仍使用原来的账号 | 检查用户、项目配置中的认证变量及已登录状态，重启客户端再查 |
| 404 | 根地址只填 `https://api.302api.com`，客户端会补上 `/v1/messages` |
| 主任务可用，后台任务报模型无权限 | 检查 Opus、Sonnet 和 Haiku 三项映射与 Key 的授权范围 |
| 切换模型后出现思考签名错误 | 另开新会话测试，避免重放其他服务生成的思考块 |

如需长期使用，按官网教程将地址和模型映射合并进现有设置，密钥放在环境变量或密钥管理器中。此配置使用第三方 API 计费，不包含 Anthropic 订阅权益。
