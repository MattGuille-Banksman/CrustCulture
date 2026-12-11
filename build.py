#!/usr/bin/env python3
"""Builds the Crust Culture website into the public/ folder.

Netlify runs this on every deploy (see netlify.toml), so edits made in the
admin area at /admin go live automatically. You can also run it yourself:
    python3 build.py

Where things live:
    content/   the words, menu, reviews and blog posts (edited through /admin)
    src/       page templates: layout and design
    assets/    shared CSS and JavaScript
    img/       photos (uploads from /admin go in img/uploads)
Uses only the Python standard library, so there is nothing to install.
"""
import html, json, os, re, shutil
from datetime import date

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, 'public')
SITE = 'https://crustculture.uk'
OG_IMG = SITE + '/og-image.jpg'
OG_ALT = 'Crust Culture stonebaked pizza logo over hands topping a pizza'
ARROW = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" aria-hidden="true"><path d="M4 12h15M13 6l6 6-6 6"/></svg>'
STAR = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2.5l2.9 6 6.6.9-4.8 4.6 1.2 6.5L12 17.4l-5.9 3.1 1.2-6.5L2.5 9.4l6.6-.9z"/></svg>'
STATIC = ['img', 'assets', 'admin', '404.html', 'favicon.ico', 'favicon-48.png', 'favicon-96.png', 'favicon-192.png', 'apple-touch-icon.png',
          'logo-h.svg', 'logo.svg', 'og-image.jpg', 'robots.txt']

esc = lambda s: html.escape(str(s or ''), quote=False).replace('"', '&quot;')
read = lambda *p: open(os.path.join(ROOT, *p), encoding='utf-8').read()
load = lambda *p: json.loads(read(*p))


# ---------- a small Markdown converter (headings, paragraphs, lists, links, bold, italic, images) ----------
def md_inline(t):
    t = esc(t)
    t = re.sub(r'!\[([^\]]*)\]\(([^)\s]+)\)', r'<img src="\2" alt="\1" loading="lazy">', t)
    t = re.sub(r'\[([^\]]+)\]\(([^)\s]+)\)', lambda m: f'<a href="{m.group(2)}"' + (' target="_blank" rel="noopener"' if m.group(2).startswith('http') else '') + f'>{m.group(1)}</a>', t)
    t = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', t)
    t = re.sub(r'(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])', r'<em>\1</em>', t)
    t = re.sub(r'(?<!\w)_(?!\s)(.+?)(?<!\s)_(?!\w)', r'<em>\1</em>', t)
    return t.replace('  \n', '<br>').replace('\n', ' ')


def md(text):
    out = []
    for block in re.split(r'\n\s*\n', (text or '').replace('\r\n', '\n').strip()):
        block = block.strip()
        if not block:
            continue
        if re.match(r'#{1,6}\s', block):
            out.append('<h3>' + md_inline(re.sub(r'^#{1,6}\s+', '', block)) + '</h3>')
        elif all(re.match(r'\s*[-*+]\s', l) for l in block.split('\n')):
            items = [md_inline(re.sub(r'^\s*[-*+]\s+', '', l)) for l in block.split('\n')]
            out.append('<ul>' + ''.join('<li>' + i + '</li>' for i in items) + '</ul>')
        elif all(re.match(r'\s*\d+[.)]\s', l) for l in block.split('\n')):
            items = [md_inline(re.sub(r'^\s*\d+[.)]\s+', '', l)) for l in block.split('\n')]
            out.append('<ol>' + ''.join('<li>' + i + '</li>' for i in items) + '</ol>')
        else:
            out.append(f'<p>{md_inline(block)}</p>')
    return ''.join(out)


def fill(tpl, **values):
    def sub(m):
        k = m.group(1)
        if k not in values:
            raise KeyError(f'No value for {{{{{k}}}}}')
        return str(values[k])
    return re.sub(r'\{\{([a-z_0-9]+)\}\}', sub, tpl)


def slugify(s):
    return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')


