# Search discovery and indexing

The public repository and GitHub Pages website are separate URLs. GitHub Pages currently publishes the **main branch** at `https://ranjithrosan17.github.io/ayaskant-kalpa-2026/`. Changes on another branch do not appear on that site until merged into the published branch and deployed. The Pages root redirects to the canonical overview at `https://ranjithrosan17.github.io/ayaskant-kalpa-2026/hub.html`.

This repository contains descriptive page titles and descriptions, canonical links, Open Graph metadata, a sitemap and crawlable internal links. These help discovery but **do not submit the site to Google or guarantee crawling, indexing, ranking, snippets, or a deadline**. Search engines choose their own canonical URLs and schedule.

## Publish and request discovery

1. Merge the changes to the branch configured for GitHub Pages and wait for the Pages deployment. Verify `https://ranjithrosan17.github.io/ayaskant-kalpa-2026/sitemap.xml` and `https://ranjithrosan17.github.io/ayaskant-kalpa-2026/hub.html` load publicly without login. A branch preview or local server is not the published site.
2. In [Google Search Console](https://search.google.com/search-console/), add and verify a **URL-prefix property** for `https://ranjithrosan17.github.io/ayaskant-kalpa-2026/` using an available ownership method. Verification must be performed by the site owner; do not commit secret tokens or service-account keys to this public repository.
3. In **Indexing → Sitemaps**, submit `sitemap.xml` (the full URL above). Check the report for fetch or parsing errors. Sitemap submission is a hint, not a guarantee.
4. Use **URL Inspection** for the canonical overview and other important URLs. Run the live test and, if eligible, request indexing. Inspect the reported fetch, canonical and indexing statuses later; `site:` search and third-party search results alone cannot establish the current Search Console status.
5. In the GitHub repository's **About** settings, set the website field to `https://ranjithrosan17.github.io/ayaskant-kalpa-2026/` if it is empty. Link the live page from legitimate project profiles or relevant documentation; avoid spam or purchased links.

## GitHub Pages project-path detail

This is a project site under `/ayaskant-kalpa-2026/`, not the host root. Search engines look for `robots.txt` at `https://ranjithrosan17.github.io/robots.txt`, not the project subdirectory. A file at `/ayaskant-kalpa-2026/robots.txt` would not control crawling for the host and should not be represented as doing so. This repository does not control the host-root robots file; if the owner maintains a separate user-site repository, they may manage it there without disturbing other projects. The project sitemap is valid in its own directory and can be submitted directly in Search Console. See [Google's robots.txt specification](https://developers.google.com/crawling/docs/robots-txt/robots-txt-spec) and [sitemap guidance](https://developers.google.com/search/docs/crawling-indexing/sitemaps/build-sitemap).

Run `python scripts/check_seo.py` and `python scripts/check_html.py` before publishing. The checks validate repository metadata and links, not Google indexing or live deployment.
