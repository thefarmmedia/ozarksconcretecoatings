"""Run python tools/publish.py (Python 3.10+ and Pillow) after editing projects.json.
Generated HTML is checked in. Netlify does not need a build command or Python.
"""
import json
import os
import re
from collections import defaultdict
from html import escape as h, unescape
from pathlib import Path
from xml.etree import ElementTree as ET

from PIL import Image

os.chdir(Path(__file__).resolve().parents[1])
ROOT = "https://ozarksconcretecoatings.com/"
DATA = json.loads(Path("tools/projects.json").read_text(encoding="utf-8-sig"))
PROJECTS = DATA["projects"]
COLORS = DATA["colors"]
LABEL = "Ozarks Concrete Coatings"
MARKER = "<!-- OCC generated. Edit tools/projects.json and run python tools/publish.py -->"
links = defaultdict(list)
generated = {}


def read(path):
    return Path(path).read_text(encoding="utf-8")


def save(path, content):
    Path(path).write_text(content, encoding="utf-8", newline="\n")


def link(slug, label):
    assert re.fullmatch("[a-z0-9-]+", slug)
    return f'<a href="/{slug}.html">{h(label)}</a>'


def photo(pair, lazy=True):
    path, alt = pair
    assert alt and re.fullmatch(r"[\w./-]+", path) and ".." not in path
    w, ht = Image.open(path).size
    small = "project-images/" + Path(path).stem + "-small.webp"
    responsive = ""
    if ("/" not in path or path.startswith("project-images/occ-")) and w > 560 and Path(small).is_file():
        responsive = f' srcset="/{small} 560w, /{path} {w}w" sizes="(max-width: 600px) 94vw, 560px"'
    load = 'loading="lazy"' if lazy else 'fetchpriority="high"'
    return f'<img src="/{path}"{responsive} width="{w}" height="{ht}" alt="{h(alt)}" {load}/>'


def card(p):
    return (f'<a href="/project-{p["slug"]}.html">{photo(p["photos"][0])}'
            f'<span>{h(p["title"])} →</span></a>')


def make_page(slug, p, parent, parent_name, content, photos, project=False):
    filename = slug + ".html"
    assert re.fullmatch("[a-z0-9-]+", slug) and filename not in generated
    assert not Path(filename).exists() or MARKER in read(filename)
    url = ROOT + filename
    title, desc = p["title"], p["description"]
    crumbs = [("Home", ROOT), (parent_name, ROOT + parent + ".html"), (title, url)]
    graph = [{"@type": "BreadcrumbList", "@id": url + "#breadcrumbs",
              "itemListElement": [{"@type": "ListItem", "position": i, "name": n, "item": u}
                                  for i, (n, u) in enumerate(crumbs, 1)]}]
    entity = {"@type": "WebPage" if project else "CollectionPage", "@id": url + "#page",
              "name": title, "url": url, "description": desc, "isPartOf": {"@id": ROOT + "#website"},
              "publisher": {"@id": ROOT + "#business"}, "breadcrumb": {"@id": url + "#breadcrumbs"},
              "image": [{"@type": "ImageObject", "contentUrl": ROOT + path, "caption": alt}
                        for path, alt in photos]}
    if project:
        entity["about"] = {"@id": ROOT + p["servicePage"] + ".html#service"}
        entity["contentLocation"] = {"@type": "Place", "name": p["city"] + ", " + p["state"]}
    graph.append(entity)
    data = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False,
                      indent=2).replace("<", "\\u003c")
    # Share the site's header, navigation, footer, and motion hooks with the blog.
    template = read("blog.html")
    prefix, rest = template.split("<main>", 1)
    prefix = re.sub(r'<script type="application/ld\+json">.*?</script>', "", prefix, flags=re.S)
    prefix = re.sub(r'<title>.*?<link rel="canonical"[^>]+>', lambda _: f"""<title>{h(title)}</title>
<meta name="description" content="{h(desc)}"/>
<link rel="canonical" href="{url}"/>
<meta property="og:title" content="{h(title)}"/>
<meta property="og:description" content="{h(desc)}"/>
<meta property="og:type" content="website"/>
<meta property="og:url" content="{url}"/>
<meta property="og:image" content="{ROOT + photos[0][0]}"/>
<script type="application/ld+json">{data}</script>""", prefix, count=1, flags=re.S)
    suffix = rest.split("</main>", 1)[1]
    generated[filename] = f"""{prefix}{MARKER}
<main>
<div class="breadcrumb" role="navigation" aria-label="Breadcrumb">
  <a href="/">Home</a><span aria-hidden="true">›</span>
  {link(parent, parent_name)}<span aria-hidden="true">›</span>
  <span class="breadcrumb-current" aria-current="page">{h(title)}</span>
</div>
<article class="occ-story">
{content}
<div class="case-links">{link('reviews', 'Customer reviews')} {link('gallery', 'All projects')} {link('colors', 'Flake colors')}</div>
</article>
<div class="cta-band"><h2>Plan your floor</h2>
<a class="btn btn-white" href="/instant-quote.html">Get a ballpark price</a>
<a class="btn btn-white" href="/contact.html#quote-form">Request an on-site estimate</a></div>
</main>{suffix}"""


def finder(items):
    rows = []
    for item in items:
        service = item["servicePage"]
        sector = "Residential" if "residential" in item.get("also", []) or service in ("garage-floors","basement-floors") else ("Commercial" if service in ("commercial","churches-schools") else "Other")
        rows.append([item["slug"],item["title"],item["photos"][0],COLORS[item["color"]]["label"] if item.get("color") else item["colorLabel"],item["city"],item["state"],item.get("type",item["service"]),service.replace("-"," ").title(),sector])
    payload = json.dumps(rows,ensure_ascii=False).replace("<", chr(92)+"u003c")
    return f'<div class="occ-find"><script type="application/json">{payload}</script></div><script src="/occ-gallery.js" defer></script>'


