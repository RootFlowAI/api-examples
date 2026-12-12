# RootFlowAI API 接入与费用核算示例

[English](README.md) · [接口参考](https://rootflowai.com/docs/api/reference) · [模型价格](https://rootflowai.com/pricing) · [Claude Code 和 Codex 配置](tools.md)

只需 Python 3.10 或更新版本。下面三步都在本地运行，无需安装依赖、注册账号或填写 API Key。

```sh
git clone https://github.com/RootFlowAI/api-examples.git
cd api-examples
python3 request.py responses --model example-model --prompt '解释一下缓存命中。'
python3 cost.py responses fixtures/responses.json --rates 2 0.2 2.5 10
```

## 为什么一条请求算出来是 0.0106？

这条请求的输入共 10,000 个 Token，其中 8,000 个命中缓存。`--rates` 后依次填写**普通输入、缓存读取、缓存写入、输出**的每百万 Token 单价。以下仅用示例价格，不代表实时报价。

| 项目 | Token 数 | 示例单价 | 本次费用 |
| --- | ---: | ---: | ---: |
| 普通输入 | 2,000 | 2 | 0.0040 |
| 缓存读取 | 8,000 | 0.2 | 0.0016 |
| 缓存写入 | 0 | 2.5 | 0 |
| 输出 | 500 | 10 | 0.0050 |
| 合计 | 10,500 | | **0.0106** |

OpenAI Responses 和 Chat Completions 的输入总数已含缓存读取，要先减去命中部分。Anthropic Messages 把普通输入、缓存读取和缓存写入分开统计，直接取各自字段。把同一笔用量换成另两种格式，再用写入替换读取：

```sh
python3 cost.py chat fixtures/chat.json --rates 2 0.2 2.5 10                # 0.0106
python3 cost.py messages fixtures/messages.json --rates 2 0.2 2.5 10       # 0.0106
python3 cost.py messages fixtures/messages-write.json --rates 2 0.2 2.5 10 # 0.029
```

复算自己的请求时，用完整 JSON 响应或 `usage` 对象替换样例文件。文件名填 `-` 可从标准输入读取。脚本不联网，缺少缓存明细时会提示核对。请按实际分组和会员档位填写同一单位的单价。这里只计算单档线性文本费用，不含多种写入时长、阶梯价、工具费、图片或视频费用。详见[核对 Token 账单](https://rootflowai.com/docs/blog/api-token-cost-example)。

## 按用途选择接口

| 参数 | 请求路径 | 主要字段 | 查看结果 |
| --- | --- | --- | --- |
| `models` | `GET /v1/models` | 无需模型 ID | `data[].id` |
| `chat` | `POST /v1/chat/completions` | `messages` | `choices[].message` |
| `responses` | `POST /v1/responses` | `input` | `output[]` |
| `messages` | `POST /v1/messages` | `messages`、`max_tokens` | `content[]` |
| `image` | `POST /v1/images/generations` | `prompt`、`size`、`n` | [GPT Image 2](https://rootflowai.com/docs/guide/gpt-image-2-token-image-generation) 的 `data[].url` |

```sh
python3 request.py chat --model example-model
python3 request.py messages --model example-model
python3 request.py image --model gpt-image-2 --prompt '白色背景上的陶瓷杯。'
```

以上命令只预览请求。`example-model` 是占位符，实际调用前用 `--model` 或环境变量 `ROOTFLOWAI_MODEL` 指定当前分组支持的完整模型 ID。能列出模型不等于所有协议都能使用它。

## 如何发起请求

按[获取 API Key](https://rootflowai.com/docs/guide/api-key)在本机安全设置环境变量 `ROOTFLOWAI_API_KEY`。请勿在仓库、日志或 Issue 中公开密钥和私人响应内容。

```sh
python3 request.py models --send
```

这条命令只查询模型列表，不会触发模型推理。**给其他四种生成命令加 `--send` 会发送一次真实的付费请求。** 脚本请求 `https://api.rootflowai.com` 并打印返回的 JSON，不跟随跳转，不自动重试。超时后先核对调用日志；401 先查令牌，403 先查分组和模型权限。

[图片生成与编辑工具](https://github.com/RyanWeb31110/rootflowai-image) · [Magpie 配置教程](https://rootflowai.com/docs/tools/magpie)。用 `python3 -m unittest -v` 运行离线测试。
