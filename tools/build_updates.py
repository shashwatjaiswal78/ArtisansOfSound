#!/usr/bin/env python3
"""Build the static Updates pages.

Source of truth: posts.json (edit or add posts there, newest first).
Normally run via:  python3 tools/build.py  (builds updates and artist pages)
Writes: updates.html, updates/<slug>/index.html, sitemap.xml
Commit the generated files; Vercel serves them as they are (no build step).
"""
import json, html, re, os, shutil, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://www.artistbridge.in"
WA = "https://wa.me/919129237566?text=Hi%20Artist%20Bridge%2C%20I%20would%20like%20a%20quote%20for%20an%20event."
esc = lambda s: html.escape(str(s), quote=True)

posts = json.load(open(os.path.join(ROOT, "posts.json"), encoding="utf8"))
tail = open(os.path.join(ROOT, "tools", "_tail.html"), encoding="utf8").read()

def iso(d):
    return datetime.datetime.strptime(d, "%d %B %Y").strftime("%Y-%m-%d")

def words(h):
    return len(re.sub(r"<[^>]+>", " ", h).split())

HEAD_ICONS = ('<link rel="icon" href="/favicon.ico" sizes="any">\n'
 '<link rel="icon" type="image/png" sizes="32x32" href="/favicon-32.png">\n'
 '<link rel="icon" type="image/png" sizes="192x192" href="/favicon-192.png">\n'
 '<link rel="apple-touch-icon" href="/apple-touch-icon.png">\n')
FONTS = '<link rel="preconnect" href="https://fonts.googleapis.com">\n<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Big+Shoulders+Display:wght@700;800;900&family=Hanken+Grotesk:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;700&display=swap">\n<link rel="stylesheet" href="/updates.css">\n'

def head(title, desc, canon, og_type="website", extra="", ld=None, css="", image=None):
    t, d = esc(title), esc(desc)
    img_url, iw, ih = (SITE + "/" + image[0], image[1], image[2]) if image else (SITE + "/img/ab-share.jpg", 1200, 630)
    out = ('<!doctype html>\n<html lang="en"><head>\n<meta charset="utf-8">\n'
     '<meta name="viewport" content="width=device-width,initial-scale=1">\n'
     f'<title>{t}</title>\n<meta name="description" content="{d}">\n'
     '<meta name="theme-color" content="#07050F">\n'
     f'<link rel="canonical" href="{canon}">\n' + HEAD_ICONS +
     f'<meta property="og:type" content="{og_type}">\n<meta property="og:site_name" content="Artist Bridge">\n'
     f'<meta property="og:title" content="{t}">\n<meta property="og:description" content="{d}">\n'
     f'<meta property="og:url" content="{canon}">\n<meta property="og:image" content="{img_url}">\n'
     f'<meta property="og:image:width" content="{iw}">\n<meta property="og:image:height" content="{ih}">\n'
     + extra +
     '<meta name="twitter:card" content="summary_large_image">\n'
     f'<meta name="twitter:title" content="{t}">\n<meta name="twitter:description" content="{d}">\n'
     f'<meta name="twitter:image" content="{img_url}">\n' + FONTS + css)
    if ld:
        out += '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False).replace("</", "<\\/") + '</script>\n'
    return out + '</head><body>\n'

def header(active='updates'):
    return ('<header class="top">\n  <div class="in">\n    <nav class="nav" aria-label="Main">\n'
     '      <a href="/"><img src="/img/ab-lockup-dark.png" alt="Artist Bridge"></a>\n'
     '      <ul id="mmenu"><li class="navdd"><button type="button" class="navddb' + (' on' if active == 'artists' else '') + '" aria-expanded="false" aria-haspopup="true" aria-controls="navddm">Artists<svg width="10" height="10" viewBox="0 0 10 10" aria-hidden="true"><path d="M1.5 3.5L5 7l3.5-3.5" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg></button><div class="navddm" id="navddm" hidden><a href="/top-artists.html">Top artists</a><a href="/events.html">Book for any event</a><a href="/categories.html">Artist categories</a><a href="/artists/">All artists</a></div></li>'
     '<li><a href="/about.html">About</a></li><li><a href="/updates.html"' + (' aria-current="page"' if active == 'updates' else '') + '>Updates</a></li><li><a href="/terms.html">Terms</a></li><li><a href="/join.html">Join us</a></li></ul>\n'
     '      <button type="button" class="mbtn" id="mbtn" aria-expanded="false" aria-controls="mmenu">Menu</button>\n'
     '      <a class="dark-pill" href="/#enquiry">Book an act</a>\n    </nav>\n  </div>\n</header>\n')