for p in PROJECTS:
    service, city = p["servicePage"], p["cityPage"]
    color = p.get("color")
    finish = link("color-" + color, COLORS[color]["label"]) if color else h(p["colorLabel"])
    area = p["city"] + ", " + p["state"] if city != "service-areas" else "Our service area"
    for key in {service, city, "gallery", *p.get("also", [])}:
        assert Path(key + ".html").exists()
        links[key].append(card(p))
    source = p.get("source")
    citation = ""
    if source:
        assert re.fullmatch(r"https://www\.facebook\.com/ozarksconcretecoatings/posts/[a-zA-Z0-9]+", source)
        citation = f'<p><a href="{h(source)}">View the original project on Facebook</a></p>'
    more = "".join(f"<figure>{photo(pair)}<figcaption>{h(pair[1])}</figcaption></figure>"
                   for pair in p["photos"][1:])
    related = ""
    seen = {p["slug"]}
    for label, subset in [("Same finish", [q for q in PROJECTS if color and q.get("color")==color]),
                          ("More in " + p["city"], [q for q in PROJECTS if (q["city"],q["state"])==(p["city"],p["state"])])]:
        picks = [q for q in subset if q["slug"] not in seen][:3]
        if picks:
            related += f'<h2>{h(label)}</h2><div class="occ-cards">' + "".join(map(card,picks)) + "</div>"
            seen.update(q["slug"] for q in picks)
    make_page("project-" + p["slug"], p, "gallery", "Project gallery", f"""
<div class="occ-feature"><div>
<span class="sec-label">{h(p['city'])}, {h(p['state'])} · Completed project</span>
<h1>{h(p['title'])}</h1>
<p>{h(p['body'])}</p>
<p>{finish}</p>
<p>{link(service, p['service'])} · {link(city, area)}</p>
</div>{photo(p["photos"][0], False)}</div>
<h2>What to consider for a similar floor</h2>
<p>{h(p['detail'])}</p>{more}{citation}{related}<script defer src="/occ-gallery.js"></script>""", p["photos"], True)

for key, c in COLORS.items():
    examples = [p for p in PROJECTS if p.get("color") == key]
    assert examples, "Only publish colors with a documented installation"
    pictures = [p["photos"][0] for p in examples]
    swatch = [c["swatch"], c["label"] + " sample"] if c.get("swatch") else pictures[0]
    links["colors"].append(f'<a href="/color-{key}.html">{photo(pictures[0])}<span>{h(c["label"])} on a finished floor →</span></a>')
    make_page("color-" + key, c, "colors", "Flake colors", f"""
<div class="occ-feature"><div>
<span class="sec-label">Installed finishes</span><h1>{h(c["label"])}</h1>
<p>{h(c["body"])}</p><p>{h(c["advice"])}</p>
</div>{photo(swatch, False)}</div>
<h2>See the installation</h2>{finder(examples) if len(examples)>12 else ""}
<div class="occ-cards">{''.join(card(p) for p in examples[:12])}</div>""",
              ([swatch] if swatch not in pictures else []) + pictures)

for path, content in generated.items():
    save(path, content)
for path in Path(".").glob("*.html"):
    if path.name in generated:
        continue
    src = read(path)
    if MARKER in src:
        raise ValueError(f"Plan a redirect for retired page {path} before removing it")
    html = re.sub(r'<!-- projects:start -->.*?<!-- projects:end -->\n?', '', src, flags=re.S)
    if path.stem in links:
        heading = "Flake colors on real floors" if path.stem == "colors" else "Featured installations"
        cards = "\n".join(links[path.stem][:12] if path.stem != "colors" else links[path.stem])
        filters = finder(PROJECTS) if path.stem == "gallery" else ""
        block = f"""<!-- projects:start -->
<section class="occ-stories">
<h2>{heading}</h2>{filters}
<div class="occ-cards">{cards}</div>
</section>
<!-- projects:end -->
"""
        anchor = '<div class="related-pages"'
        if path.stem == "colors":
            anchor = "<!-- INSTALLED FLOORS GALLERY -->"
        if path.stem == "gallery":
            anchor = '<section class="gallery-section" id="sec-garages">'
        assert anchor in html
        html = html.replace(anchor, block + anchor, 1)
    if html != src:
        save(path, html)

# Preserve existing entries and order. Add each new project/color exactly once.
sitemap = read("sitemap.xml")
urls = {x.text for x in ET.fromstring(sitemap).iterfind(".//{*}loc")}
entries = "".join(f"  <url><loc>{ROOT}{path}</loc></url>\n" for path in sorted(generated)
                  if ROOT + path not in urls)
if entries:
    save("sitemap.xml", sitemap.replace("</urlset>", entries + "</urlset>"))

# Explicit routes avoid catching assets, requests for missing pages or Netlify Forms.
aliases = json.loads(read("tools/legacy.json"))
for path in sorted(Path(".").glob("*.html")):
    if path.name != "404.html":
        aliases[path.stem] = "" if path.stem == "index" else path.name
rules = ["# Generated by tools/publish.py. Netlify treats /name and /name/ alike."]
for src, dest in sorted(aliases.items()):
    assert not src.startswith("/") and src != dest and dest not in aliases
    assert not dest or Path(dest).is_file()
    rules.append(f"/{src} {ROOT}{dest} 301!")
save("_redirects", "\n".join(rules) + "\n")
