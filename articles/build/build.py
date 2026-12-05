"""Build the MykoKnoks articles section as static files in articles/site/articles/.

Everything is written under articles/site/articles/ and nothing else. The VPS pull
(claude/Deploy-MykoKnoksArticles.ps1 in the JarlhallaGroup project) copies that folder to
<docroot>/articles/ on mykoknoks.jarlhalla.com. The live front page and /app/ are not in this
folder and are never touched.
"""
import html, json, pathlib, re, shutil, sys
from datetime import datetime
from email.utils import format_datetime
import markdown

ROOT = pathlib.Path(__file__).resolve().parent.parent          # articles/
SRC, IMG, BUILD = ROOT / "content", ROOT / "images", ROOT / "build"
OUT = ROOT / "site" / "articles"                               # served at /articles/
BASE = "https://mykoknoks.jarlhalla.com"
URL = f"{BASE}/articles/"
MARKER = "<!-- MYKOKNOKS-ARTICLES -->"  # checked by the VPS pull script
MONTHS = "January February March April May June July August September October November December".split()
MONTHS_NO = "januar februar mars april mai juni juli august september oktober november desember".split()
REQUIRED = ["slug", "title", "seo_title", "description", "dek", "date", "updated", "minutes", "tags",
            "image", "image_alt", "no_title", "no_summary", "no_dek"]


def fdate(d, no=False):
    y, m, dd = d.split("-")
    return f"{int(dd)}. {MONTHS_NO[int(m)-1]} {y}" if no else f"{int(dd)} {MONTHS[int(m)-1]} {y}"


def load(path):
    raw = path.read_text(encoding="utf-8")
    head, body = raw.split("\n---\n", 1)
    meta = json.loads(head)
    missing = [k for k in REQUIRED if k not in meta]
    assert not missing, f"{path.name}: missing front matter {missing}"
    assert meta["slug"] == path.stem, f"{path.name}: slug must match file name"
    assert len(meta["seo_title"]) <= 60, f"{path.name}: seo_title > 60"
    assert len(meta["description"]) <= 160, f"{path.name}: description > 160"
    return meta, body


def render_body(body):
    md = markdown.Markdown(extensions=["tables", "toc", "sane_lists"], extension_configs={"toc": {"permalink": False}})
    out = md.convert(body)
    main, sep, sources = out.partition('<h2 id="sources">Sources</h2>')
    main = re.sub(r"\[(\d+)\](?!\()", r'<sup><a href="#src-\1" aria-label="Source \1">[\1]</a></sup>', main)
    if sep:
        n = iter(range(1, 200))
        sources = sources.replace("<ol>", '<ol class="sources">', 1)
        sources = re.sub(r"<li>", lambda m: f'<li id="src-{next(n)}">', sources)
        out = main + sep + sources
    else:
        out = main
    out = out.replace('<a href="http', '<a rel="noopener" href="http')
    toc = [(t["id"], t["name"]) for t in md.toc_tokens if t["level"] == 2 and t["id"] != "sources"]
    return out, toc


HEAD_FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">\n'
              '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
              '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=DM+Sans:opsz,wght@9..40,400;9..40,500;9..40,600'
              '&family=IBM+Plex+Mono:wght@400;500&family=Newsreader:opsz,wght@6..72,500;6..72,600&display=swap">')

UI_NO = {"by": "et Jarlhalla-prosjekt", "n1": "Prosjektet", "n2": "Kartappen", "n4": "Artikler",
         "home": "Forside", "arts": "Artikler", "toc": "I denne artikkelen", "src": "Kilder",
         "lang_note": "Artikkelen er på engelsk. Norsk sammendrag står øverst.",
         "f_tag": "Nordisk mykologisk forskning med sporbare kilder. En del av Jarlhalla-økosystemet.",
         "ai": "Utarbeidet med KI-støtte og godkjent av redaktør før publisering. Illustrasjonen er laget for artikkelen og viser ikke et reelt produkt.",
         "list_eb": "Artikler", "list_h": "Forskning på soppbaserte materialer",
         "list_p": "Gjennomganger av ny forskning på mycel, sopp og bærekraftige byggematerialer, med kilder. Artiklene er på engelsk med norsk sammendrag.",
         "empty": "Ingen artikler er publisert ennå."}


