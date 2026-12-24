"""Regression tests for the HTML SEO audit."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from seo_audit import audit


class AuditTests(unittest.TestCase):
    def test_valid_page(self):
        result = audit("""<html lang="bn"><head>
        <title>SEO &amp; ওয়েব</title>
        <meta name="description" content="A useful description">
        <meta name="viewport" content="width=device-width">
        <link rel="canonical" href="https://example.org/">
        </head><body><h1>Heading</h1><img src="x" alt=""></body></html>""")
        self.assertEqual(result["titles"], ["SEO & ওয়েব"])
        self.assertEqual(result["language"], "bn")
        self.assertEqual(result["issues"], [])

    def test_empty_metadata(self):
        result = audit('<title>  </title><meta name="description" content="">')
        self.assertIn("Missing or empty title", result["issues"])
        self.assertIn("Missing or empty meta description", result["issues"])

    def test_multiple_metadata(self):
        result = audit("""<title>One</title><title>Two</title>
        <meta name="description" content="One">
        <meta name="description" content="Two">
        <link rel="canonical" href="/a"><link rel="canonical" href="/b">""")
        for issue in ("Multiple title elements", "Multiple meta descriptions",
                      "Multiple canonical declarations"):
            self.assertIn(issue, result["issues"])

    def test_case_insensitivity_and_noindex(self):
        result = audit('<META NAME="GOOGLEBOT" CONTENT="NOFOLLOW, NOINDEX">')
        self.assertIn("Noindex directive found; verify intent", result["issues"])

    def test_none_directive(self):
        self.assertIn("Noindex directive found; verify intent",
                      audit('<meta name="robots" content="none">')["issues"])

    def test_image_attributes(self):
        result = audit('<img src="a" alt=""><img src="b" alt="Label"><img src="c">')
        self.assertEqual(result["images"], 3)
        self.assertEqual(result["missing_alt"], 1)

    def test_canonical_rel_token(self):
        result = audit('<link rel="alternate CANONICAL" href="/canonical">')
        self.assertEqual(result["canonicals"], ["/canonical"])

    def test_script_contents_ignored(self):
        result = audit('<script>let example = "<h1>Fake</h1>";</script>')
        self.assertEqual(result["h1_count"], 0)

    def test_multi_file_cli(self):
        script = Path(__file__).with_name("seo_audit.py")
        with tempfile.TemporaryDirectory() as folder:
            good = Path(folder) / "sample.html"
            good.write_text("<title>Test</title>", encoding="utf-8-sig")
            missing = Path(folder) / "missing.html"
            result = subprocess.run(
                [sys.executable, str(script), str(good), str(missing)],
                capture_output=True, text=True, check=False,
            )
            rows = json.loads(result.stdout)
            self.assertEqual(result.returncode, 1)
            self.assertEqual(rows[0]["titles"], ["Test"])
            self.assertIn("error", rows[1])

    def test_cli_without_files(self):
        script = Path(__file__).with_name("seo_audit.py")
        result = subprocess.run([sys.executable, str(script)],
                                capture_output=True, text=True, check=False)
        self.assertEqual(result.returncode, 2)


if __name__ == "__main__":
    unittest.main()
