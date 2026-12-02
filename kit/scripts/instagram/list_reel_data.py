"""Data for the AI Tools list reel (docs/list-reel-playbook.md): which category today, and its tools from the live site.

    python3 list_reel_data.py pick YYYY-MM-DD noon|evening [SKIP]   # prints "SLUG PART PARTS" for this slot (Tue, Thu, Sat, rotating);
                                                                    # SKIP=1,2.. takes the next ones in the rotation
    python3 list_reel_data.py seed YYYY-MM-DD noon|evening   # music_seed for WORK/list.json
    python3 list_reel_data.py fetch SLUG WORK PART           # WORK/list.json + WORK/src/<icon>.png for that part, from https://incbusiness.in

A reel shows at most 13 tools (7 a column) so names and links stay big. A category with more tools is split
into uneven parts so the count changes from reel to reel (20 tools = 13 + 7, 12 + 8, 11 + 9, 9 + 11, 8 + 12 or
7 + 13, never 10 + 10; see sizes()); categories with fewer than 6 tools are skipped.
    python3 list_reel_data.py cover YYYY-MM-DD noon|evening WORK   # WORK/cover.json: colour world, layout, number and 3D prop set;
                                                                   # you only write its "lines" (the title), see the playbook

Everything comes from the live category page (/ai-tools/SLUG) and each tool's page (/ai-tool/...), where the
official website link is read. Nothing is typed in by hand.
"""
import datetime, html, json, pathlib, re, sys, urllib.request

SITE = 'https://incbusiness.in'
UA = {'User-Agent': 'Mozilla/5.0 (Macintosh; incbusiness reel kit)'}   # the server refuses requests without a browser-like agent
# 3 reels a week since 26 Nov 2026 (before: 2 a day). FIRST is the rotation position of the reel on START:
# Design Part 1, as the last reel that went out was Social Media Part 2 (23 Nov, noon).
START = datetime.date(2026, 11, 26)
FIRST = 10
DAYS = (1, 3, 5)   # Tue, Thu, Sat (Monday = 0)
SLOTS = ('noon', 'evening')   # one reel a reel day: both slots give the same one (a second reel that day: SKIP)
# rotation order (the category list on the site, marketing first); new categories on the site are added at the end
ORDER = ('marketing sales e-commerce email seo social-media design logo-branding video-editing voice-audio writing customer-support '
         'hr-hiring finance-accounting productivity meetings-notes coding website-builders research presentations chatbots image-generation '
         'photo-editing transcription translation ai-agents automation data-analysis spreadsheets project-management crm lead-generation ads '
         'content-repurposing ai-avatars music podcasting youtube thumbnails resume legal education note-taking scheduling chatbot-builders '
         'whatsapp voice-agents ai-search pdf forms-surveys app-builders ux-ui-design 3d interior-design real-estate healthcare restaurants '
         'tax-gst cybersecurity ai-detection grammar storytelling influencer-marketing reviews inventory').split()


def get(url, binary=False):
    __import__('time').sleep(.4)   # be gentle: the server rate-limits (429) bursts of requests
    for attempt in range(4):   # the site sometimes times out once: try again before giving up
        try:
            data = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40).read()
            return data if binary else data.decode('utf-8', 'replace')
        except Exception:
            if attempt == 3:
                raise
            __import__('time').sleep(3 * (attempt + 1))


def categories():
    page = get(f'{SITE}/ai-tools/marketing')
    live = list(dict.fromkeys(re.findall(r'href="(?:https://incbusiness\.in)?/ai-tools/([a-z0-9-]+)"', page)))
    return [c for c in ORDER if c in live] + [c for c in live if c not in ORDER]


def index(day, slot):
    """Rotation position: one step per reel day (a day that isn't one takes the reel of the next reel day)."""
    if slot not in SLOTS:
        sys.exit('slot: noon or evening')
    def count(d):   # reel days before d
        n = (d - datetime.date(2026, 1, 5)).days   # a Monday
        return n // 7 * len(DAYS) + sum(x < n % 7 for x in DAYS)
    return FIRST + count(datetime.date.fromisoformat(day)) - count(START)


MAX, MIN = 12, 6


