#!/usr/bin/env python3
"""Builds the Fish Tank Coach site.

Each page lives in src/ as an HTML fragment that starts with a front-matter
block between two lines of '---' (key: value per line). The build wraps it in
the shared header and footer and writes it to the repository root, so GitHub
Pages serves it as-is. Guides (src/guides/<slug>.html) also appear on the guides
index, the home page and in sitemap.xml automatically.

Run from the repository root:  python3 tools/build.py
"""
import html, json, pathlib, re, datetime

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
SITE = "https://fishtankcoach.com"
NAME = "Fish Tank Coach"
EMAIL = "hello@fishtankcoach.com"

# Visit counter: GoatCounter (free, no cookies, no personal data).
# Stats live at https://<code>.goatcounter.com; set to "" to turn it off.
GOATCOUNTER = "fishtankcoach"

# Store buttons appear on the site once these are filled in at launch.
# Apple: the numeric id from the App Store URL (apps.apple.com/app/id<ID>) and
# the provider token (App Store Connect > Analytics > Acquisition > Campaigns >
# Generate a Campaign Link, the "pt" value). Without the token Apple can't
# credit installs to the campaign, but the button still works.
APP_STORE_ID = ""
APPLE_PROVIDER_TOKEN = ""
# Google: the package name, e.g. "com.fishtankcoach.app". UTM tags in the
# referrer show up in Play Console > Statistics/Store analysis by utm_source.
PLAY_PACKAGE = ""
# The site switches from "coming soon" to "download" wording once both stores are filled in.
# In the pages, {{soon:before launch||after launch}} picks one of the two texts.
LAUNCHED = bool(APP_STORE_ID and PLAY_PACKAGE)

# Guides that were taken down. Their old addresses send people on, so links and search results don't break.
MOVED = {
    "/guides/fish-tank-power-cut/": "/guides/",
    "/guides/fish-tank-care-when-on-holiday/": "/guides/",
}

LOGO = '<img src="/assets/icon-180.png" alt="" width="34" height="34">'

ICONS = {
 "TikTok": ("https://www.tiktok.com/@fishtankcoach", '<path d="M16.6 5.8A4.3 4.3 0 0 1 15.5 3h-3.1v12.4a2.6 2.6 0 1 1-2.6-2.6c.3 0 .5 0 .8.1V9.7a5.7 5.7 0 1 0 4.9 5.7V9.1a7.3 7.3 0 0 0 4.3 1.4V7.4a4.3 4.3 0 0 1-3.2-1.6z"/>'),
 "Instagram": ("https://www.instagram.com/fishtankcoach", '<path d="M12 7.3A4.7 4.7 0 1 0 16.7 12 4.7 4.7 0 0 0 12 7.3zm0 7.7a3 3 0 1 1 3-3 3 3 0 0 1-3 3zm6-7.9a1.1 1.1 0 1 1-1.1-1.1A1.1 1.1 0 0 1 18 7.1zM21.9 8.2a5.4 5.4 0 0 0-1.5-3.8 5.4 5.4 0 0 0-3.8-1.5C15.1 2.8 8.9 2.8 7.4 2.9a5.4 5.4 0 0 0-3.8 1.5 5.4 5.4 0 0 0-1.5 3.8c-.1 1.5-.1 7.7 0 9.2a5.4 5.4 0 0 0 1.5 3.8 5.4 5.4 0 0 0 3.8 1.5c1.5.1 7.7.1 9.2 0a5.4 5.4 0 0 0 3.8-1.5 5.4 5.4 0 0 0 1.5-3.8c.1-1.5.1-7.7 0-9.2zM19.8 19a3 3 0 0 1-1.7 1.7c-1.2.5-4 .4-6.1.4s-4.9.1-6.1-.4A3 3 0 0 1 4.2 19c-.5-1.2-.4-4-.4-7s-.1-4.9.4-6.1A3 3 0 0 1 5.9 4.2C7.1 3.7 9.9 3.8 12 3.8s4.9-.1 6.1.4a3 3 0 0 1 1.7 1.7c.5 1.2.4 4 .4 6.1s.1 4.9-.4 7z"/>'),
 "YouTube": ("https://www.youtube.com/@fishtankcoach", '<path d="M23 7.2a3 3 0 0 0-2.1-2.1C19 4.6 12 4.6 12 4.6s-7 0-8.9.5A3 3 0 0 0 1 7.2 31 31 0 0 0 .5 12a31 31 0 0 0 .5 4.8 3 3 0 0 0 2.1 2.1c1.9.5 8.9.5 8.9.5s7 0 8.9-.5a3 3 0 0 0 2.1-2.1 31 31 0 0 0 .5-4.8 31 31 0 0 0-.5-4.8zM9.8 15V9l5.8 3z"/>'),
}

