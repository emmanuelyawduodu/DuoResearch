import base64, io, json, sys, threading, unittest, urllib.request, urllib.error
from pathlib import Path
root = Path(__file__).parents[1]; sys.path.insert(0, str(root)); sys.path.insert(0, str(root / "eval"))
from duoresearch.index import Index, chunk, terms
from duoresearch.rag import answer
from duoresearch.server import make_server, load_folder
from run_eval import evaluate

EX = root / "examples"  # test fixtures only


class T(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ix = Index(); load_folder(cls.ix, EX)

    def test_chunking_keeps_all_text(self):
        t = " ".join(f"Sentence number {i} is here." for i in range(60))
        self.assertGreater(len(chunk(t)), 1); self.assertIn("number 59", " ".join(chunk(t)))

    def test_stemming_matches_plurals(self):
        self.assertEqual(terms("legumes"), terms("legume"))

    def test_retrieval_finds_right_doc(self):
        self.assertEqual(self.ix.search("why use legumes in crop rotation")[0][0]["doc"], "crop_rotation.txt")

    def test_grounded_answer_has_citation(self):
        a = answer(self.ix, "What temperature range do most vaccines need?")
        self.assertTrue(a["grounded"]); self.assertIn("[1]", a["answer"]); self.assertEqual(a["sources"][0]["doc"], "vaccine_cold_chain.txt")

    def test_refuses_unknown_and_empty_index(self):
        self.assertFalse(answer(self.ix, "Who won the football world cup?")["grounded"]); self.assertFalse(answer(Index(), "anything")["grounded"])

    def test_llm_used_and_fallbacks(self):
        self.assertEqual(answer(self.ix, "What is SODIS?", llm=lambda p: "SODIS uses sunlight. [1]")["mode"], "llm")
        def boom(p): raise RuntimeError("down")
        self.assertEqual(answer(self.ix, "What is SODIS?", llm=boom)["mode"], "extractive")
        self.assertEqual(answer(self.ix, "What is SODIS?", llm=lambda p: "NOT_FOUND")["mode"], "extractive")

    def test_replace_document(self):
        ix = Index(); ix.add("a.txt", b"Cassava is a root crop grown widely in Ghana. Cassava can be processed into gari.")
        self.assertTrue(answer(ix, "What is cassava?")["grounded"])
        ix.add("a.txt", b"Plantain is a staple fruit."); self.assertFalse(answer(ix, "What is cassava?")["grounded"])

    def test_pdf_ingest_with_page(self):
        from reportlab.pdfgen import canvas
        buf = io.BytesIO(); c = canvas.Canvas(buf); c.drawString(72, 750, "Aquaponics combines fish farming with growing plants in water."); c.save()
        ix = Index(); self.assertGreater(ix.add("x.pdf", buf.getvalue()), 0)
        r = answer(ix, "What is aquaponics?"); self.assertTrue(r["grounded"]); self.assertEqual(r["sources"][0]["page"], "p.1")

    def test_unsupported_type(self):
        with self.assertRaises(ValueError): Index().add("x.exe", b"MZ")

    def test_eval_regression(self):
        m = evaluate(); self.assertGreaterEqual(m["hit@3"], 0.9); self.assertEqual(m["refusal_rate"], 1.0)

    def test_http_api_and_ui(self):
        s = make_server(0, EX); port = s.server_address[1]; threading.Thread(target=s.serve_forever, daemon=True).start()
        def post(p, d): return json.load(urllib.request.urlopen(urllib.request.Request(f"http://127.0.0.1:{port}{p}", json.dumps(d).encode())))
        self.assertTrue(post("/api/ask", {"question": "What is SODIS?"})["grounded"])
        self.assertEqual(post("/api/upload", {"name": "../../evil.txt", "data": base64.b64encode(b"Hello world fact here.").decode()})["name"], "evil.txt")
        with self.assertRaises(urllib.error.HTTPError): post("/api/ask", {"question": ""})
        html = urllib.request.urlopen(f"http://127.0.0.1:{port}/").read().decode()
        self.assertIn("Crafted by Emmanuel Duodu", html); self.assertIn('rel="icon"', html); self.assertNotIn("demo", html.lower()); s.shutdown()


if __name__ == "__main__": unittest.main()
