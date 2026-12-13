#!/usr/bin/env python3
"""Build _build/index.html from src/page.yaml + src/template.html + src/index.css."""
import base64
import html
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent


def esc(s):
    # non-ASCII as numeric entities, so a paste into Mautic can't mangle it
    return html.escape(str(s), quote=False).encode('ascii', 'xmlcharrefreplace').decode()


def lines(s):
    return esc(s).replace('\n', '<br>')


def need(d, *keys):
    missing = [k for k in keys if k not in d]
    if missing:
        sys.exit(f'src/page.yaml: missing {", ".join(missing)}')


def tags(d):
    return ''.join(f'<span class="chip">{esc(t)}</span>' for t in d['tags'])


def highlights(d):
    hl = ''.join(f'<span class="chip hw">{esc(t)}</span>' for t in d.get('highlights') or [])
    return f'<div class="hl"><div class="chips hw-row">{hl}</div></div>' if hl else ''


def times(d, key):
    return '<div class="t">' + ' / '.join(esc(s[key]) for s in d['sessions']) + '</div>'


def content(d, kind):
    t1, t2, t3 = (esc(x) for x in d['title'])
    sub = f'<div class="sub">{esc(d["subtitle"])}</div>'
    if kind == 'poster':
        return (
            f'<div class="content"><div class="title">{t1}<br><span class="o">{t2}</span><br>{t3}</div>{sub}'
            f'<div class="tag">{esc(d["tagline_long"])}</div>{highlights(d)}'
            f'<div class="who"><div class="who-label">{esc(d["audience_label"])}</div>'
            f'<div class="chips">{tags(d)}</div></div>'
            f'<div class="foot"><div class="when">{esc(d["date_long"])}{times(d, "time")}{where(d)}</div>'
            f'<div class="qr-box"><div class="qr"><img src="{qr_src()}" alt="QR code: {esc(d["rsvp_url"])}"></div>'
            f'<div class="qr-label">{esc(d["qr_label"])}</div></div></div></div>'
        )
    gap = '<br>' if kind == 'square' else ' '
    return (
        f'<div class="content"><div class="title">{t1}{gap}<span class="o">{t2}</span><br>{t3}</div>{sub}'
        f'<div class="tag">{esc(d["tagline_short"])}</div>{highlights(d)}'
        f'<div class="when">{esc(d["date_short"])}{times(d, "time_short")}{where(d)}</div></div>'
    )


def where(d):
    return (f'<div class="where"><div class="venue">{esc(d["venue"])}</div>'
            f'<div class="addr">{esc(d["address"])}</div></div>')


XFUNCTION = 'src/logos/xfunction.png'


def data_uri(path, mime):
    return f'data:{mime};base64,' + base64.b64encode((ROOT / path).read_bytes()).decode()


# Computerbank Victoria: three dots and the wordmark, as on computerbank.org.au
COMPUTERBANK = (
    '<div class="cell"><div class="cbv">'
    '<svg class="cbv-dots" viewBox="0 0 170 60" aria-hidden="true">'
    '<circle cx="27" cy="30" r="26" fill="#2B3990"></circle>'
    '<circle cx="85" cy="30" r="26" fill="#D1541A"></circle>'
    '<circle cx="143" cy="30" r="26" fill="#2B3990"></circle></svg>'
    '<span class="cbv-t">Computerbank</span></div></div>'
)

# LUV (Linux Users of Victoria), redrawn from their 198x64 logo so it stays sharp in print
LUV = (ROOT / 'src' / 'logos' / 'luv.svg.html').read_text().strip()

LV = r'<div class="cell"><img [^>]*class="lv"></div>'
MBT = r'<div class="cell"><div class="mbt">.*?</div></div>'
EW = r'<div class="cell"><span class="by">facilitated by</span><img [^>]*class="ew"></div>'
ROW = re.compile(f'<div class="logos">({LV})({MBT})({EW})</div>', re.S)