def header(active):
    nav = [("/", "n1", "Project"), ("/app/", "n2", "Map app"), ("/articles/", "n4", "Articles")]
    links = "\n      ".join(
        f'<a href="{h}" data-i18n="{k}"{" aria-current=\"page\"" if k == active else ""}>{t}</a>' for h, k, t in nav)
    return f'''<a class="skip" href="#main">Skip to content</a>
<header class="bar">
  <div class="wrap">
    <a class="brand" href="/">MYKOKNOKS <small data-i18n="by">a Jarlhalla project</small></a>
    <nav class="nav" aria-label="Sections">
      {links}
    </nav>
    <div class="lang" role="group" aria-label="Language">
      <button type="button" id="lang-en" aria-pressed="true">EN</button><span>/</span><button type="button" id="lang-no" aria-pressed="false">NO</button>
    </div>
  </div>
</header>'''


FOOTER = '''<footer>
  <div class="wrap">
    <div><div class="fb">MYKOKNOKS</div><span data-i18n="f_tag">Nordic mycology research with traceable sources. Part of the Jarlhalla ecosystem.</span></div>
    <nav aria-label="Footer">
      <a href="/articles/" data-i18n="arts">Articles</a>
      <a href="https://github.com/knoksen/MykoKnoks">GitHub</a>
      <a href="https://jarlhalla.com/">Jarlhalla Group</a>
      <a href="https://jarlhalla.com/ecosystem/">Jarlhalla Ecosystem</a>
      <a href="https://sustainarc.jarlhalla.com/">SustainArc</a>
      <a href="https://research.jarlhalla.com/news/">Jarlhalla Research News</a>
      <span>© 2026 Jarlhalla</span>
    </nav>
  </div>
</footer>'''


def script(extra_no=None):
    no = dict(UI_NO, **(extra_no or {}))
    return f'''<script>
(function(){{
  var NO = {json.dumps(no, ensure_ascii=False)};
  var EN = {{}};
  document.querySelectorAll("[data-i18n]").forEach(function(el){{ EN[el.getAttribute("data-i18n")] = el.textContent; }});
  function setLang(lang){{
    var d = lang === "no" ? NO : EN;
    document.querySelectorAll("[data-i18n]").forEach(function(el){{ var k = el.getAttribute("data-i18n"); if (d[k]) el.textContent = d[k]; }});
    document.querySelectorAll("[data-only]").forEach(function(el){{ el.hidden = el.getAttribute("data-only") !== lang; }});
    document.getElementById("lang-en").setAttribute("aria-pressed", lang !== "no");
    document.getElementById("lang-no").setAttribute("aria-pressed", lang === "no");
    document.documentElement.lang = lang === "no" ? "no" : "en";
    try {{ localStorage.setItem("mk-lang", lang); }} catch(e){{}}
  }}
  document.getElementById("lang-en").addEventListener("click", function(){{ setLang("en"); }});
  document.getElementById("lang-no").addEventListener("click", function(){{ setLang("no"); }});
  var saved = null; try {{ saved = localStorage.getItem("mk-lang"); }} catch(e){{}}
  setLang(saved || "en");
}})();
</script>'''


def head(title, desc, url, image=None, kind="website", jsonld=None):
    e = html.escape
    img = (f'<meta property="og:image" content="{URL}images/{image}-og.jpg">\n'
           f'<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">\n'
           f'<meta name="twitter:card" content="summary_large_image">\n') if image else ""
    ld = f'<script type="application/ld+json">{json.dumps(jsonld, ensure_ascii=False)}</script>\n' if jsonld else ""
    return f'''<!doctype html>
<html lang="en">
<head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:site_name" content="MykoKnoks">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:type" content="{kind}">
<meta property="og:url" content="{url}">
{img}<meta name="theme-color" content="#14332E">
<link rel="alternate" type="application/rss+xml" title="MykoKnoks articles" href="{URL}feed.xml">
{HEAD_FONTS}
<link rel="stylesheet" href="/articles/assets/site.css">
{ld}</head>'''


