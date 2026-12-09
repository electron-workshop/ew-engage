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


def main():
    d = yaml.safe_load((ROOT / 'src' / 'page.yaml').read_text())
    need(d, 'page_title', 'title', 'subtitle', 'tagline_short', 'tagline_long', 'date_short',
         'date_long', 'date_copy', 'sessions', 'sessions_note', 'audience_label', 'tags',
         'venue', 'address', 'rsvp_url', 'qr_label', 'when_emoji', 'copy_title', 'copy')
    if len(d['title']) != 3:
        sys.exit('src/page.yaml: title needs exactly three words/lines')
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
    css = (ROOT / 'src' / 'index.css').read_text()
    js = (ROOT / 'src' / 'footer.js').read_text()
    out_dir = ROOT / '_build'
    out_dir.mkdir(exist_ok=True)
    page = ('<!doctype html>\n<html lang="en"><head><meta charset="UTF-8">\n'
            f'<style>\n{css}</style>\n</head>\n{out}\n</html>\n')
    # Mautic keeps the script apart: index.html goes in the builder's code editor,
    # footer.html in the page's "Script inside Footer" box. preview.html is both, for looking at here.
    (out_dir / 'index.html').write_text(page)
    (out_dir / 'footer.html').write_text(f'<script>\n{js}</script>\n')
    (out_dir / 'preview.html').write_text(page.replace('</body>', f'<script>\n{js}</script>\n</body>'))
    print('built _build/index.html, _build/footer.html, _build/preview.html')


if __name__ == '__main__':
    main()
