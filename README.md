# SEO HTML Audit

A dependency-free Python command-line tool for SEO specialists, developers and educators who want a repeatable first-pass audit of saved HTML files. It runs entirely offline.

## Requirements

Python 3.8 or later. No packages or API keys are required.

## Usage

Save a page's HTML as a UTF-8 file, then run:

```sh
python seo_audit.py page.html
python seo_audit.py home.html about.html > audit.json
python seo_audit.py --self-test
```

The JSON output includes page titles, descriptions, canonical declarations, robots directives, H1 count, image count, missing alt attributes, document language, viewport metadata and review findings.

Missing canonical or noindex findings should be reviewed in context. An empty alt attribute may be intentional for decorative images; the tool only flags missing attributes. Character limits and H1 counts are not treated as absolute ranking rules.

## Limitations

This tool parses local source HTML, not a rendered browser DOM. It doesn't crawl websites, check HTTP headers, verify indexing, validate structured data, measure Core Web Vitals or determine search rankings. It is an aid to manual review, not an exhaustive SEO audit. JSON reports contain source metadata; review before sharing.

The command returns exit status 1 when a file cannot be read, not when SEO observations are found.

## Contributing

Reproducible bug reports and small, tested improvements are welcome. Please use synthetic HTML examples instead of sharing private client data. Run `python seo_audit.py --self-test` before proposing changes. This initial implementation was created with AI assistance and should be reviewed before production use.

## License

MIT — see [LICENSE](LICENSE).