FOOTER = (
    '<link rel="stylesheet" href="/footer.css">\n'
    '<footer>\n'
    '  <div class="in foot sfoot">\n'
    '    <div class="sf-brand"><a class="sf-logo" href="/" aria-label="Artist Bridge home"><img src="/img/ab-lockup-dark.png" alt="Artist Bridge"></a><p>Artist Bridge - Artist Management, Live Acts &amp; Entertainment for Weddings, Corporate Events, Hotels &amp; Hospitality, Special Occasions &amp; Celebrations.<br>Location: Pan India.<br>Office: Delhi, Lucknow.</p></div>\n'
    '    <nav class="sf-cols" aria-label="Footer">\n'
    '      <div><p class="sf-h">Company</p><a href="/categories.html">Artists</a><a href="/about.html">About</a><a href="/updates.html">Updates</a><a href="/terms.html">Terms</a><a href="/cities-we-serve/">Cities we serve</a></div>\n'
    '      <div><p class="sf-h">Book</p><a href="/book/">Book by category</a><a href="/occasions/">Book by event</a><a href="/top/">Top lists</a><a href="/#enquiry">Enquire</a></div>\n'
    '      <div><p class="sf-h">Events</p><a href="/weddings/">Weddings</a><a href="/corporate/">Corporate</a><a href="/hotels/">Hotels</a><a href="/destination-events/">Destination</a><a href="/for-planners/">For planners</a></div>\n'
    '    </nav>\n'
    '    <div class="sf-contact"><p class="sf-h">Contact</p><ul><li><a href="tel:+919129237566" aria-label="Phone: +91 91292 37566"><svg width="18" height="18" viewBox="0 0 24 24" aria-hidden="true" focusable="false" fill="currentColor"><path d="M6.62 10.79c1.44 2.83 3.76 5.14 6.59 6.59l2.2-2.2c.27-.27.67-.36 1.02-.24 1.12.37 2.33.57 3.57.57.55 0 1 .45 1 1V20c0 .55-.45 1-1 1-9.39 0-17-7.61-17-17 0-.55.45-1 1-1h3.5c.55 0 1 .45 1 1 0 1.25.2 2.45.57 3.57.11.35.03.74-.25 1.02l-2.2 2.2z"/></svg><span>+91 91292 37566</span></a></li><li><a href="mailto:artistbridge.in@gmail.com" aria-label="Email: artistbridge.in@gmail.com"><svg width="18" height="18" viewBox="0 0 24 24" aria-hidden="true" focusable="false" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3.5 6.5l8.5 7 8.5-7"/></svg><span>artistbridge.in@gmail.com</span></a></li><li><a href="https://instagram.com/artistbridge.in" target="_blank" rel="noopener" aria-label="Instagram: @artistbridge.in"><svg width="18" height="18" viewBox="0 0 24 24" aria-hidden="true" focusable="false" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.2" cy="6.8" r="1.1" fill="currentColor" stroke="none"/></svg><span>@artistbridge.in</span></a></li></ul></div>\n'
    '    <p class="fdisc" style="flex:0 0 100%;max-width:62em;margin:0;font-size:12.5px;line-height:1.55;color:var(--ink2,#5B5B61)">Artist Bridge does not manage or represent the celebrity and third-party artists named on this site, and a listing does not imply endorsement by or affiliation with the artist or their management. All names, images and trademarks belong to their owners. <a href="/terms.html#third-party-artists" style="color:inherit;text-underline-offset:3px">Read the full notice</a>.</p>\n'
    '  </div>\n'
    '</footer>\n'
    '<script src="/search.js" defer></script>\n'
    '<script src="/fab.js" defer></script>\n'
    '<script src="/analytics.js" defer></script>\n')

def post_image(p):
    """(path, width, height) of a post's own picture (posts.json "image"), or None. Posts without one keep the text cover and the shared share image."""
    if not p.get("image"): return None
    from PIL import Image
    with Image.open(os.path.join(ROOT, p["image"])) as im: w, h = im.size
    return (p["image"], w, h)

def url(p): return f"{SITE}/updates/{p['slug']}/"

def card(p, extra=""):
    im = post_image(p)
    cover = (f'<div class="ucv has-img"><img src="/{esc(im[0])}" alt="" width="{im[1]}" height="{im[2]}" loading="lazy"></div>' if im else
             f'<div class="ucv c-{esc(p["cat"])}"><div class="ucvi"><span>{esc(p["cat"])}</span><b>{esc(p["cover"])}</b></div></div>')
    return (f'<a class="ucard" href="/updates/{p["slug"]}/" data-c="{esc(p["cat"])}"{extra}>{cover}<div class="ucb"><h3>{esc(p["title"])}</h3>'
            f'<time datetime="{iso(p["date"])}">{esc(p["date"])}</time></div></a>')