def logo_strips(out, d):
    """Partner logos in a two-row grid on the left, Electron Workshop alone on the right."""
    xf = (f'<div class="cell"><div class="xfn"><img class="xf" src="{data_uri(XFUNCTION, "image/png")}" '
          'alt="Cross Functional Product Builders"><span class="xfn-t">Cross Functional<br>'
          'Product Builders</span></div></div>')
    order = d.get('partners') or []

    def grid(m):
        lv = m.group(1)[:-len('</div>')] + LUV + '</div>'
        cells = {'linuxvictoria': lv, 'merribektech': m.group(2),
                 'xfunction': xf, 'computerbank': COMPUTERBANK,
                 # src is filled in per card by colour_logos (light text on dark cards)
                 'mtg': '<div class="cell"><img class="mtg" src="{MTG}" alt="Melbourne Tech Guilds"></div>'}
        unknown = [p for p in order if p not in cells]
        if unknown:
            sys.exit(f'src/page.yaml: unknown partners {", ".join(unknown)}')
        ew = m.group(3).replace('class="cell"', 'class="cell ew-cell"', 1)
        left = ''.join(cells[p] for p in order)
        rows = ' one-row' if len(order) <= 2 else ' five' if len(order) == 5 else ''
        return f'<div class="logos grid"><div class="partners{rows}">{left}</div>{ew}</div>'

    out, n = ROW.subn(grid, out)
    if n != 5:
        sys.exit(f'template: expected 5 logo strips, found {n}')
    return out


# LUV colours per card, written into the SVG itself: Print / Save PNG copy the page through
# html-to-image, which drops stylesheet fills inside inline SVGs (LUV came out black)
LUV_COLOURS = {
    'dark': {'F': '#000080', 'S': '#fff', 'W': '3', 'STAR': '#fff'},
    'ink': {'F': '#000080', 'S': 'none', 'W': '0', 'STAR': '#fff'},
    'bw': {'F': '#000', 'S': 'none', 'W': '0', 'STAR': '#fff'},
}


# Melbourne Tech Guilds: the dark-card version has its grey tagline and web address lightened
MTG = {'dark': 'src/logos/mtg-dark.png', 'ink': 'src/logos/mtg-light.png', 'bw': 'src/logos/mtg-light.png'}


def colour_logos(out):
    """Per-card logo colours: LUV fills, and which Melbourne Tech Guilds image."""
    mtg = {t: data_uri(p, 'image/png') for t, p in MTG.items()}
    parts, pos = [], 0
    for m in re.finditer(r'<svg class="luv".*?</svg>|<img class="mtg" src="\{MTG\}"', out, re.S):
        card = out.rfind('class="card ', 0, m.start())
        cls = out[card:out.find('"', card + 7)]
        theme = 'bw' if ' bw' in cls else 'ink' if ' ink' in cls else 'dark'
        piece = m.group()
        if piece.startswith('<img'):
            piece = piece.replace('{MTG}', mtg[theme])
        else:
            for k, v in LUV_COLOURS[theme].items():
                piece = piece.replace('{' + k + '}', v)
        parts += [out[pos:m.start()], piece]
        pos = m.end()
    return ''.join(parts) + out[pos:]


SHEETS = [('poster-a4', 'full colour'), ('poster-a4-ink-friendly', 'ink friendly (white paper)'),
          ('poster-a4-black-white', 'black and white')]


def a5_sheets(out, first_number):
    """A4 landscape sheets with the poster twice at A5, one per poster version."""
    assets = []
    for n, (name, label) in enumerate(SHEETS, first_number):
        if f'data-name="{name}"' not in out:
            sys.exit(f'template: no poster named {name}')
        # empty: the page script copies the poster in when the page loads (keeps the HTML small)
        half = f'<div class="half" data-copy-of="{name}"></div>'
        assets.append(
            f'<!-- A4 LANDSCAPE, 2 x A5 {label.upper()} --><div class="asset"><div class="meta">#{n} &middot; '
            f'Poster &middot; A4 landscape, 2 &times; A5, {label}</div><div class="frame">'
            f'<div data-name="{name}-2up-a5" data-scale="3.125" data-pdf="a4l" class="card a4x2">'
            f'{half}<div class="cut"></div>{half}</div></div></div>')
    return out.replace('<!-- EVENT COPY -->', ''.join(assets) + '<!-- EVENT COPY -->', 1)


