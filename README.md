# RootFlowAI API examples

[中文说明](README.zh-CN.md) · [API reference](https://rootflowai.com/docs/api/reference) · [Model prices](https://rootflowai.com/pricing) · [Tool setup](tools.md)

Preview a request and check its token cost with Python 3.10+ and the standard library. The quick start runs offline. No account, SDK or API key required.

```sh
git clone https://github.com/RootFlowAI/api-examples.git
cd api-examples
python3 request.py responses --model example-model --prompt 'Explain a cache hit.'
python3 cost.py responses fixtures/responses.json --rates 2 0.2 2.5 10
```

## Why is the total 0.0106?

The example has 10,000 input tokens, 8,000 of them cached. Only 2,000 are charged at the regular input rate. `--rates` takes **regular input, cache read, cache write, output**, all per million tokens in the same unit. The rates below are illustrative.

```text
component        tokens           cost
input              2000          0.004
cache read         8000         0.0016
cache write           0              0
output              500          0.005
total             10500         0.0106
```

The same usage looks different in Anthropic Messages and OpenAI Chat Completions. Try the other two fixtures, then switch the read to a cache write:

```sh
python3 cost.py chat fixtures/chat.json --rates 2 0.2 2.5 10                   # 0.0106
python3 cost.py messages fixtures/messages.json --rates 2 0.2 2.5 10          # 0.0106
python3 cost.py messages fixtures/messages-write.json --rates 2 0.2 2.5 10    # 0.029
```

`cost.py` reads an entire JSON response or just its `usage` object, from a file or stdin (`-`). It never sends data. Missing cache details are treated as unknown. Use your own group's rates for the same tier and currency. This example assumes one cache write rate and linear text pricing. It does not include tool fees, media, tier changes or rounding. See the [worked example](https://rootflowai.com/docs/blog/api-token-cost-example).

## Choose a protocol

| Mode | Endpoint | Input | Result to inspect |
| --- | --- | --- | --- |
| `models` | `GET /v1/models` | No model needed | `data[].id` |
| `chat` | `POST /v1/chat/completions` | `messages` | `choices[].message` |
| `responses` | `POST /v1/responses` | `input` | `output[]` items |
| `messages` | `POST /v1/messages` | `messages`, `max_tokens` | `content[]` blocks |
| `image` | `POST /v1/images/generations` | `prompt`, `size`, `n` | `data[].url` for [GPT Image 2](https://rootflowai.com/docs/guide/gpt-image-2-token-image-generation) |

```sh
python3 request.py chat --model example-model
python3 request.py messages --model example-model
python3 request.py image --model gpt-image-2 --prompt 'A ceramic mug on a white background.'
```

These are previews. `example-model` is a placeholder. Set `--model` or `ROOTFLOWAI_MODEL` to a model that supports the selected protocol and is available to your key. A model being listed does not mean it supports every endpoint.

## Send a request

Set `ROOTFLOWAI_API_KEY` in your local environment using a [RootFlowAI API key](https://rootflowai.com/docs/guide/api-key). Keep keys and private responses out of commits, logs and issues.

```sh
python3 request.py models --send
```

This checks authentication and lists available models without running inference. **Adding `--send` to a generation command makes one billable request.** The script uses `https://api.rootflowai.com`, prints the returned JSON, and does not follow redirects or retry. For a timeout, check the request log before sending again. For a 401 check the token; for a 403 check model and group access.

For [Claude Code and Codex](tools.md), use the base URL expected by the tool. For image generation and editing workflows see [RootFlowAI Image](https://github.com/RyanWeb31110/rootflowai-image).

Run offline tests with `python3 -m unittest -v`.