# ---------- content ----------
home = load('content', 'home.json')
menu = load('content', 'menu.json')
reviews = load('content', 'reviews.json')
book = load('content', 'book-us.json')
about = load('content', 'about.json')
contact = load('content', 'contact.json')
POSTS = []
for f in sorted(os.listdir(os.path.join(ROOT, 'content', 'posts'))):
    if f.endswith('.json'):
        p = load('content', 'posts', f)
        if p.get('draft'):
            continue
        p['slug'] = slugify(p.get('slug') or f[:-5])
        p['url'] = f"/blog/{p['slug']}/"
        p['date'] = str(p.get('date') or date.today().isoformat())[:10]
        p['image'] = p.get('image') or '/img/oven.jpg'
        if not p['image'].startswith(('/', 'http')):
            p['image'] = '/' + p['image']
        POSTS.append(p)
POSTS.sort(key=lambda p: (p['date'], p['title']), reverse=True)

header = read('src', 'partials', 'header.html')
footer = read('src', 'partials', 'footer.html')
banner = read('src', 'partials', 'cookie-banner.html')
fonts = ('<link rel="preconnect" href="https://fonts.googleapis.com">\n<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
         '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Anton&family=Alfa+Slab+One&family=Archivo+Black&family=Inter:wght@400;500;600;700&display=swap">')
business = load('src', 'partials', 'business.json')

TAGS = {'Vegetarian': '<span class="tg v">V</span>', 'New': '<span class="tg n">New</span>', 'Spicy': '<span class="tg s">Spicy</span>'}


def menu_row(it):
    tags = ''.join(TAGS.get(t, '') for t in (it.get('tags') or []))
    d = it.get('description')
    return f'<div class="mrow"><b>{esc(it["name"])}{tags}</b>' + (f'<small>{esc(d)}</small>' if d else '') + '</div>'


def card(p, h='h3'):
    return (f'<a class="post-card" href="{p["url"]}"><div class="im"><img src="{esc(p["image"])}" alt="" loading="lazy"></div>'
            f'<div class="bd"><span class="k">{esc(p.get("category"))}</span><{h}>{esc(p["title"])}</{h}><p>{esc(p.get("summary"))}</p><span class="go">Read post</span></div></a>')


def review_card(r, clone=False):
    stars = max(1, min(5, int(r.get('stars') or 5)))
    return (f'<div class="rev"' + (' aria-hidden="true"' if clone else '') + f'><div class="stars" role="img" aria-label="{stars} out of 5 stars">{STAR * stars}</div>'
            f'<span class="q" aria-hidden="true">“</span><p>{esc(r.get("text"))}</p><span class="who">{esc(r.get("name"))}</span></div>')


