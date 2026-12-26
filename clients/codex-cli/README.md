# Codex CLI 接入 302API

[官方站点配置教程](https://302api.com/guides/codex-cli/) · [GPT 模型与价格](https://302api.com/models#vendor-openai) · [获取 API Key](https://dashboard.302api.com/login)

先运行 `codex --version`，再按[接入自检](../../docs/api-test.md)设置 `API_302API_KEY`。确认 Key 可以调用支持 [Responses](https://302api.com/docs#responses) 的 GPT 模型。示例使用 `gpt-6-luna`，可按需修改 [config.toml](config.toml) 的 `model`。

## 用独立配置试一次

在仓库根目录的 Bash 终端执行。脚本会新建一个私有目录，打印其位置并单独启动 Codex。现有 `~/.codex/config.toml` 保持不变。

```bash
(
  set -e
  export API302_KEY="${API_302API_KEY:?请先完成接入自检}"
  workdir=$(mktemp -d "${TMPDIR:-/tmp}/302api-codex.XXXXXXXX")
  export CODEX_HOME="$workdir"
  cp clients/codex-cli/config.toml "$CODEX_HOME/config.toml"
  printf '此次测试的 CODEX_HOME 为 %s\n' "$CODEX_HOME"
  mkdir "$workdir/demo"
  cd "$workdir/demo"
  codex
)
```

用 `/status` 检查当前模型，再发送「只回复 OK，不读取文件，不运行工具」。这会产生调用费用。到[控制台](https://dashboard.302api.com/login)按时间核对用量、模型和扣费。退出后临时环境变量失效，临时目录可能包含会话数据，确认无需保留后可手动删除该目录。

## 合并到已有配置

先备份 `~/.codex/config.toml`（Windows 为 `%USERPROFILE%\.codex\config.toml`，设置了 `CODEX_HOME` 时以它为准）。将[模板](config.toml)的两行顶层配置放在第一个表头之前，再合并 `[model_providers.302api]` 表，已有同名字段时只修改原值。保留自己的其他设置。

`env_key` 填环境变量名 `API302_KEY`，启动前在同一终端运行 `export API302_KEY="$API_302API_KEY"`。请勿将密钥写入 TOML。要恢复旧设置，换回备份并重启客户端。

| 现象 | 处理 |
|---|---|
| 使用了其他服务商 | 检查 `model_provider` 是否为 `302api`，以及 profile 或命令行覆盖 |
| 提示缺少 `API302_KEY` | 确认已在启动 Codex 的终端导出变量，重启已打开的进程 |
| 404 或协议错误 | 地址止于 `/v1`，使用 `wire_api = "responses"`，保持 `supports_websockets = false` 走 SSE |
| HTTP 200 但没有完整回复 | 查看 `incomplete` 或 `error` 和[流式结束状态](https://302api.com/docs#streaming)，核对记录后再决定是否重试 |