def article_page(meta, body_html, toc):
    url = f"{URL}{meta['slug']}/"
    e = html.escape
    ld = {"@context": "https://schema.org", "@type": "Article", "headline": meta["title"], "description": meta["description"],
          "datePublished": meta["date"], "dateModified": meta["updated"], "inLanguage": "en",
          "image": f"{URL}images/{meta['image']}-og.jpg", "mainEntityOfPage": url, "keywords": ", ".join(meta["tags"]),
          "author": {"@type": "Organization", "name": "MykoKnoks", "url": BASE + "/"},
          "publisher": {"@type": "Organization", "name": "Jarlhalla", "url": "https://jarlhalla.com"}}
    toc_html = "".join(f'<li><a href="#{i}">{e(n)}</a></li>' for i, n in toc)
    tags = "".join(f"<li>{e(t)}</li>" for t in meta["tags"])
    nsrc = body_html.count('id="src-')
    return f'''{head(meta["seo_title"], meta["description"], url, meta["image"], "article", ld)}
<body>
{header("n4")}
<main id="main">
  <div class="wrap">
    <p class="crumbs"><a href="/" data-i18n="home">Home</a> / <a href="/articles/" data-i18n="arts">Articles</a></p>
    <div class="art-head">
      <ul class="tags">{tags}</ul>
      <h1>{e(meta["title"])}</h1>
      <p class="dek">{e(meta["dek"])}</p>
      <p class="meta"><span>MykoKnoks</span><span><time datetime="{meta["date"]}">{fdate(meta["date"])}</time></span><span>{meta["minutes"]} min read</span></p>
    </div>
    <figure class="hero-img">
      <img src="/articles/images/{meta["image"]}.svg" width="1200" height="675" alt="{e(meta["image_alt"])}">
    </figure>
    <div class="layout">
      <article class="prose">
        <section class="no-box" lang="no" aria-labelledby="no-h">
          <h2 id="no-h">Norsk sammendrag</h2>
          <p class="no-t">{e(meta["no_title"])}</p>
          <p>{e(meta["no_summary"])}</p>
        </section>
        {body_html}
        <p class="ai-note" data-i18n="ai">Prepared with AI assistance and approved by the editor before publication. The illustration was made for this article and does not show a real product.</p>
      </article>
      <aside class="side" aria-label="Article navigation">
        <p class="note" data-only="no" hidden data-i18n="lang_note">Artikkelen er på engelsk. Norsk sammendrag står øverst.</p>
        <div class="box"><span class="eyebrow" data-i18n="toc">In this article</span><ol>{toc_html}</ol></div>
        <div class="box"><span class="eyebrow" data-i18n="src">Sources</span><a href="#sources" data-i18n="srcn">{nsrc} sources</a></div>
      </aside>
    </div>
  </div>
</main>
{FOOTER}
{script({"srcn": f"{nsrc} kilder"})}
</body>
</html>
'''


def card(meta):
    e = html.escape
    href = f"/articles/{meta['slug']}/"
    k = meta["slug"]
    return (f'<li><a class="cover" href="{href}" tabindex="-1" aria-hidden="true"><img src="/articles/images/{meta["image"]}.svg" '
            f'width="1200" height="675" alt="" loading="lazy"></a>'
            f'<span class="meta"><time datetime="{meta["date"]}">{fdate(meta["date"])}</time> · {meta["minutes"]} min</span>'
            f'<h3><a href="{href}" data-i18n="t_{k}">{e(meta["title"])}</a></h3>'
            f'<p data-i18n="d_{k}">{e(meta["dek"])}</p></li>')