def crumbs(items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList",
            "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + u} for i, (n, u) in enumerate(items)]}


def head(title, desc, path, lds=(), extra='', og_type='website', image=None):
    url = SITE + path
    img = image or OG_IMG
    ld = ''.join('<script type="application/ld+json">\n' + json.dumps(l, ensure_ascii=False, separators=(',', ':')) + '\n</script>\n' for l in lds)
    return f'''<!DOCTYPE html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{url}">
<meta name="theme-color" content="#140B09">
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" type="image/png" href="/favicon-48.png" sizes="48x48">
<link rel="icon" type="image/png" href="/favicon-96.png" sizes="96x96">
<link rel="icon" type="image/png" href="/favicon-192.png" sizes="192x192">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="Crust Culture">
<meta property="og:locale" content="en_GB">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{OG_IMG}">
<meta property="og:image:secure_url" content="{OG_IMG}">
<meta property="og:image:type" content="image/jpeg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{OG_ALT}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(title)}">
<meta name="twitter:description" content="{esc(desc)}">
<meta name="twitter:image" content="{OG_IMG}">
<meta name="twitter:image:alt" content="{OG_ALT}">
{fonts}
<link rel="stylesheet" href="/assets/site.css">
{ld}{extra}{banner}</head>
<body>
'''


written = []


def page(path, nav, title, desc, body, lds=(), extra='', og_type='website'):
    h = header
    if nav:
        h = h.replace(f'data-nav="{nav}">', f'data-nav="{nav}" aria-current="page">', 1)
    doc = head(title, desc, path, lds, extra, og_type) + h + '<main>\n' + body + '\n</main>\n\n' + footer + '\n<script src="/assets/site.js" defer></script>\n</body>\n</html>\n'
    # Put a space between a label and its value (for example "Call or text" and the number), so search
    # engines read them as separate words. Browsers lay these out on separate lines either way.
    doc = re.sub(r'</(b|small|strong)><(span|b|small)([ >])', r'</\1> <\2\3', doc)
    f = os.path.join(OUT, path.strip('/'), 'index.html') if path != '/' else os.path.join(OUT, 'index.html')
    os.makedirs(os.path.dirname(f), exist_ok=True)
    open(f, 'w', encoding='utf-8').write(doc)
    written.append(path)


def tpl(name):
    return read('src', 'pages', name + '.html')


def trim_desc(s, n=155):
    s = re.sub(r'\s+', ' ', s or '').strip()
    return s if len(s) <= n else s[:n - 1].rsplit(' ', 1)[0].rstrip(',.:;') + '…'


HOME = ('Home', '/')

# ---------- build ----------
if os.path.exists(OUT):
    shutil.rmtree(OUT)
os.makedirs(OUT)
for item in STATIC:
    src = os.path.join(ROOT, item)
    if os.path.isdir(src):
        shutil.copytree(src, os.path.join(OUT, item))
    elif os.path.exists(src):
        shutil.copy2(src, os.path.join(OUT, item))

# Home
rev_list = [r for r in reviews.get('reviews') or [] if (r.get('text') or '').strip()]
reviews_html = ''
if rev_list:
    reviews_html = fill(read('src', 'partials', 'reviews.html'),
                        google_reviews_link=esc(reviews.get('google_reviews_link') or 'https://share.google/X55xjKmPpVLw1BhaC'),
                        review_cards=''.join(review_card(r) for r in rev_list) + ''.join(review_card(r, True) for r in rev_list))
OLD_LINKS = {'menu': '/menu/', 'book-us': '/book-us/', 'blog': '/blog/', 'about': '/about/', 'contact': '/contact/', 'privacy': '/privacy/',
             'post-pubs': '/blog/pizza-pop-up-for-pubs/', 'post-booking': '/blog/how-to-book-pizza-for-your-event/', 'post-stone': '/blog/what-stonebaked-means/'}
old_hash = '<script>/* Old links like crustculture.uk/#menu go to the new pages */(function(){var m=' + json.dumps(OLD_LINKS) + ';var h=location.hash.slice(1);if(m[h])location.replace(m[h]);})();</script>\n'
biz = dict(business)
biz['url'] = SITE + '/'
page('/', 'home', 'Crust Culture | Stonebaked Pizza Pop Up, Huddersfield', business.get('description', ''),
     fill(tpl('home'), hero_line1=esc(home['hero_line1']), hero_line2=esc(home['hero_line2']), hero_text=esc(home['hero_text']),
          intro_text=esc(home['intro_text']), menu_home=''.join(menu_row(i) for i in menu['pizzas']),
          extras_home=''.join(f'<li>{esc(i["name"])}</li>' for i in menu['extras']),
          post_cards=''.join(card(p) for p in POSTS[:3]), reviews_section=reviews_html),
     [biz, {"@context": "https://schema.org", "@type": "WebSite", "name": "Crust Culture", "url": SITE + "/"}], old_hash)

# Menu
cols = (f'<div class="menu-sec"><h2 class="cap">Pizzas</h2>' + ''.join(menu_row(i) for i in menu['pizzas']) + '</div>'
        f'<div class="menu-sec"><h2 class="cap">Extras</h2>' + ''.join(menu_row(i) for i in menu['extras']) + '</div>')
page('/menu/', 'menu', 'Menu | Crust Culture Stonebaked Pizza',
     'Our stonebaked pizza menu, from the classics to the specials that make us stand out. Hand stretched dough, baked on stone to order.',
     fill(tpl('menu'), specials_note=esc(menu['specials_note']), allergens=esc(menu['allergens']), menu_cols=cols),
     [crumbs([HOME, ('Menu', '/menu/')])])

# Book us
page('/book-us/', None, 'Book Us | Pizza for Pubs, Parties and Weddings | Crust Culture',
     'Book the Crust Culture pizza pop up for your pub, party, wedding or event in Huddersfield, Yorkshire and beyond. Tell us your date and we will be in touch.',
     fill(tpl('book-us'), intro=esc(book['intro']), bring=''.join(f'<li>{esc(x)}</li>' for x in book['bring']),
          need=''.join(f'<li>{esc(x)}</li>' for x in book['need']), deposit=esc(book['deposit'])),
     [crumbs([HOME, ('Book us', '/book-us/')])])

# About
page('/about/', 'about', 'About Us | Crust Culture',
     'Meet Crust Culture, the independent stonebaked pizza pop up started in Huddersfield in 2023. Proper dough, proper heat, proper pizza.',
     fill(tpl('about'), story=md(about['story']).replace('</p><p>', '</p>\n      <p>')),
     [crumbs([HOME, ('About', '/about/')])])

# Contact
page('/contact/', 'contact', 'Contact | Crust Culture',
     'Get in touch with Crust Culture. Call or text 07908 147711, email crustculture@outlook.com or send us a message about your event.',
     fill(tpl('contact'), intro=md_inline(contact['intro'])),
     [crumbs([HOME, ('Contact', '/contact/')])])

# Blog index
page('/blog/', 'blog', 'Blog | Crust Culture',
     'Tips and stories from the Crust Culture pizza pop up: pizza nights for pubs, how to book pizza for your event and why stone baking makes a better pizza.',
     fill(tpl('blog'), post_cards=''.join(card(p, 'h2') for p in POSTS)),
     [crumbs([HOME, ('Blog', '/blog/')]),
      {"@context": "https://schema.org", "@type": "Blog", "name": "Crust Culture blog", "url": SITE + "/blog/",
       "blogPost": [{"@type": "BlogPosting", "headline": p['title'], "url": SITE + p['url'], "datePublished": p['date']} for p in POSTS]}])

# Posts
for p in POSTS:
    others = [o for o in POSTS if o is not p][:2]
    desc = p.get('summary') or ''
    if len(desc) < 70:
        desc += ' From the Crust Culture stonebaked pizza pop up in Huddersfield.'
    page(p['url'], 'blog', f'{p["title"]} | Crust Culture', trim_desc(desc),
         fill(tpl('post'), image=esc(p['image']), category=esc(p.get('category')), title=esc(p['title']), body=md(p.get('body')),
              related=''.join(card(o) for o in others)),
         [crumbs([HOME, ('Blog', '/blog/'), (p['title'], p['url'])]),
          {"@context": "https://schema.org", "@type": "BlogPosting", "headline": p['title'], "description": p.get('summary'),
           "image": SITE + p['image'] if p['image'].startswith('/') else p['image'], "url": SITE + p['url'], "mainEntityOfPage": SITE + p['url'],
           "datePublished": p['date'], "inLanguage": "en-GB",
           "author": {"@type": "Organization", "name": "Crust Culture", "url": SITE + "/"},
           "publisher": {"@type": "Organization", "name": "Crust Culture", "logo": {"@type": "ImageObject", "url": SITE + "/apple-touch-icon.png"}}}],
         og_type='article')

# Legal pages
page('/privacy/', None, 'Privacy Policy | Crust Culture',
     'How Crust Culture Ltd collects, uses and protects your personal information when you contact us or book our pizza pop up.',
     tpl('privacy'), [crumbs([HOME, ('Privacy policy', '/privacy/')])])
page('/cookies/', None, 'Cookie Policy | Crust Culture',
     'Which cookies the Crust Culture website uses, why we use them and how you can control them. No advertising or tracking cookies.',
     tpl('cookies'), [crumbs([HOME, ('Cookie policy', '/cookies/')])])

# Sitemap
today = date.today().isoformat()
post_dates = {p['url']: p['date'] for p in POSTS}
pri = {'/': '1.0', '/menu/': '0.9', '/book-us/': '0.9', '/privacy/': '0.3', '/cookies/': '0.3'}
open(os.path.join(OUT, 'sitemap.xml'), 'w').write(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
    ''.join(f'  <url><loc>{SITE}{u}</loc><lastmod>{post_dates.get(u, today)}</lastmod><priority>{pri.get(u, "0.7")}</priority></url>\n' for u in written) +
    '</urlset>\n')

print(f'Built {len(written)} pages into public/: ' + ', '.join(written))
