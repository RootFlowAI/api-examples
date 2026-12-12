"""Preview a RootFlowAI request, or send one request with --send. Python 3.10+."""

import argparse
import http.client
import json
import os
import sys


HOST = "api.rootflowai.com"
ROUTES = {
    "models": "/v1/models",
    "chat": "/v1/chat/completions",
    "responses": "/v1/responses",
    "messages": "/v1/messages",
    "image": "/v1/images/generations",
}


def build_request(protocol, model, prompt):
    headers = {"Accept": "application/json"}
    if protocol == "models":
        return "GET", ROUTES[protocol], headers, None

    headers["Content-Type"] = "application/json"
    body = {"model": model}
    if protocol == "responses":
        body["input"] = prompt
    elif protocol == "image":
        body.update(prompt=prompt, n=1, size="1024x1024")
    else:
        body["messages"] = [{"role": "user", "content": prompt}]
        if protocol == "messages":
            headers["anthropic-version"] = "2023-06-01"
            body["max_tokens"] = 256
    return "POST", ROUTES[protocol], headers, body


def send_once(method, path, headers, body, key):
    # No redirects or automatic retries: a timed-out generation can still be billed.
    content = None if body is None else json.dumps(body, ensure_ascii=False).encode()
    conn = http.client.HTTPSConnection(HOST, timeout=900 if path == ROUTES["image"] else 120)
    try:
        conn.request(method, path, content, {**headers, "Authorization": f"Bearer {key}"})
        response = conn.getresponse()
        if not 200 <= response.status < 300:
            request_id = response.getheader("x-request-id", "unavailable")
            raise RuntimeError(f"HTTP {response.status}; request ID: {request_id}")
        return json.load(response)
    finally:
        conn.close()


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("protocol", choices=ROUTES)
    cli.add_argument("--model", default=os.getenv("ROOTFLOWAI_MODEL"), help="Exact model ID from your group")
    cli.add_argument("--prompt", default="Describe a sunrise over the sea in one sentence.")
    cli.add_argument("--send", action="store_true", help="Make one live request. Generation incurs charges.")
    args = cli.parse_args()
    if args.protocol != "models" and not (args.model or "").strip():
        cli.error("Provide --model or set ROOTFLOWAI_MODEL")
    method, path, headers, body = build_request(args.protocol, args.model, args.prompt)
    if not args.send:
        print(f"Preview only: {method} https://{HOST}{path}")
        print(json.dumps({"headers": headers, "body": body}, indent=2, ensure_ascii=False))
        return

    key = os.getenv("ROOTFLOWAI_API_KEY", "").strip()
    if not key or not key.isascii() or not key.isprintable():
        cli.error("Set ROOTFLOWAI_API_KEY to a valid token in your local environment")
    try:
        data = send_once(method, path, headers, body, key)
    except (OSError, http.client.HTTPException, ValueError, RuntimeError) as error:
        reason = str(error) if isinstance(error, RuntimeError) else type(error).__name__
        sys.exit(f"{reason}. No retry sent. Check the request log before retrying.")
    print(json.dumps(data, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
