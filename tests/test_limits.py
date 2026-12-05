import base64, json, sys, threading, unittest, urllib.error, urllib.request
from pathlib import Path
from unittest import mock
root = Path(__file__).parents[1]; sys.path.insert(0, str(root))
from duoresearch import server, web
from duoresearch.web import MB, Session

LINE = b"Cassava is a root crop grown widely in Ghana. "


def text(n_bytes): return (LINE * (n_bytes // len(LINE) + 1))[:n_bytes]


class WebLimits(unittest.TestCase):
    def test_defaults_are_50_and_100(self):
        self.assertEqual((web.MAX_FILE_MB, web.MAX_TOTAL_MB), (50, 100))

    def test_per_file_limit_boundary(self):
        with mock.patch.object(web, "MAX_FILE_MB", 1):
            s = Session(); self.assertGreater(s.add_file("ok.txt", text(MB)), 0)
            with self.assertRaises(ValueError) as e: s.add_file("big.txt", text(MB + 1))
            self.assertIn("1 MB", str(e.exception))

    def test_default_limit_rejects_just_over_50_mb(self):
        with self.assertRaises(ValueError): Session().add_file("big.txt", b"a" * (50 * MB + 1))

    def test_total_limit_and_removal_frees_space(self):
        with mock.patch.object(web, "MAX_FILE_MB", 1), mock.patch.object(web, "MAX_TOTAL_MB", 2):
            s = Session(); s.add_file("a.txt", text(MB)); s.add_file("b.txt", text(MB))
            with self.assertRaises(ValueError): s.add_file("c.txt", text(1000))
            s.remove("a.txt"); self.assertAlmostEqual(s.used_mb(), 1.0, places=2); s.add_file("c.txt", text(1000))
            s.add_file("b.txt", text(MB))   # replacing a document does not count twice

    def test_env_override(self):
        with mock.patch.dict("os.environ", {"DUO_MAX_FILE_MB": "200", "DUO_MAX_TOTAL_MB": "abc"}):
            self.assertEqual(web._mb("DUO_MAX_FILE_MB", 50), 200); self.assertEqual(web._mb("DUO_MAX_TOTAL_MB", 100), 100)


class LocalLimit(unittest.TestCase):
    def test_http_upload_limit_and_message(self):
        s = server.make_server(0, None); port = s.server_address[1]; threading.Thread(target=s.serve_forever, daemon=True).start()
        def post(d):
            return urllib.request.urlopen(urllib.request.Request(f"http://127.0.0.1:{port}/api/upload", json.dumps(d).encode()))
        try:
            self.assertEqual(server.MAX_FILE_MB, 100)
            with mock.patch.object(server, "MAX_FILE_MB", 1):
                ok = json.load(post({"name": "ok.txt", "data": base64.b64encode(text(MB // 2)).decode()})); self.assertGreater(ok["chunks"], 0)
                with self.assertRaises(urllib.error.HTTPError) as e: post({"name": "big.txt", "data": base64.b64encode(text(3 * MB)).decode()})
                self.assertEqual(e.exception.code, 413); self.assertIn("1 MB", json.load(e.exception)["error"])
            self.assertGreater(server.max_body(), 100 * MB * 4 // 3)   # a 100 MB file fits once base64 is added
        finally:
            s.shutdown()


if __name__ == "__main__": unittest.main()