def sizes(slug, n):
    """Tools in each part of a category of n tools. Two parts are split unevenly, avoiding 10 (the old look), and the
    split depends only on the category and n, so Part 1 and Part 2 always fit together."""
    parts = -(-n // MAX)
    if parts != 2:
        q, r = divmod(n, parts)
        return [q + (i < r) for i in range(parts)]
    TOP = 13   # one part may go up to 13 (7 rows in a column) so counts spread wider: 20 = 13+7 ... 7+13
    pairs = [(a, n - a) for a in range(MIN, TOP + 1) if MIN <= n - a <= TOP]
    for ok in (lambda p: 10 not in p and min(p) >= 7 and p[0] != p[1], lambda p: 10 not in p and min(p) > MIN, lambda p: 10 not in p, lambda p: True):
        good = [p for p in pairs if ok(p)]
        if good:
            break
    k = ORDER.index(slug) if slug in ORDER else sum(map(ord, slug))
    return list(good[(k * 5 + k // 4) % len(good)])


def units():
    """Every reel in the rotation: (category, part, parts), in category order."""
    out = []
    for c in categories():
        n = len(re.findall(r'<li class="dir-row"', get(f'{SITE}/ai-tools/{c}')))
        if n >= MIN:
            parts = len(sizes(c, n))
            out += [(c, p, parts) for p in range(1, parts + 1)]
    return out


def pick(day, slot, skip=0):
    u = units()
    return '%s %d %d' % u[(index(day, slot) + skip) % len(u)]


# the 3D prop on each category's cover (cover3d/engine.html PROPS)
PROP = {'marketing': 'mega', 'sales': 'chart', 'e-commerce': 'cart', 'email': 'envelope', 'seo': 'magnifier', 'social-media': 'at',
        'design': 'palette', 'logo-branding': 'star', 'video-editing': 'clapper', 'voice-audio': 'mic', 'writing': 'pencil',
        'customer-support': 'headphones', 'hr-hiring': 'person', 'finance-accounting': 'coin', 'productivity': 'rocket',
        'meetings-notes': 'calendar', 'coding': 'code', 'website-builders': 'browser', 'research': 'magnifier', 'presentations': 'bulb',
        'chatbots': 'bubble', 'image-generation': 'camera', 'photo-editing': 'camera', 'transcription': 'paper', 'translation': 'bubble',
        'ai-agents': 'robot', 'automation': 'gear', 'data-analysis': 'chart', 'spreadsheets': 'sheet', 'project-management': 'calendar',
        'crm': 'person', 'lead-generation': 'magnifier', 'ads': 'mega', 'content-repurposing': 'gear', 'ai-avatars': 'robot', 'music': 'note',
        'podcasting': 'mic', 'youtube': 'play', 'thumbnails': 'camera', 'resume': 'paper', 'legal': 'scales', 'education': 'bulb',
        'note-taking': 'pencil', 'scheduling': 'calendar', 'chatbot-builders': 'robot', 'whatsapp': 'phone', 'voice-agents': 'headphones',
        'ai-search': 'magnifier', 'pdf': 'paper', 'forms-surveys': 'sheet', 'app-builders': 'phone', 'ux-ui-design': 'palette', '3d': 'box',
        'interior-design': 'armchair', 'real-estate': 'house', 'healthcare': 'cross', 'restaurants': 'cup', 'tax-gst': 'coin',
        'cybersecurity': 'shield', 'ai-detection': 'magnifier', 'grammar': 'pencil', 'storytelling': 'books', 'influencer-marketing': 'star',
        'reviews': 'star', 'inventory': 'box'}


def seed(day, slot):
    """music_seed for list.json: the date + the rotation step, so all 6 music styles and 10 hooks come round."""
    return int(day.replace('-', '') + str(index(day, slot) * 7 % 10))


def cover(day, slot, work):
    work = pathlib.Path(work)
    L = json.loads((work / 'list.json').read_text())
    pals = json.loads((pathlib.Path(__file__).parent / 'cover3d' / 'palettes.json').read_text())
    i = index(day, slot)
    P = pals[(i * 7) % len(pals)]          # step 7 through 15 palettes: neighbours never share a colour world
    accent = P['accent'] if P['accent'].lower() != P['mat']['c'].lower() else P['text']
    cfg = {'layout': 'L1' if i % 2 == 0 else 'L2', 'bg': P['bg'], 'grid': P['grid'], 'logo': P['logo'], 'rim': P['rim'],
           'lines': [{'t': 'WRITE ME', 's': 150, 'c': P['text']}, {'t': 'WRITE ME', 's': 170, 'c': P['accent'], 'i': 1}],
           'num': str(len(L['tools'])), 'mat': P['mat'],
           'prop': {'kind': PROP.get(L['category'], 'rocket'), 'a': accent, 'b': P['prop_b']}}
    cfg['extra'] = {'t': f"Part {L['part_no']}" if L.get('parts', 1) > 1 else 'tools', 'c': P['text']}
    (work / 'cover.json').write_text(json.dumps(cfg, indent=1, ensure_ascii=False))
    shapes = ['"Your <topic> stack" (2 lines)', 'a short question ("Still writing ads by hand?")', '"<verb> <result> faster" ("Close deals faster")',
              '"Not just <famous tool>"', '"<topic>, sorted" or "<topic>, done"', 'a promise from the blurb in 3-5 words ("Ask your docs anything")']
    print(json.dumps({'title_shape': shapes[i % len(shapes)], 'blurb': L.get('blurb', ''), 'layout': cfg['layout'], 'palette': P['name'], 'prop': cfg['prop']['kind'], 'title_colour': P['text'], 'accent_colour': P['accent']}))


def fetch(slug, work, part=1):
    work = pathlib.Path(work); (work / 'src').mkdir(parents=True, exist_ok=True)
    page = get(f'{SITE}/ai-tools/{slug}')
    m = re.search(r'<title>Best AI (.+?) Tools', page)
    name = html.unescape(m.group(1)) if m else slug.replace('-', ' ').title()
    b = re.search(r'</h1>\s*<p[^>]*>(.*?)</p>', page, re.S)
    blurb = html.unescape(re.sub('<[^>]+>', '', b.group(1))).strip() if b else ''
    rows = re.findall(r'<a href="(https://incbusiness\.in/ai-tool/[^"]+)">(.*?)</a>\s*</li>', page, re.S)
    per = sizes(slug, len(rows)) if rows else [0]
    parts = len(per)
    if not 1 <= part <= parts:
        sys.exit(f'{slug} has {len(rows)} tools: {parts} part(s), no part {part}.')
    start = sum(per[:part - 1])
    rows = rows[start:start + per[part - 1]]
    tools = []
    for url, body in rows:
        nm = re.search(r'<h2>\s*\d+\.\s*(.*?)</h2>', body, re.S)
        if not nm:
            continue
        tname = html.unescape(re.sub('<[^>]+>', '', nm.group(1))).strip()
        icon = re.search(r'/storage/tool-icons/([^"]+)\.png', body)
        tp = get(url)
        ext = [x for x in dict.fromkeys(re.findall(r'href="(https?://[^"]+)"', tp))
               if not re.search(r'incbusiness\.in|//(chat\.)?whatsapp\.com|//wa\.me|//(www\.)?(instagram|facebook|linkedin|twitter|x)\.com|fonts\.googleapis|fonts\.gstatic|//cdn', x)]
        if not ext:
            print(f'skip {tname}: no website link on its page', file=sys.stderr)
            continue
        link = re.sub(r'^https?://(www\.)?', '', ext[0]).split('?')[0].rstrip('/')
        key = icon.group(1) if icon else re.sub(r'[^a-z0-9.]+', '-', tname.lower())
        dest = work / 'src' / f'{key}.png'
        try:
            if not icon:
                raise ValueError
            dest.write_bytes(get(f'{SITE}/storage/tool-icons/{key}.png', binary=True))
        except Exception:
            from PIL import Image, ImageDraw, ImageFont   # no logo saved on the site: a plain letter tile
            im = Image.new('RGB', (64, 64), '#EDB516'); d = ImageDraw.Draw(im)
            try:
                f = ImageFont.truetype('DejaVuSans-Bold.ttf', 36)
            except Exception:
                f = ImageFont.load_default()
            d.text((32, 32), tname[0].upper(), fill='#000', font=f, anchor='mm'); im.save(dest)
        tools.append({'name': tname, 'icon': key, 'link': link})
    n = len(tools)
    out = {'category': slug, 'category_name': name, 'blurb': blurb, 'url': f'{SITE}/ai-tools/{slug}',
           'title': f'AI tools for <span class=y>{html.escape(name)}</span>', 'part': f'Part {part}' if parts > 1 else '',
           'part_no': part, 'parts': parts, 'start': start + 1, 'length': 16, 'tools': tools}
    (work / 'list.json').write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print(json.dumps({'category': slug, 'name': name, 'part': part, 'parts': parts, 'tools': n, 'numbers': f'{start + 1}-{start + n}'}))
    if n < MIN:
        sys.exit(f'Only {n} tools with a website link: too few for a list reel (needs {MIN}). Use the next one in the rotation.')


if __name__ == '__main__':
    if len(sys.argv) in (4, 5) and sys.argv[1] == 'pick':
        print(pick(sys.argv[2], sys.argv[3], int(sys.argv[4]) if len(sys.argv) == 5 else 0))
    elif len(sys.argv) == 4 and sys.argv[1] == 'seed':
        print(seed(sys.argv[2], sys.argv[3]))
    elif len(sys.argv) == 5 and sys.argv[1] == 'cover':
        cover(sys.argv[2], sys.argv[3], sys.argv[4])
    elif len(sys.argv) in (4, 5) and sys.argv[1] == 'fetch':
        fetch(sys.argv[2], sys.argv[3], int(sys.argv[4]) if len(sys.argv) == 5 else 1)
    else:
        sys.exit(__doc__)