def esc(s): return html.escape(s, quote=True)

def parse(path):
    text = path.read_text(encoding="utf-8")
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    meta = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip()
    meta["body"] = text[m.end():]
    return meta

def track(event, title):
    """Attributes that make GoatCounter count a click as an event."""
    if not GOATCOUNTER:
        return ""
    return f' data-goatcounter-click="{esc(event)}" data-goatcounter-title="{esc(title)}"'

def launch_text(html):
    """Swaps every {{soon:before||after}} for the text that fits: before or after launch."""
    return re.sub(r"\{\{soon:(.*?)\|\|(.*?)\}\}", lambda m: m.group(2 if LAUNCHED else 1), html, flags=re.S)

def follow(where):
    """Big social buttons. `where` names the spot on the page, for styling and click counts."""
    btns = "".join(f'<a class="btn follow-btn" href="{u}" rel="me noopener" target="_blank"{track(f"follow-{n.lower()}-{where}", f"Follow on {n} ({where})")}><svg viewBox="0 0 24 24" aria-hidden="true">{p}</svg>{n}</a>' for n, (u, p) in ICONS.items())
    return f'<div class="follow follow-{esc(where)}">{btns}</div>'

def app_store_url(where):
    url = f"https://apps.apple.com/app/id{APP_STORE_ID}"
    if APPLE_PROVIDER_TOKEN:
        url += f"?pt={APPLE_PROVIDER_TOKEN}&ct=website-{where}&mt=8"
    return url

def play_url(where):
    ref = f"utm_source%3Dfishtankcoach.com%26utm_medium%3Dwebsite%26utm_campaign%3D{where}"
    return f"https://play.google.com/store/apps/details?id={PLAY_PACKAGE}&referrer={ref}"

def store(where):
    """App Store and Google Play buttons, tagged with where on the site they were clicked.
    Empty until APP_STORE_ID / PLAY_PACKAGE are set at launch."""
    btns = ""
    if APP_STORE_ID:
        btns += f'<a class="btn store-btn" href="{esc(app_store_url(where))}" rel="noopener"{track(f"store-ios-{where}", f"App Store ({where})")}>Download on the App Store</a>'
    if PLAY_PACKAGE:
        btns += f'<a class="btn store-btn" href="{esc(play_url(where))}" rel="noopener"{track(f"store-android-{where}", f"Google Play ({where})")}>Get it on Google Play</a>'
    return f'<div class="follow store store-{esc(where)}">{btns}</div>' if btns else ""

def counter():
    if not GOATCOUNTER:
        return ""
    return f'<script data-goatcounter="https://{GOATCOUNTER}.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>\n'

def header():
    return f'''<a class="skip" href="#main">Skip to content</a>
<header class="top"><div class="wrap">
  <a class="brand" href="/">{LOGO}<span>{NAME}</span></a>
  <nav class="nav" aria-label="Main">
    <a href="/#features">Features</a>
    <a href="/guides/">Care guides</a>
    <a href="/#faq">Questions</a>
    <button class="theme" type="button" aria-label="Switch between light and dark mode" title="Light or dark mode"><svg class="sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg><svg class="moon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/></svg></button>
    <a class="btn small" href="/#follow">Follow along</a>
  </nav>
</div></header>'''

