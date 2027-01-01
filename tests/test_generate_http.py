"""The generation run over a real HTTP round trip: an OpenAI-compatible stub server, the openai backend, thinking blocks, the few-shot system prompt."""
import json
import os
import re
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from contrastruct import generate as g
from .helpers import p7_deferral, p7_entendre

SMOKE = json.loads((Path(__file__).resolve().parent.parent / "evals" / "smoke" / "smoke_001.json").read_text(encoding="utf-8"))["records"][:3]
KEYS = {"read": lambda r: {"reading": r["reading"]}, "distinction": lambda r: r["distinction"], "hierarchy": lambda r: r["hierarchy"],
        "entendre_words": lambda r: p7_entendre(r)["entendre_words"], "entendre": lambda r: p7_entendre(r)["entendre"],
        "differance": lambda r: {**r["differance"], **p7_deferral(r)}, "second": lambda r: r["second"], "residue": lambda r: {"residue": r["residue"]}}
SEEN = []


def step_of(user):
    for marker, step in (("Reply: {\"reading\"", "read"), ("Reply: {\"words\"", "entendre_words"), ("Reply: {\"sense_b\"", "entendre"), ("Reply: {\"pair\"", "distinction"), ("Reply: {\"side\"", "hierarchy"),
                         ("Reply: {\"signified\"", "differance"), ("Reply: {\"text\"", "second"), ("Reply: {\"residue\"", "residue")):
        if marker in user:
            return step


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        system, user = body["messages"][0]["content"], body["messages"][1]["content"]
        SEEN.append({"system": system, "extra": body.get("chat_template_kwargs"), "step": step_of(user)})
        r = next(x for x in SMOKE if x["target"][:60] in user)
        out = KEYS[step_of(user)](r["record"])
        aim = re.search(r"^AIM: (hierarchy|reading)$", user, re.M)
        if step_of(user) == "second" and aim:
            out = dict(out, undermines=aim.group(1))
        reply = "<think>let me look at {this}</think>\n" + json.dumps(out)
        data = json.dumps({"choices": [{"message": {"content": reply}}]}).encode()
        self.send_response(200)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *a):
        pass


class Http(unittest.TestCase):
    def test_full_run_over_http(self):
        srv = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        env = {"CONTRASTRUCT_BASE_URL": f"http://127.0.0.1:{srv.server_address[1]}/v1", "CONTRASTRUCT_MODEL": "teacher",
               "CONTRASTRUCT_EXTRA_BODY": json.dumps({"chat_template_kwargs": {"enable_thinking": False}})}
        old = {k: os.environ.get(k) for k in env}
        os.environ.update(env)
        try:
            with tempfile.TemporaryDirectory() as d:
                t = Path(d) / "t.jsonl"
                t.write_text("".join(json.dumps({"id": "A%d" % i, "text": r["target"], "kind": r["kind"], "source": r["source"], "topic": "law_rules"}) + "\n" for i, r in enumerate(SMOKE)))
                SEEN.clear()
                code = g.main(["--targets", str(t), "--out", str(Path(d) / "o"), "--workers", "2", "--fewshot", "2"])
                rep = json.loads((Path(d) / "o" / "report.json").read_text())
            self.assertEqual(code, 0)
            self.assertEqual(rep["overall"], {"n": 3, "accepted": 3, "rate": 1.0})
            self.assertTrue(all(s["extra"] == {"enable_thinking": False} for s in SEEN))
            # the entendre steps have no worked examples in the seeds (p7 adds them; the seeds are p6 records)
            self.assertTrue(all("EXAMPLE TARGET:" in s["system"] for s in SEEN if not (s["step"] or "").startswith("entendre")))
            self.assertEqual(rep["teacher"]["model"], "teacher")
        finally:
            srv.shutdown()
            for k, v in old.items():
                os.environ.pop(k, None) if v is None else os.environ.__setitem__(k, v)


if __name__ == "__main__":
    unittest.main()
