import json, os, tempfile, unittest
from tools.wayback_crawl import crawl

PAGE = ("<html><head><title>x</title><script>var a=1;</script></head><body><p>Nobody doubts it. The plain sense of the word is taken for granted, and "
        "then the author, unwittingly, writes the very sentence that unsettles it.</p></body></html>")

class Fake:
    def __call__(self, url):
        if "cdx" in url: return json.dumps([["timestamp", "original", "digest"], ["20150101000000", "http://e.org/a", "D"]])
        return PAGE

class T(unittest.TestCase):
    def test_text_strips_script(self):
        t = crawl.html_to_text(PAGE); self.assertNotIn("var a", t); self.assertIn("Nobody doubts it.", t)

    def test_pipeline_offline(self):
        with tempfile.TemporaryDirectory() as d:
            sp = os.path.join(d, "s.json"); open(sp, "w").write(json.dumps({"seeds": [{"id": "s", "url": "http://e.org/a", "source_type": "primary"}]}))
            crawl.fetch(sp, d, delay=0, getter=Fake())
            res = crawl.scan(d)
            self.assertEqual({r["row"] for r in res}, {"SIGNIFIED", "BETRAYAL"})
            for r in res:
                self.assertLessEqual(len(r["quote"].split()), 40); self.assertEqual(r["status"], "candidate_unreviewed")
            self.assertTrue(crawl.report(d))

if __name__ == "__main__": unittest.main()
