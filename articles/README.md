# MykoKnoks articles

Static articles section for https://mykoknoks.jarlhalla.com/articles/.

- Sources: `content/<slug>.md` (JSON front matter, `---`, Markdown) and `images/<image>.svg`.
- Build: `pip install markdown pillow playwright && python3 articles/build/build.py`
- Output: `site/articles/` only (article pages, list page, `feed.xml`, `sitemap.xml`, images and social JPGs, `assets/site.css`).
- Deploy: the VPS pulls `articles/site/articles/` from `main` every 10 minutes into `<docroot>/articles/`. It is installed with `claude/Deploy-MykoKnoksArticles.ps1` in the JarlhallaGroup project (`plan`, then `-Mode apply`). The front page and `/app/` are never touched.
- Rules for editors and Claude: see `CLAUDE.md`.
