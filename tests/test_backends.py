import json
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer

from contrastruct.backends import AnthropicBackend, BackendError, OpenAIBackend, ReplayBackend, make_backend


class Stub(BaseHTTPRequestHandler):
    seen = []
    status = 200

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        Stub.seen.append({"path": self.path, "headers": {k.lower(): v for k, v in self.headers.items()}, "body": body})
        if self.path.endswith("/messages"):
            payload = {"content": [{"type": "text", "text": '{"ok": true}'}]}
        else:
            payload = {"choices": [{"message": {"content": '{"ok": true}'}}]}
        data = json.dumps(payload).encode()
        self.send_response(Stub.status)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *a):
        pass


class Http(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = HTTPServer(("127.0.0.1", 0), Stub)
        cls.url = f"http://127.0.0.1:{cls.srv.server_port}"
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()
        cls.srv.server_close()

    def setUp(self):
        Stub.seen.clear()
        Stub.status = 200

    def test_anthropic_request_shape_and_key_from_env(self):
        b = AnthropicBackend({"ANTHROPIC_API_KEY": "sk-test", "ANTHROPIC_BASE_URL": self.url, "CONTRASTRUCT_MODEL": "m-1"})
        self.assertEqual(b.complete("gate", "SYS", "USER"), '{"ok": true}')
        r = Stub.seen[0]
        self.assertEqual(r["path"], "/v1/messages")
        self.assertEqual(r["headers"]["x-api-key"], "sk-test")
        self.assertEqual(r["headers"]["anthropic-version"], "2023-06-01")
        self.assertEqual(r["body"]["model"], "m-1")
        self.assertEqual(r["body"]["system"], "SYS")
        self.assertEqual(r["body"]["messages"], [{"role": "user", "content": "USER"}])
        self.assertNotIn("temperature", r["body"])

    def test_openai_compatible_shape(self):
        b = OpenAIBackend({"CONTRASTRUCT_BASE_URL": self.url + "/v1", "CONTRASTRUCT_MODEL": "local", "CONTRASTRUCT_TEMPERATURE": "0"})
        self.assertEqual(b.complete("gate", "SYS", "USER"), '{"ok": true}')
        r = Stub.seen[0]
        self.assertEqual(r["path"], "/v1/chat/completions")
        self.assertNotIn("authorization", set(r["headers"]))
        self.assertEqual(r["body"]["messages"][0], {"role": "system", "content": "SYS"})
        self.assertEqual(r["body"]["temperature"], 0.0)

    def test_a_thinking_block_is_stripped_from_the_reply(self):
        from contrastruct import backends
        self.assertEqual(backends._THINK.sub("", '<think>\nmaybe {"a": 1}\n</think>\n{"ok": true}'), '{"ok": true}')

    def test_extra_body_is_merged_into_the_request(self):
        b = OpenAIBackend({"CONTRASTRUCT_BASE_URL": self.url + "/v1", "CONTRASTRUCT_MODEL": "local",
                           "CONTRASTRUCT_EXTRA_BODY": '{"chat_template_kwargs": {"enable_thinking": false}}'})
        b.complete("gate", "SYS", "USER")
        self.assertEqual(Stub.seen[0]["body"]["chat_template_kwargs"], {"enable_thinking": False})
        self.assertEqual(Stub.seen[0]["body"]["model"], "local")

    def test_http_error_becomes_backend_error(self):
        Stub.status = 500
        b = OpenAIBackend({"CONTRASTRUCT_BASE_URL": self.url, "CONTRASTRUCT_MODEL": "x"})
        with self.assertRaises(BackendError):
            b.complete("gate", "s", "u")


class Config(unittest.TestCase):
    def test_missing_key_never_falls_back_to_a_hardcoded_one(self):
        with self.assertRaises(BackendError):
            AnthropicBackend({})

    def test_openai_needs_url_and_model(self):
        with self.assertRaises(BackendError):
            OpenAIBackend({"CONTRASTRUCT_BASE_URL": "http://x"})

    def test_extra_body_must_be_a_json_object(self):
        base = {"CONTRASTRUCT_BASE_URL": "http://x", "CONTRASTRUCT_MODEL": "m"}
        for bad in ("{oops", "[1]"):
            with self.assertRaises(BackendError):
                OpenAIBackend({**base, "CONTRASTRUCT_EXTRA_BODY": bad})

    def test_unknown_backend(self):
        with self.assertRaises(BackendError):
            make_backend("nope")

    def test_replay_lists_are_consumed_in_order_and_last_repeats(self):
        b = ReplayBackend({"s": [{"n": 1}, {"n": 2}]})
        self.assertEqual([json.loads(b.complete("s", "", "")) for _ in range(3)], [{"n": 1}, {"n": 2}, {"n": 2}])
        with self.assertRaises(BackendError):
            b.complete("missing", "", "")

    def test_no_secret_in_source(self):
        import pathlib
        import re
        for p in pathlib.Path(__file__).resolve().parent.parent.glob("contrastruct/*.py"):
            self.assertIsNone(re.search(r"sk-[A-Za-z0-9]{10,}", p.read_text()), p)


if __name__ == "__main__":
    unittest.main()
