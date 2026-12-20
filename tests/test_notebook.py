"""Tes notebook analisis: Run All tidak boleh membuka internet.

Jalankan: .\\.venv\\Scripts\\python.exe -m unittest discover tests -v
"""
import json
import unittest
from pathlib import Path

FILE = Path(__file__).resolve().parents[1] / "notebook" / "analisis_kurs_sentimen_2026.ipynb"


class TesNotebook(unittest.TestCase):
    def test_run_all_tidak_membuka_internet(self):
        sel = ["".join(c["source"]) for c in json.loads(FILE.read_text(encoding="utf-8"))["cells"] if c["cell_type"] == "code"]
        # Notebook hanya membaca file. Pengambilan data dijalankan dari terminal dengan izin Ilham.
        for kata in ["01_crawling", "requests", "urllib", "subprocess", "ambil_penuh"]:
            self.assertFalse([s for s in sel if kata in "\n".join(b for b in s.splitlines() if "belum_ada(" not in b)], kata)


if __name__ == "__main__":
    unittest.main()