def list_page(metas):
    ld = {"@context": "https://schema.org", "@type": "CollectionPage", "name": "MykoKnoks articles", "url": URL,
          "hasPart": [{"@type": "Article", "headline": m["title"], "url": f"{URL}{m['slug']}/"} for m in metas]}
    cards = (f'<ul class="cards">{"".join(card(m) for m in metas)}</ul>' if metas
             else '<p class="empty" data-i18n="empty">No articles have been published yet.</p>')
    extra = {}
    for m in metas:
        extra[f"t_{m['slug']}"] = m["no_title"]
        extra[f"d_{m['slug']}"] = m["no_dek"]
    return f'''{head("Articles · MykoKnoks", "Reviews of new research on mycelium, fungi and sustainable building materials, with sources. English with Norwegian summaries.", URL, metas[0]["image"] if metas else None, "website", ld)}
<body>
{MARKER}
{header("n4")}
<main id="main">
  <div class="wrap">
    <div class="page-head">
      <span class="eyebrow" data-i18n="list_eb">Articles</span>
      <h1 data-i18n="list_h">Research on fungal materials</h1>
      <p class="dek" data-i18n="list_p">Reviews of new research on mycelium, fungi and sustainable building materials, with sources. Written in English with a Norwegian summary.</p>
    </div>
    {cards}
  </div>
</main>
{FOOTER}
{script(extra)}
</body>
</html>
'''


def feed(metas):
    e = html.escape
    items = "".join(
        f"<item><title>{e(m['title'])}</title><link>{URL}{m['slug']}/</link><guid>{URL}{m['slug']}/</guid>"
        f"<pubDate>{format_datetime(datetime.fromisoformat(m['date']+'T09:00:00+01:00'))}</pubDate>"
        f"<description>{e(m['description'])}</description></item>" for m in metas)
    return (f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel><title>MykoKnoks articles</title>'
            f'<link>{URL}</link><description>Research on fungal and bio-based materials</description>'
            f'<language>en</language>{items}</channel></rss>\n')


def main():
    shutil.rmtree(OUT / "assets", ignore_errors=True)
    for p in OUT.glob("*/index.html"):
        shutil.rmtree(p.parent)
    (OUT / "assets").mkdir(parents=True)
    shutil.copy(BUILD / "site.css", OUT / "assets" / "site.css")
    img_out = OUT / "images"; img_out.mkdir(parents=True, exist_ok=True)
    svgs = sorted(IMG.glob("*.svg"))
    for s in svgs:
        if not (img_out / s.name).exists() or (img_out / s.name).read_bytes() != s.read_bytes():
            shutil.copy(s, img_out / s.name)
    sys.path.insert(0, str(BUILD))
    from render_og import render
    rendered = render([img_out / s.name for s in svgs], img_out)
    if rendered: print("rendered og:", ", ".join(rendered))
    metas = []
    files = sorted(SRC.glob("*.md"))
    loaded = sorted((load(p) for p in files), key=lambda mb: (mb[0]["date"], mb[0]["slug"]), reverse=True)
    for meta, body in loaded:
        assert (IMG / f"{meta['image']}.svg").exists(), f"missing articles/images/{meta['image']}.svg for {meta['slug']}"
        body_html, toc = render_body(body)
        d = OUT / meta["slug"]; d.mkdir(parents=True)
        (d / "index.html").write_text(article_page(meta, body_html, toc), encoding="utf-8")
        metas.append(meta)
    (OUT / "index.html").write_text(list_page(metas), encoding="utf-8")
    (OUT / "feed.xml").write_text(feed(metas), encoding="utf-8")
    last = max([m["updated"] for m in metas], default="2026-11-27")
    urls = [(URL, last)] + [(f"{URL}{m['slug']}/", m["updated"]) for m in metas]
    (OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                                     + "".join(f"  <url><loc>{u}</loc><lastmod>{d}</lastmod></url>\n" for u, d in urls) + "</urlset>\n")
    print("built", len(metas), "articles ->", OUT.relative_to(ROOT.parent))


if __name__ == "__main__":
    main()
