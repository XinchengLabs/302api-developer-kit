# API 连通性检测

也可以[直接用浏览器检测](https://302api.com/guides/api-test/)。无需输入密钥，检查公开目录、网关和鉴权入口。若要确认自己的 Key 可用，请继续下面的命令行检查。

[首次请求测试](https://302api.com/docs#quickstart) · [服务状态](https://302api.com/status/) · [错误码](https://302api.com/docs#errors)

从仓库根目录运行 [doctor.py](../tools/doctor.py)，Python 3.10+ 即可。按顺序测试，遇到错误时可以停在当前步骤。

## 1. 不用 Key 测网络

```bash
export API_302API_BASE_URL=https://api.302api.com/v1
python3 tools/doctor.py --network-only
```

输出 DNS 解析、TCP 连接和 TLS 握手的耗时。此模式不会读取 API Key，也不调用模型。这里测的是本机到 API 入口的连接，模型生成耗时需另测。代理环境下，直连检测和 SDK 的连接路径可能不同。

## 2. 免费查鉴权和可用模型

在[控制台](https://dashboard.302api.com/login)创建 Key。下面使用 Bash，zsh 用户见[环境变量配置](quick-start.md)。

```bash
read -r -s -p '302API Key: ' API_302API_KEY; printf '\n'
export API_302API_KEY
python3 tools/doctor.py
```

默认只查询公开价格和 `GET /v1/models`。列表由 Key 权限决定，价格目录不可用时可能缺少单价。401 先确认密钥是否完整、启用，403 检查模型或来源限制。

## 3. 按需验证对话

**这一步会计费。** 从上一步选择支持 Chat Completions 的模型，以下型号可替换。

```bash
python3 tools/doctor.py --chat gpt-6-luna
```

检查短回复、耗时和请求编号。超时或没有回复时，先核对控制台调用记录，避免重复发送。此测试不覆盖图片、Responses 或 Anthropic 原生接口。

自动化可加 `--json`，成功退出码为 0，检查失败为 1。分享结果前请移除 IP、请求编号和私有模型信息。更多见[问题排查](troubleshooting.md)。
