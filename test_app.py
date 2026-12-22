import io
import tempfile
import unittest
from pathlib import Path
from app import app
from recognition import cosine, vectors, questions


class StudyTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        app.config.update(TESTING=True, DATABASE=Path(folder.name) / "test.db")
        self.client = app.test_client()

    def test_demo(self):
        page = self.client.post("/", data={"action":"demo"}, follow_redirects=True)
        self.assertEqual(page.status_code, 200)
        self.assertIn("<b>3</b>Similar pairs", page.text)
        self.assertIn("<b>60</b>Marks found", page.text)
        csv = self.client.get("/report.csv").text
        self.assertEqual(len(csv.splitlines()), 11)
        self.assertIn("Notes_PR.pdf p.2", csv)
        self.assertIn("Density estimation", csv)
        self.assertIn("<b>2</b>Similar pairs", self.client.get("/?limit=99").text)

    def test_import_and_remove(self):
        self.client.post("/", data={"action":"demo"})
        data = {"action":"add", "kind":"Paper", "body":"",
                "file":(io.BytesIO(b"1. Explain graphs [7]"), "mine.txt")}
        self.client.post("/", data=data)
        self.client.post("/", data={"action":"clear_demo"})
        self.assertIn("Explain graphs", self.client.get("/").text)
        self.client.post("/", data={"action":"remove", "name":"mine.txt"})
        self.assertNotIn("Explain graphs", self.client.get("/").text)

    def test_wrapped_question(self):
        self.assertEqual(list(questions("Exam\nQ1. Define\nPCA (4 marks)")), [("Define PCA",4)])

    def test_similarity(self):
        a, b, c = vectors(["KNN", "k nearest neighbour", "DFT"])
        self.assertAlmostEqual(cosine(a, b), 1)
        self.assertEqual(cosine(a, c), 0)