def footer():
    soc = "".join(f'<a href="{u}" aria-label="{n}" rel="me noopener" target="_blank"{track(f"follow-{n.lower()}-footer-icon", f"Follow on {n} (footer icon)")}><svg viewBox="0 0 24 24">{p}</svg></a>' for n, (u, p) in ICONS.items())
    year = datetime.date.today().year
    return f'''<footer><div class="wrap">
  <div>
    <a class="brand" href="/">{LOGO}<span>{NAME}</span></a>
    <p style="margin-top:12px;max-width:30em">A daily coach for your home aquarium. {{{{soon:Coming soon to the App Store and Google Play.||Free on the App Store and Google Play.}}}}</p>
    <div class="social">{soc}</div>
  </div>
  <div><h4>Learn</h4><ul>
    <li><a href="/guides/">All care guides</a></li>
    <li><a href="/guides/how-to-cycle-a-fish-tank/">How to cycle a tank</a></li>
    <li><a href="/guides/best-fish-for-a-60-litre-tank/">Fish for a 60 L tank</a></li>
  </ul></div>
  <div><h4>Company</h4><ul>
    <li><a href="mailto:{EMAIL}">{EMAIL}</a></li>
    <li><a href="/support/">Support</a></li>
    <li><a href="/#follow">Follow along</a></li>
    <li><a href="/privacy/">Privacy policy</a></li>
    <li><a href="/terms/">Terms of use</a></li>
  </ul></div>
  <p class="fine">© {year} {NAME}. The app and care guides give general information. If fish are sick or a reading worries you, ask your local fish shop or an aquatic vet. See our <a href="/terms/">terms of use</a>.</p>
</div></footer>'''

def page(meta, url, extra_head=""):
    title = meta["title"]
    full_title = title if NAME in title else f"{title} | {NAME}"
    desc = meta.get("description", "")
    body = meta["body"]
    for k in ("hero", "footer", "guide"):
        body = body.replace("{{follow:" + k + "}}", follow(k))
        body = body.replace("{{store:" + k + "}}", store(k))
    return f'''<!DOCTYPE html>
<html lang="en-AU">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(full_title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{SITE}{url}">
<meta property="og:site_name" content="{NAME}">
<meta property="og:type" content="{'article' if url.startswith('/guides/') and url != '/guides/' else 'website'}">
<meta property="og:url" content="{SITE}{url}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:image" content="{SITE}/assets/og.png">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#e2eff0" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#0b1f3a" media="(prefers-color-scheme: dark)">
<script>try{{var t=localStorage.getItem("theme");if(t)document.documentElement.dataset.theme=t}}catch(e){{}}</script>
<link rel="icon" href="/assets/icon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/assets/icon-180.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Gabarito:wght@500;600;700&family=Figtree:wght@400;500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/style.css">
{extra_head}</head>
<body>
{header()}
<main id="main">
{body}
</main>
{footer()}
<script>
document.querySelector(".theme").addEventListener("click",function(){{
  var r=document.documentElement,cur=r.dataset.theme||(matchMedia("(prefers-color-scheme: dark)").matches?"dark":"light"),next=cur==="dark"?"light":"dark";
  r.dataset.theme=next;try{{localStorage.setItem("theme",next)}}catch(e){{}}
}});
</script>
{counter()}</body>
</html>
'''

