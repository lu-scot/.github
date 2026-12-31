import unittest
from pathlib import Path
from unittest.mock import patch
from sync import detect, generate, END


class Rules(unittest.TestCase):
    def test_stack_evolves(self):
        repo = Path.cwd()
        self.assertEqual(detect(repo, []), [])
        paths = list(map(Path, ["Cargo.toml", "ios/App.swift", "vendor/package.json"]))
        self.assertEqual(detect(repo, paths), ["rust", "ios"])
        with patch.object(Path, "read_text", return_value='{"dependencies":{"react":"19"}}'):
            result = detect(repo, paths + [Path("package.json"), Path("tsconfig.json")])
        self.assertEqual(result, ["rust", "typescript", "react", "ios"])

    def test_local_section_and_version(self):
        first, cfg = generate("", {}, [])
        first += "Local text\n"
        self.assertEqual(generate(first, cfg, []), (first, cfg))
        second, cfg = generate(first, cfg, ["rust", "svelte", "android"])
        self.assertTrue(second.startswith("version: 2\n"))
        self.assertTrue(second.endswith("Local text\n"))
        self.assertIn("## Svelte", second)
        self.assertNotIn("## Svelte", generate(second, cfg, [])[0])

    def test_refuse_overwrite(self):
        doc, cfg = generate("", {"modules": ["releases"]}, [])
        self.assertIn("## Releases", doc)
        for changed in ("", doc.replace("version:", "wrong:"), doc + END, doc.replace("Lu's", "Changed"), "existing"):
            with self.assertRaises(ValueError):
                generate(changed, cfg, [])
        with self.assertRaises(ValueError):
            generate("", {"modules": ["../other"]}, [])

    def test_command(self):
        import subprocess
        import tempfile
        import sys
        from contextlib import redirect_stdout
        from io import StringIO
        from sync import main
        with tempfile.TemporaryDirectory(prefix="agent-rules-") as folder, redirect_stdout(StringIO()):
            repo = Path(folder)
            subprocess.run(["git", "init", "-q", folder], check=True)
            with patch.object(sys, "argv", ["sync.py", folder]):
                self.assertEqual(main(), 1)
                self.assertFalse((repo / "AGENTS.md").exists())
            with patch.object(sys, "argv", ["sync.py", folder, "--write"]):
                self.assertEqual(main(), 0)
                self.assertEqual(main(), 0)
                (repo / "Cargo.toml").touch()
                subprocess.run(["git", "add", "Cargo.toml"], cwd=repo, check=True)
                self.assertEqual(main(), 0)
                self.assertIn("## Rust", (repo / "AGENTS.md").read_text())
                (repo / "package.json").symlink_to("AGENTS.md")
                with self.assertRaises(ValueError):
                    detect(repo.resolve(), [Path("package.json")])
                (repo / "AGENTS.md").unlink()
                (repo / "AGENTS.md").symlink_to("Cargo.toml")
                with self.assertRaises(ValueError):
                    main()
