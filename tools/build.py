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
WAITLIST_ENDPOINT = "https://formsubmit.co/ajax/" + EMAIL

LOGO = ('<svg viewBox="0 0 40 40" aria-hidden="true"><rect width="40" height="40" rx="11" fill="#86e3d3"/>'
        '<path d="M8 21c4-6 10-8 16-5l6-5v18l-6-5c-6 3-12 1-16-3z" fill="#0a251d"/>'
        '<circle cx="14.5" cy="19.5" r="1.6" fill="#86e3d3"/>'
        '<path d="M6 32c3 0 3-1.5 6-1.5s3 1.5 6 1.5 3-1.5 6-1.5 3 1.5 6 1.5" stroke="#0a251d" stroke-width="2" fill="none" stroke-linecap="round"/></svg>')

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

def waitlist(source):
    return f'''<form class="wl" data-source="{esc(source)}" novalidate>
  <label class="skip" for="wl-{esc(source)}">Email address</label>
  <input id="wl-{esc(source)}" type="email" name="email" placeholder="you@example.com" autocomplete="email" required>
  <input class="hp" type="text" name="_honey" tabindex="-1" autocomplete="off">
  <button class="btn" type="submit">Join the waitlist</button>
</form>
<p class="wl-msg" role="status" aria-live="polite"></p>'''

def header():
    return f'''<a class="skip" href="#main">Skip to content</a>
<header class="top"><div class="wrap">
  <a class="brand" href="/">{LOGO}<span>{NAME}</span></a>
  <nav class="nav" aria-label="Main">
    <a href="/#features">Features</a>
    <a href="/guides/">Care guides</a>
    <a href="/#faq">FAQ</a>
    <a class="btn small" href="/#waitlist">Get early access</a>
  </nav>
</div></header>'''

def footer():
    soc = "".join(f'<a href="{u}" aria-label="{n}" rel="me noopener" target="_blank"><svg viewBox="0 0 24 24">{p}</svg></a>' for n, (u, p) in ICONS.items())
    year = datetime.date.today().year
    return f'''<footer><div class="wrap">
  <div>
    <a class="brand" href="/">{LOGO}<span>{NAME}</span></a>
    <p style="margin-top:12px;max-width:30em">A daily coach for your home aquarium. Coming first to Australia on the App Store and Google Play.</p>
    <div class="social">{soc}</div>
  </div>
  <div><h4>Learn</h4><ul>
    <li><a href="/guides/">All care guides</a></li>
    <li><a href="/guides/how-to-cycle-a-fish-tank/">How to cycle a tank</a></li>
    <li><a href="/guides/best-fish-for-a-60-litre-tank/">Fish for a 60 L tank</a></li>
  </ul></div>
  <div><h4>Company</h4><ul>
    <li><a href="mailto:{EMAIL}">{EMAIL}</a></li>
    <li><a href="/#waitlist">Join the waitlist</a></li>
    <li><a href="/privacy/">Privacy policy</a></li>
  </ul></div>
  <p class="fine">© {year} {NAME}, a Cosmic Fin Studios product. Care guides are general information; for anything risky, ask your local fish shop or an aquatic vet.</p>
</div></footer>'''

SCRIPT = f'''<script>
document.querySelectorAll("form.wl").forEach(function(f){{
  f.addEventListener("submit",function(e){{
    e.preventDefault();
    var msg=f.nextElementSibling, em=f.querySelector("input[type=email]"), btn=f.querySelector("button");
    if(!em.value||!em.checkValidity()){{msg.className="wl-msg err";msg.textContent="Please enter a valid email address.";em.focus();return;}}
    if(f.querySelector(".hp").value){{return;}}
    btn.disabled=true;msg.className="wl-msg";msg.textContent="Adding you…";
    fetch("{WAITLIST_ENDPOINT}",{{method:"POST",headers:{{"Content-Type":"application/json",Accept:"application/json"}},
      body:JSON.stringify({{email:em.value,source:f.dataset.source,page:location.pathname,_subject:"New Fish Tank Coach waitlist signup",_template:"table"}})}})
    .then(function(r){{return r.json().then(function(j){{if(!r.ok||j.success==="false"||j.success===false)throw 0;}});}})
    .then(function(){{msg.className="wl-msg ok";msg.textContent="You're on the list. We'll email you when the app is ready.";f.reset();}})
    .catch(function(){{msg.className="wl-msg err";msg.innerHTML='Something went wrong. Email us at <a href="mailto:{EMAIL}">{EMAIL}</a> and we\\'ll add you.';}})
    .finally(function(){{btn.disabled=false;}});
  }});
}});
</script>'''

def page(meta, url, extra_head=""):
    title = meta["title"]
    full_title = title if NAME in title else f"{title} | {NAME}"
    desc = meta.get("description", "")
    body = meta["body"]
    body = body.replace("{{waitlist:hero}}", waitlist("hero")).replace("{{waitlist:footer}}", waitlist("footer")).replace("{{waitlist:guide}}", waitlist("guide"))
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
<meta name="theme-color" content="#0a251d">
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
{SCRIPT}
</body>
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
  <h3>Let the app tell you what to do today</h3>
  <p class="note" style="margin:0">Fish Tank Coach turns your water tests, tank type and fish into a short daily to-do list. Join the waitlist for early access in Australia.</p>
  {{{{waitlist:guide}}}}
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
    out.write_text(content, encoding="utf-8")

def main():
    guides = []
    for p in sorted((SRC / "guides").glob("*.html")):
        g = parse(p); g["slug"] = p.stem; guides.append(g)
    guides.sort(key=lambda g: (g.get("order", "50"), g["date"]), reverse=False)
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

    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u, d in sorted(urls):
        sm.append(f"  <url><loc>{SITE}{u}</loc><lastmod>{d}</lastmod></url>")
    sm.append("</urlset>")
    (ROOT / "sitemap.xml").write_text("\n".join(sm) + "\n", encoding="utf-8")
    print(f"Built {len(urls)} pages")

if __name__ == "__main__":
    main()
