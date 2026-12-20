import sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from validate_repo import validate

class ValidateRepoTests(unittest.TestCase):
    def _repo(self, files):
        d = tempfile.TemporaryDirectory(); root = Path(d.name)
        for name, content in files.items():
            p = root / name; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(content)
        self.addCleanup(d.cleanup); return root
    def test_clean_repo_passes(self):
        root = self._repo({"a.json": "{}", "b.py": "x = 1\n", "README.md": "[a](a.json)\n"})
        counts, errors = validate(root); self.assertEqual(errors, []); self.assertEqual(counts["json"], 1)
    def test_bad_json_fails(self):
        _, errors = validate(self._repo({"a.json": "{nope"})); self.assertTrue(any("invalid JSON" in e for e in errors))
    def test_broken_link_fails(self):
        _, errors = validate(self._repo({"README.md": "[x](missing.md)\n"})); self.assertTrue(any("broken local link" in e for e in errors))
    def test_bad_python_fails(self):
        _, errors = validate(self._repo({"b.py": "def broken(:\n"})); self.assertTrue(any("python compile" in e for e in errors))
    def test_real_repo_passes(self):
        _, errors = validate(Path(__file__).resolve().parents[1]); self.assertEqual(errors, [])

if __name__ == "__main__":
    unittest.main()
