import io, sys, unittest
from pathlib import Path
root = Path(__file__).parents[1]; sys.path.insert(0, str(root))
from duoresearch.anim import answer_height, answer_html, footer_html, header_html, hero_html
from duoresearch.web import MAX_DOCS, Session

EX = root / "examples"
TXT = b"Cassava is a root crop grown widely in Ghana. Cassava can be processed into gari."


class T(unittest.TestCase):
    def test_upload_and_grounded_answer(self):
        s = Session(); self.assertGreater(s.add_file("a.txt", TXT), 0)
        r = s.ask("What is cassava?"); self.assertTrue(r["grounded"]); self.assertIn("[1]", r["answer"])

    def test_refuses_when_not_in_documents(self):
        s = Session(); s.add_file("a.txt", TXT); self.assertFalse(s.ask("Who won the football world cup?")["grounded"])

    def test_rejects_bad_type_size_and_empty(self):
        s = Session()
        with self.assertRaises(ValueError): s.add_file("x.exe", b"MZ")
        with self.assertRaises(ValueError): s.add_file("big.txt", b"a" * (51 * 1024 * 1024))
        with self.assertRaises(ValueError): s.add_file("empty.txt", b"   ")
        with self.assertRaises(ValueError): s.add_file("bad.pdf", b"not a pdf")

    def test_pdf_page_label(self):
        from reportlab.pdfgen import canvas
        buf = io.BytesIO(); c = canvas.Canvas(buf); c.drawString(72, 750, "Aquaponics combines fish farming with growing plants in water."); c.save()
        s = Session(); s.add_file("x.pdf", buf.getvalue()); self.assertEqual(s.ask("What is aquaponics?")["sources"][0]["page"], "p.1")

    def test_document_limit_and_replace(self):
        s = Session()
        for i in range(MAX_DOCS): s.add_file(f"d{i}.txt", TXT)
        with self.assertRaises(ValueError): s.add_file("extra.txt", TXT)
        s.add_file("d0.txt", TXT)

    def test_sessions_are_isolated_and_remove_works(self):
        a, b = Session(), Session(); a.add_file("a.txt", TXT)
        self.assertEqual(b.docs(), []); a.remove("a.txt"); self.assertEqual(a.docs(), [])

    def test_examples_load(self):
        s = Session(); added, skipped = s.add_folder(EX); self.assertEqual(added, 6); self.assertEqual(skipped, [])
        self.assertTrue(s.ask("What is SODIS?")["grounded"])


class Anim(unittest.TestCase):
    def test_hero_and_header(self):
        self.assertIn("Evidence check", hero_html()); self.assertNotIn("@@", hero_html())
        h = header_html(); self.assertIn("Answers from your documents. Cited. Honest. Built by Emmanuel Duodu", h); self.assertNotIn("@@", h)

    def test_footer_lists_real_documents(self):
        s = Session(); s.add_file("notes.txt", TXT)
        f = footer_html(s.docs(), "1.1.0")
        for t in ("References", "Crafted by Emmanuel Duodu", '"notes.txt"', "1.1.0"): self.assertIn(t, f)
        self.assertNotIn("@@", f)

    def test_embedded_data_is_script_safe(self):
        evil = {"answer": "</script><script>alert(1)</script> [1]", "grounded": True, "coverage": 1.0, "mode": "extractive"}
        h = answer_html(evil); self.assertNotIn("</script><script>alert(1)", h); self.assertEqual(h.count("</script>"), 1)
        f = footer_html([{"name": "</script><b>x.txt", "chunks": 1}]); self.assertNotIn("</script><b>x", f)
        self.assertLess(answer_height({"answer": "short"}), answer_height({"answer": "x" * 400}))


if __name__ == "__main__": unittest.main()