def qr_src():
    svg = (ROOT / 'src' / 'qr-eoy-gtg-26.svg').read_bytes()
    return 'data:image/svg+xml;base64,' + base64.b64encode(svg).decode()


def date_time(d):
    parts = [f'{s["label"]} session {s["time"]}' for s in d['sessions']]
    return f'{d["date_copy"]}: {", ".join(parts)}. {d["sessions_note"]}'.strip()


def copy(d):
    boxes = []
    for b in d['copy']:
        if b.get('auto') == 'date_time':
            text = date_time(d)
        elif 'text' in b:
            text = b['text'].replace('{when}', d['when_emoji'])
        else:
            sys.exit(f'src/page.yaml: copy box "{b.get("label")}" needs text or auto')
        boxes.append(f'<div class="cbox"><div class="cbox-label">{esc(b["label"])}</div>'
                     f'<div class="copy-text">{lines(text)}</div></div>')
    return f'<div class="copy-wrap"><div class="section-title">{esc(d["copy_title"])}</div>{"".join(boxes)}</div>'


def build(d, partners_key, out_dir):
    values = {
        'page_title': esc(d['page_title']),
        'content_square': content(d, 'square'),
        'content_meetup': content(d, 'meetup'),
        'content_poster': content(d, 'poster'),
        'copy': copy(d),
    }
    tpl = (ROOT / 'src' / 'template.html').read_text()
    unknown = set(re.findall(r'{{(\w+)}}', tpl)) - values.keys()
    if unknown:
        sys.exit(f'template: no value for {", ".join(sorted(unknown))}')
    out = re.sub(r'{{(\w+)}}', lambda m: values[m.group(1)], tpl)
    if d.get(partners_key):
        out = logo_strips(out, {**d, 'partners': d[partners_key]})
    out = colour_logos(a5_sheets(out, 6))
    css = (ROOT / 'src' / 'index.css').read_text()
    js = (ROOT / 'src' / 'footer.js').read_text()
    out_dir.mkdir(parents=True, exist_ok=True)
    page = ('<!doctype html>\n<html lang="en"><head><meta charset="UTF-8">\n'
            f'<style>\n{css}</style>\n</head>\n{out}\n</html>\n')
    # Mautic keeps the script apart: index.html goes in the builder's code editor,
    # footer.html in the page's "Script inside Footer" box. preview.html is both, for looking at here.
    (out_dir / 'index.html').write_text(page)
    (out_dir / 'footer.html').write_text(f'<script>\n{js}</script>\n')
    (out_dir / 'preview.html').write_text(page.replace('</body>', f'<script>\n{js}</script>\n</body>'))
    print(f'built {out_dir.relative_to(ROOT)}/: index.html, footer.html, preview.html')


def main():
    d = yaml.safe_load((ROOT / 'src' / 'page.yaml').read_text())
    need(d, 'page_title', 'title', 'subtitle', 'tagline_short', 'tagline_long', 'date_short',
         'date_long', 'date_copy', 'sessions', 'sessions_note', 'audience_label', 'tags',
         'venue', 'address', 'rsvp_url', 'qr_label', 'when_emoji', 'copy_title', 'copy')
    if len(d['title']) != 3:
        sys.exit('src/page.yaml: title needs exactly three words/lines')
    build(d, 'partners', ROOT / '_build')
    if 'partners_mautic' in d:
        build(d, 'partners_mautic', ROOT / '_build' / 'mautic')


if __name__ == '__main__':
    main()