# ---------- post pages ----------

def add_ids(html_):
    """Give every <h2> an id and return (html, [(id, text)]) for the contents list."""
    seen, toc = set(), []
    def rep(m):
        txt = re.sub(r"<[^>]+>", "", m.group(1)).strip()
        base = re.sub(r"[^a-z0-9]+", "-", txt.lower()).strip("-")[:48] or "section"
        i, n = base, 2
        while i in seen: i, n = f"{base}-{n}", n + 1
        seen.add(i); toc.append((i, txt))
        return f'<h2 id="{i}">{m.group(1)}</h2>'
    return re.sub(r"<h2>(.*?)</h2>", rep, html_), toc

def build_post(p):
    canon = url(p)
    im = post_image(p)
    mins = max(2, round(words(p["body"]) / 200))
    org = {"@type": "Organization", "name": "Artist Bridge", "url": SITE + "/",
           "logo": {"@type": "ImageObject", "url": SITE + "/img/ab-lockup-dark.png"}}
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "Article", "headline": p["title"], "description": p["intro"], "image": (SITE + "/" + im[0]) if im else SITE + "/img/ab-share.jpg",
         "datePublished": iso(p["date"]), "dateModified": iso(p["date"]), "articleSection": p["cat"],
         "mainEntityOfPage": canon, "author": org, "publisher": org, "inLanguage": "en-IN"},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in p["faq"]]},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": "Updates", "item": SITE + "/updates.html"},
            {"@type": "ListItem", "position": 3, "name": p["title"], "item": canon}]}]}
    extra = (f'<meta property="article:published_time" content="{iso(p["date"])}">\n'
             f'<meta property="article:section" content="{esc(p["cat"])}">\n')
    more = sorted((x for x in posts if x["slug"] != p["slug"]), key=lambda x: x["cat"] != p["cat"])[:3]
    share = "https://wa.me/?text=" + __import__("urllib.parse").parse.quote(p["title"] + " " + canon)
    faq = "<h2>Frequently asked questions</h2>" + "".join(f"<h3>{esc(q)}</h3><p>{esc(a)}</p>" for q, a in p["faq"])
    body_html, toc = add_ids(p["body"])
    toc.append(("faq", "Frequently asked questions"))
    faq = faq.replace("<h2>", '<h2 id="faq">', 1)
    toc_html = "".join(f'<li><a href="#{i}">{esc(x)}</a></li>' for i, x in toc)
    alt = (f'<a class="ghost-pill" href="/{esc(p["alt"][1])}">{esc(p["alt"][0])}</a>' if p.get("alt") else "")
    body = (head(f'{p["title"]} | Artist Bridge', p["intro"], canon, "article", extra, ld, image=im) + header() +
     '<main class="in page uwrap ispost">\n  <article id="uPost">\n'
     f'    <nav class="ucrumb" aria-label="Breadcrumb"><a href="/">Home</a><span>/</span><a href="/updates.html">Updates</a><span>/</span><span>{esc(p["title"])}</span></nav>\n'
     f'    <p class="kicker">{esc(p["cat"])}</p>\n    <h1 class="uh">{esc(p["title"])}</h1>\n'
     f'    <p class="umeta"><time datetime="{iso(p["date"])}">{esc(p["date"])}</time>  |  {mins} min read</p>\n'
     + (f'    <figure class="uhero"><img src="/{esc(im[0])}" alt="{esc(p.get("imageAlt", ""))}" width="{im[1]}" height="{im[2]}" fetchpriority="high"></figure>\n' if im else "") +
     f'    <div class="ucols">\n    <div class="umain">\n'
     f'    <div class="utop"><p>{esc(p["top"])}</p><a class="dark-pill" href="{esc(p["wa"])}" target="_blank" rel="noopener">Get a quote on WhatsApp</a></div>\n'
     f'    <div class="ubody">{body_html}</div>\n'
     f'    <div class="ucta">\n      <h2>{esc(p["ctaH"])}</h2>\n      <p>{esc(p["ctaP"])}</p>\n'
     f'      <div class="ask"><a class="dark-pill" href="/#enquiry">Get a quote</a><a class="ghost-pill" href="{esc(p["wa"])}" target="_blank" rel="noopener">Message us on WhatsApp</a>{alt}</div>\n    </div>\n'
     f'    <div class="ubody ufaq">{faq}</div>\n    </div>\n'
     f'    <aside class="uside"><nav class="utoc" aria-label="In this article"><p class="utoc-h">In this article</p><ul>{toc_html}</ul></nav>'
     f'<div class="uq"><p>{esc(p["top"])}</p><a class="dark-pill" href="{esc(p["wa"])}" target="_blank" rel="noopener">Get a quote on WhatsApp</a></div></aside>\n    </div>\n'
     f'    <div class="ushare"><span>Share this post</span><a href="{esc(share)}" target="_blank" rel="noopener">WhatsApp</a><button type="button" id="pCopy" data-url="{canon}">Copy link</button></div>\n'
     '    <p class="kicker umore-k">More to read</p>\n    <div class="ugrid">' + "".join(card(x) for x in more) + '</div>\n  </article>\n</main>\n'
     f'<a class="uwa" href="{esc(p["wa"])}" target="_blank" rel="noopener" aria-label="Message us on WhatsApp">WhatsApp</a>\n' + FOOTER +
     '<script>(function(){var b=document.getElementById("pCopy");if(!b)return;b.onclick=function(){var t=this;try{navigator.clipboard.writeText(t.getAttribute("data-url")).then(function(){t.textContent="Link copied"},function(){t.textContent="Copy failed"})}catch(e){t.textContent="Copy failed"}}})();</script>\n'
     + tail + '</body></html>\n')
    d = os.path.join(ROOT, "updates", p["slug"])
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "index.html"), "w", encoding="utf8").write(body)