def guide_body(g):
    date = datetime.date.fromisoformat(g["date"]).strftime("%-d %B %Y")
    return f'''<article class="article"><div class="narrow">
<p class="crumbs"><a href="/">Home</a> / <a href="/guides/">Care guides</a></p>
<h1>{esc(g["title"])}</h1>
<p class="meta">{esc(g.get("read","5 min read"))} · Updated {date}</p>
{g["body"]}
<aside class="appcta">
  <h3>See what's due for your tank today</h3>
  <p class="note" style="margin:0">Fish Tank Coach turns your water tests, tank type and fish into a short daily to-do list. {{{{soon:Follow along for the launch.||Free on iPhone and Android.}}}}</p>
  {{{{store:guide}}}}
  {{{{follow:guide}}}}
</aside>
</div></article>'''

def article_ld(g, url):
    return '<script type="application/ld+json">' + json.dumps({
        "@context": "https://schema.org", "@type": "Article", "headline": g["title"],
        "description": g.get("description", ""), "datePublished": g["date"], "dateModified": g["date"],
        "author": {"@type": "Organization", "name": NAME, "url": SITE},
        "publisher": {"@type": "Organization", "name": NAME, "logo": {"@type": "ImageObject", "url": SITE + "/assets/icon-512.png"}},
        "image": SITE + "/assets/og.png", "mainEntityOfPage": SITE + url,
    }) + "</script>\n"

def guide_card(g):
    return f'<a class="g" href="/guides/{g["slug"]}/"><em>{esc(g.get("tag","Guide"))}</em><h3>{esc(g["title"])}</h3><span>{esc(g.get("summary", g.get("description","")))}</span></a>'

def write(url, content):
    out = ROOT / url.strip("/") / "index.html" if url != "/" else ROOT / "index.html"
    if url.endswith(".html"): out = ROOT / url.strip("/")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(launch_text(content), encoding="utf-8")

def moved_page(to):
    return f'''<!DOCTYPE html>
<html lang="en-AU">
<head>
<meta charset="utf-8">
<title>This guide has been taken down | {NAME}</title>
<meta name="robots" content="noindex">
<meta http-equiv="refresh" content="0; url={to}">
</head>
<body><p>This guide has been taken down. <a href="{to}">See all care guides</a></p></body>
</html>
'''

def main():
    guides = []
    for p in sorted((SRC / "guides").glob("*.html")):
        g = parse(p); g["slug"] = p.stem; guides.append(g)
    guides.sort(key=lambda g: (int(g.get("order", "50")), g["date"]))
    cards = "\n".join(guide_card(g) for g in guides)

    urls = []
    for g in guides:
        url = f"/guides/{g['slug']}/"
        meta = dict(g); meta["body"] = guide_body(g)
        write(url, page(meta, url, article_ld(g, url)))
        urls.append((url, g["date"]))

    for p in sorted(SRC.glob("*.html")):
        meta = parse(p)
        meta["body"] = meta["body"].replace("{{guides}}", cards).replace("{{guides:3}}", "\n".join(guide_card(g) for g in guides[:3]))
        url = meta.get("url", "/")
        extra = ""
        if url == "/":
            extra = '<script type="application/ld+json">' + json.dumps({
                "@context": "https://schema.org", "@type": "MobileApplication", "name": NAME,
                "operatingSystem": "iOS, Android", "applicationCategory": "LifestyleApplication",
                "description": meta.get("description", ""), "url": SITE,
                "offers": {"@type": "Offer", "price": "0", "priceCurrency": "AUD"}}) + "</script>\n"
        write(url, page(meta, url, extra))
        if meta.get("sitemap", "yes") == "yes":
            urls.append((url, meta.get("date", datetime.date.today().isoformat())))

    for old, to in MOVED.items():
        write(old, moved_page(to))

    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u, d in sorted(urls):
        sm.append(f"  <url><loc>{SITE}{u}</loc><lastmod>{d}</lastmod></url>")
    sm.append("</urlset>")
    (ROOT / "sitemap.xml").write_text("\n".join(sm) + "\n", encoding="utf-8")
    print(f"Built {len(urls)} pages")

if __name__ == "__main__":
    main()
