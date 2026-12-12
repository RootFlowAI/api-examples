# Claude Code and Codex · 编程工具配置

[English quick start](README.md) · [中文快速开始](README.zh-CN.md)

| Tool | Base URL | Protocol | Guide |
| --- | --- | --- | --- |
| Claude Code | `https://api.rootflowai.com` | Messages | [配置与排错](https://rootflowai.com/docs/tools/claude-code) |
| Codex | `https://api.rootflowai.com/v1` | Responses | [配置与排错](https://rootflowai.com/docs/tools/codex) |

Use a terminal with `ROOTFLOWAI_API_KEY` already set. `python3 request.py models --send` makes a read-only request. Pick a model supported by both your key and the target protocol. The first actual task can incur charges.

在已设置 `ROOTFLOWAI_API_KEY` 的终端中，先用 `python3 request.py models --send` 查询可见模型，再到[价格页](https://rootflowai.com/pricing)核对模型和分组。查询模型不调用推理，发送任务会产生费用。

## Claude Code

Choose a Messages model by its full ID. In Bash, pass credentials to this process only:

将 `ROOTFLOWAI_MODEL` 设为支持 Messages 的完整模型 ID。在 Bash 里用下面的命令启动，只对本次进程设置地址和认证。运行 `/status` 确认地址。

```bash
ANTHROPIC_BASE_URL=https://api.rootflowai.com \
ANTHROPIC_AUTH_TOKEN="${ROOTFLOWAI_API_KEY:?Set ROOTFLOWAI_API_KEY}" \
claude --model "${ROOTFLOWAI_MODEL:?Set ROOTFLOWAI_MODEL}"
```

## Codex

Merge this example into `~/.codex/config.toml`. Replace `example-model` with an ID supporting Responses. Use the local environment variable instead of storing a key in the file.

将下方配置合入 `~/.codex/config.toml`，保留原有配置。把 `example-model` 换成支持 Responses 的模型 ID。`env_key` 填环境变量**名称**，不填密钥本身。已有同名配置段时请修改原段。

```toml
[model_providers.rootflowai]
name = "RootFlowAI"
base_url = "https://api.rootflowai.com/v1"
wire_api = "responses"
env_key = "ROOTFLOWAI_API_KEY"

[profiles.rootflowai]
model_provider = "rootflowai"
model = "example-model"
```

Start with `codex --profile rootflowai`. This leaves your default profile unchanged. 检查 `/status` 中的模型和提供方。若请求路径出现 `/v1/v1`，检查工具是否已自动拼接了 `/v1`。