# ---------- list page ----------
def build_list():
    cats = ["All"] + list(dict.fromkeys(p["cat"] for p in posts))
    desc = "Expert guides on booking wedding singers, live bands, DJs and celebrity artists for weddings, corporate events, hotels and celebrations across India."
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "CollectionPage", "name": "Artist Bridge Updates", "url": SITE + "/updates.html", "description": desc},
        {"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": url(p), "name": p["title"]} for i, p in enumerate(posts)]},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": "Updates", "item": SITE + "/updates.html"}]}]}
    slugs = json.dumps([p["slug"] for p in posts])
    script = ('<script>(function(){var s=' + slugs + ';'
      'function r(){var h=decodeURIComponent((location.hash||"").slice(1));if(s.indexOf(h)>-1)location.replace("/updates/"+h+"/")}r();addEventListener("hashchange",r);'
      'var f=document.getElementById("uFil");if(!f)return;'
      'f.addEventListener("click",function(e){var b=e.target.closest("button");if(!b)return;var c=b.getAttribute("data-c");'
      '[].forEach.call(f.querySelectorAll("button"),function(x){x.setAttribute("aria-pressed",x===b)});'
      '[].forEach.call(document.querySelectorAll("#uGrid .ucard"),function(a){a.hidden=!(c==="All"||a.getAttribute("data-c")===c)})});})();</script>\n')
    body = (head("Artist Booking Guides & Event Entertainment Ideas | Artist Bridge", desc, SITE + "/updates.html", "website", "", ld) + header() +
     '<main class="in page uwrap">\n  <div id="uList">\n    <h1 class="sr">Artist Booking Guides, Entertainment Ideas &amp; Expert Advice</h1>\n    <p class="kicker">Latest updates</p>\n'
     '    <div class="ufil" id="uFil" role="group" aria-label="Filter updates">' +
     "".join(f'<button type="button" class="uf" aria-pressed="{"true" if c=="All" else "false"}" data-c="{esc(c)}">{esc(c)}</button>' for c in cats) + '</div>\n'
     '    <div class="ugrid" id="uGrid">' + "".join(card(p) for p in posts) + '</div>\n  </div>\n</main>\n'
     f'<a class="uwa" href="{WA}" target="_blank" rel="noopener" aria-label="Message us on WhatsApp">WhatsApp</a>\n' + script + FOOTER + tail + '</body></html>\n')
    open(os.path.join(ROOT, "updates.html"), "w", encoding="utf8").write(body)

# ---------- sitemap ----------
def build_sitemap(extra=()):
    static = ["", "top-artists.html", "events.html", "categories.html", "about.html", "updates.html", "join.html", "terms.html"]
    last = max(iso(p["date"]) for p in posts)
    rows = [f"<url><loc>{SITE}/{s}</loc>" + (f"<lastmod>{last}</lastmod>" if s == "updates.html" else "") + "</url>" for s in static]
    rows += [f"<url><loc>{url(p)}</loc><lastmod>{iso(p['date'])}</lastmod></url>" for p in posts]
    rows += list(extra)
    open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf8").write(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "\n".join(rows) + "\n</urlset>\n")

def build_all(sitemap_extra=()):
    shutil.rmtree(os.path.join(ROOT, "updates"), ignore_errors=True)
    for p in posts: build_post(p)
    build_list(); build_sitemap(sitemap_extra)

if __name__ == "__main__":
    build_all()
    print(f"built {len(posts)} posts")
