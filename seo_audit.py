"""Audit SEO signals in local HTML without network access or dependencies."""
import argparse
import json
from html.parser import HTMLParser
from pathlib import Path


class PageParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.titles = []
        self.in_title = False
        self.descriptions = []
        self.canonicals = []
        self.robots = []
        self.h1_count = 0
        self.images = 0
        self.missing_alt = 0
        self.language = ""
        self.viewport = False

    def handle_starttag(self, tag, attrs):
        a = {key: value or "" for key, value in attrs}
        if tag == "title":
            self.titles.append("")
            self.in_title = True
        elif tag == "html":
            self.language = a.get("lang", "").strip()
        elif tag == "meta":
            name = a.get("name", "").strip().lower()
            content = a.get("content", "").strip()
            if name == "description":
                self.descriptions.append(content)
            elif name in ("robots", "googlebot"):
                self.robots.append(content)
            elif name == "viewport":
                self.viewport = bool(content)
        elif tag == "link" and "canonical" in a.get("rel", "").lower().split():
            self.canonicals.append(a.get("href", "").strip())
        elif tag == "h1":
            self.h1_count += 1
        elif tag == "img":
            self.images += 1
            if "alt" not in a:
                self.missing_alt += 1

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False

    def handle_data(self, data):
        if self.in_title:
            self.titles[-1] += data


def audit(html):
    page = PageParser()
    page.feed(html)
    page.close()
    titles = [" ".join(t.split()) for t in page.titles]
    issues = []
    if not any(titles):
        issues.append("Missing or empty title")
    if len(titles) > 1:
        issues.append("Multiple title elements")
    if not any(page.descriptions):
        issues.append("Missing or empty meta description")
    if len(page.descriptions) > 1:
        issues.append("Multiple meta descriptions")
    if not any(page.canonicals):
        issues.append("Canonical URL not declared; review whether needed")
    if len(page.canonicals) > 1:
        issues.append("Multiple canonical declarations")
    if any("noindex" in value.lower().replace(",", " ").split()
           or "none" in value.lower().replace(",", " ").split()
           for value in page.robots):
        issues.append("Noindex directive found; verify intent")
    if page.h1_count == 0:
        issues.append("No H1 found")
    if not page.language:
        issues.append("Missing document language")
    if not page.viewport:
        issues.append("Missing viewport metadata")
    if page.missing_alt:
        issues.append(f"{page.missing_alt} image(s) missing alt attribute")
    return {
        "titles": titles,
        "descriptions": page.descriptions,
        "canonicals": page.canonicals,
        "robots": page.robots,
        "h1_count": page.h1_count,
        "images": page.images,
        "missing_alt": page.missing_alt,
        "language": page.language,
        "viewport": page.viewport,
        "issues": issues,
    }


def self_test():
    good = """<html lang="en"><head><title>Example &amp; Test</title>
    <meta name="description" content="Example description">
    <link rel="canonical" href="https://example.com/">
    <meta name="viewport" content="width=device-width"></head>
    <body><h1>Example</h1><img alt="" src="decorative.png"></body></html>"""
    result = audit(good)
    assert result["titles"] == ["Example & Test"]
    assert result["issues"] == []
    bad = audit('<meta name="robots" content="nofollow, noindex"><img src="x">')
    assert bad["missing_alt"] == 1
    assert "Noindex directive found; verify intent" in bad["issues"]
    assert "Missing or empty title" in bad["issues"]
    duplicate = audit("<title>A</title><title>B</title>")
    assert "Multiple title elements" in duplicate["issues"]
    print("All self-tests passed.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="*", type=Path, help="UTF-8 HTML files")
    parser.add_argument("--self-test", action="store_true", help="Run built-in tests")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return 0
    if not args.files:
        parser.error("Provide at least one HTML file or --self-test")
    results = []
    failed = False
    for file in args.files:
        try:
            results.append({"file": str(file), **audit(file.read_text(encoding="utf-8-sig"))})
        except (OSError, UnicodeError) as exc:
            results.append({"file": str(file), "error": str(exc)})
            failed = True
    print(json.dumps(results, indent=2, ensure_ascii=True))
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
