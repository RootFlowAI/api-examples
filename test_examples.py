"""Offline checks: python3 -m unittest -v"""

import io
import json
import os
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

import cost
import request


class CostTest(unittest.TestCase):
    def test_reference_receipts(self):
        for fixture, expected in [("responses", "0.0106"), ("chat", "0.0106"),
                                  ("messages", "0.0106"), ("messages-write", "0.029")]:
            with self.subTest(fixture=fixture):
                path = Path(__file__).with_name("fixtures") / (fixture + ".json")
                cli = ["cost.py", fixture.split("-")[0], str(path), "--rates", "2", "0.2", "2.5", "10"]
                with patch.object(sys, "argv", cli), redirect_stdout(io.StringIO()) as out:
                    cost.main()
                self.assertEqual(out.getvalue().split()[-1], expected)

    def test_missing_or_inconsistent_usage(self):
        usage = {"input_tokens": 20, "output_tokens": 4}
        for details in [None, {}, {"cached_tokens": 21}, {"cached_tokens": -1}, {"cached_tokens": True}]:
            with self.subTest(details=details), self.assertRaises(ValueError):
                cost.tokens("responses", {"usage": {**usage, "input_tokens_details": details}})


@patch.dict(os.environ, {"ROOTFLOWAI_API_KEY": "test-only", "ROOTFLOWAI_MODEL": "test-model"}, clear=True)
@patch("request.http.client.HTTPSConnection")
class RequestTest(unittest.TestCase):
    def test_all_previews_stay_offline(self, connection):
        for mode in ["models", "chat", "responses", "messages", "image"]:
            with patch.object(sys, "argv", ["request.py", mode]), redirect_stdout(io.StringIO()) as out:
                request.main()
            self.assertNotIn("test-only", out.getvalue())
        connection.assert_not_called()

    def test_utf8_messages(self, connection):
        client = connection.return_value
        client.getresponse.return_value = io.BytesIO(b'{"content":[]}')
        client.getresponse.return_value.status = 200
        cli = ["request.py", "messages", "--send", "--prompt", "你好"]
        with patch.object(sys, "argv", cli), redirect_stdout(io.StringIO()) as out:
            request.main()
        method, path, body, headers = client.request.call_args.args
        self.assertEqual((method, path), ("POST", "/v1/messages"))
        self.assertEqual(headers["anthropic-version"], "2023-06-01")
        self.assertEqual(json.loads(body)["messages"][0]["content"], "你好")
        self.assertEqual(json.loads(out.getvalue()), {"content": []})

    def test_timeout_does_not_resubmit(self, connection):
        client = connection.return_value
        client.getresponse.side_effect = TimeoutError()
        with patch.object(sys, "argv", ["request.py", "image", "--send"]):
            with self.assertRaisesRegex(SystemExit, "No retry"):
                request.main()
        client.request.assert_called_once()
        client.close.assert_called_once()

    def test_missing_credentials_stop_before_connecting(self, connection):
        with patch.dict(os.environ, {}, clear=True), redirect_stderr(io.StringIO()):
            with patch.object(sys, "argv", ["request.py", "models", "--send"]), self.assertRaises(SystemExit):
                request.main()
        connection.assert_not_called()
