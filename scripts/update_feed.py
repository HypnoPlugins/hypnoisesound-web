#!/usr/bin/env python3
"""Refresh data/feed.json: the latest Hypnoise releases (Deezer, with Bandcamp
links when the release is there) and the latest uploads of the YouTube channel.

Runs every day from .github/workflows/update-feed.yml. Standard library only.
If a source fails, the previous data for that part is kept.
"""
import html, json, os, re, sys, urllib.request, xml.etree.ElementTree as ET
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FEED = os.path.join(ROOT, 'data', 'feed.json')
LINKS = os.path.join(ROOT, 'data', 'links.json')      # manual title -> URL overrides
COVERS = os.path.join(ROOT, 'img', 'cov', 'auto')
THUMBS = os.path.join(ROOT, 'img', 'live')

DEEZER_ARTIST = 1210596                                # Hypnoise
YT_CHANNEL = 'UCuCILZvdKY9KW1LeJep1uuw'                # youtube.com/c/hypnoisepsytrance
BANDCAMPS = ['https://hypnoise.bandcamp.com', 'https://maharettarecords.bandcamp.com',
             'https://digitalom.bandcamp.com']
LATEST = 12
VIDEOS = 8
UA = {'User-Agent': 'Mozilla/5.0 (hypnoisesound.com feed updater)'}


def get(url, timeout=30):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout) as r:
        return r.read()


def getjson(url):
    return json.loads(get(url))


def norm(t):
    t = t.lower().replace('remix', 'rmx').replace('(rs)', '').replace('&', 'and')
    return re.sub(r'[^a-z0-9]', '', t)


def save_image(url, path):
    if os.path.exists(path):
        return True
    try:
        data = get(url)
    except Exception as e:
        print('  image failed', url, e, file=sys.stderr)
        return False
    if len(data) < 2000:
        return False
    with open(path, 'wb') as f:
        f.write(data)
    return True


def bandcamp_index():
    """One title index per Bandcamp site, in BANDCAMPS order (the buy link prefers the first)."""
    sites = []
    for base in BANDCAMPS:
        idx = {}
        sites.append(idx)
        try:
            s = get(base + '/music').decode('utf-8', 'ignore')
        except Exception as e:
            print('bandcamp failed', base, e, file=sys.stderr)
            continue
        items = []
        m = re.search(r'data-client-items="([^"]*)"', s)
        if m:
            items = [(x.get('title', ''), x.get('page_url', '')) for x in json.loads(html.unescape(m.group(1)))]
        for u, t in re.findall(r'<a href="(/(?:album|track)/[^"]+)">.*?<p class="title">\s*([^<]*)', s, re.S):
            items.append((html.unescape(t).strip(), u))
        for title, url in items:
            if not url:
                continue
            name = title.split(' - ', 1)[-1]
            for k in {norm(title), norm(name)}:
                idx.setdefault(k, base + url if url.startswith('/') else url)
    return sites


def buy_link(title, artist, sites, links):
    """Hypnoise Bandcamp, then Maharetta Bandcamp, then a manual link, then other Bandcamps, then Beatport."""
    k = norm(title)
    for i, idx in enumerate(sites):
        if i == 2 and links.get(k):
            return links[k]
        if k in idx:
            return idx[k]
    return links.get(k) or 'https://www.beatport.com/search?q=' + urllib.request.quote(f'{artist} {title}')


def pretty(t):
    t = re.sub(r'\s*\((?:RS|Rs)\)', '', t)
    t = re.sub(r'\b(?:Rmx|RMX|Remix)\b', 'remix', t)
    return re.sub(r'^Fckn\b', 'FCKN', t)


def credit(names):
    names = list(dict.fromkeys(names))
    return names[0] if len(names) == 1 else ', '.join(names[:-1]) + ' & ' + names[-1]


def short_label(l):
    return re.sub(r'\s+(Records|Recordings|Music)$', '', (l or '').strip()) or ''


def releases(old):
    links = json.load(open(LINKS)) if os.path.exists(LINKS) else {}
    data = getjson(f'https://api.deezer.com/artist/{DEEZER_ARTIST}/albums?limit=300')['data']
    data = [a for a in data if a.get('record_type') != 'compile']
    data.sort(key=lambda a: a['release_date'], reverse=True)
    bc = None
    known = {r['id']: r for r in old}
    out = []
    for a in data:
        if len(out) >= LATEST:
            break
        rid = str(a['id'])
        if rid in known:
            r = dict(known[rid])
        else:
            d = getjson(f'https://api.deezer.com/album/{rid}')
            if d.get('artist', {}).get('name', '').lower() in ('various artists', 'various'):
                continue
            mains = [c['name'] for c in d.get('contributors', []) if c.get('role') == 'Main'] or [d['artist']['name']]
            r = {'id': rid, 'title': pretty(a['title']), 'by': credit(mains), 'label': short_label(d.get('label')),
                 'date': a['release_date'], 'type': a['record_type'], 'artist': mains[0], 'raw': a['title']}
        if bc is None:
            bc = bandcamp_index()
        r['link'] = buy_link(r.get('raw', a['title']), r.get('artist', 'Hypnoise'), bc, links)
        r['raw'], r['artist'] = a['title'], r.get('artist', 'Hypnoise')
        cover = os.path.join(COVERS, rid + '.jpg')
        if not save_image(a['cover_big'], cover):
            continue
        r['cover'] = f'img/cov/auto/{rid}.jpg'
        out.append(r)
    keep = {r['id'] + '.jpg' for r in out}
    for f in os.listdir(COVERS):
        if f.endswith('.jpg') and f not in keep:
            os.remove(os.path.join(COVERS, f))
    return out


def videos():
    ns = {'a': 'http://www.w3.org/2005/Atom', 'yt': 'http://www.youtube.com/xml/schemas/2015'}
    root = ET.fromstring(get(f'https://www.youtube.com/feeds/videos.xml?channel_id={YT_CHANNEL}'))
    out = []
    for e in root.findall('a:entry', ns)[:VIDEOS]:
        vid = e.find('yt:videoId', ns).text
        if not save_image(f'https://i.ytimg.com/vi/{vid}/hqdefault.jpg', os.path.join(THUMBS, f'yt-{vid}.jpg')):
            continue
        out.append({'id': vid, 'title': e.find('a:title', ns).text, 'date': e.find('a:published', ns).text[:10]})
    return out


def main():
    os.makedirs(COVERS, exist_ok=True)
    old = json.load(open(FEED)) if os.path.exists(FEED) else {}
    feed = dict(old)
    try:
        feed['releases'] = releases(old.get('releases', []))
    except Exception as e:
        print('releases failed, keeping the old ones:', e, file=sys.stderr)
    try:
        feed['videos'] = videos()
    except Exception as e:
        print('videos failed, keeping the old ones:', e, file=sys.stderr)
    if feed == old:
        print('no changes')
        return
    feed['updated'] = datetime.now(timezone.utc).strftime('%Y-%m-%d')
    with open(FEED, 'w', encoding='utf-8') as f:
        json.dump(feed, f, ensure_ascii=False, indent=1)
    print('feed updated:', len(feed.get('releases', [])), 'releases,', len(feed.get('videos', [])), 'videos')


if __name__ == '__main__':
    main()
