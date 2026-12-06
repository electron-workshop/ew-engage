#!/usr/bin/env python3
"""Build _build/{index.html,index.css,preview.html} from page.yaml + src/template.html + src/index.css."""
import html
import re
import shutil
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
        sys.exit(f'page.yaml: missing {", ".join(missing)}')


def tags(d, only_highlight=False):
    out = []
    for t in d['tags']:
        t = t if isinstance(t, dict) else {'text': t}
        if only_highlight and not t.get('highlight'):
            continue
        cls = 'chip hw' if t.get('highlight') else 'chip'
        out.append(f'<span class="{cls}">{esc(t["text"])}</span>')
    return ''.join(out)


def times(d, key):
    return ''.join(f'<div class="t">{esc(s[key])}</div>' for s in d['sessions'])


def content(d, kind):
    t1, t2, t3 = (esc(x) for x in d['title'])
    sub = f'<div class="sub">{esc(d["subtitle"])}</div>'
    if kind == 'poster':
        return (
            f'<div class="content"><div class="title">{t1}<br><span class="o">{t2}</span><br>{t3}</div>{sub}'
            f'<div class="tag">{esc(d["tagline_long"])}</div>'
            f'<div class="who"><div class="who-label">{esc(d["audience_label"])}</div>'
            f'<div class="chips">{tags(d)}</div></div>'
            f'<div class="when">{esc(d["date_long"])}{times(d, "time")}</div></div>'
        )
    gap = '<br>' if kind == 'square' else ' '
    hl = tags(d, only_highlight=True)
    hl = f'<div class="chips hw-row">{hl}</div>' if hl else ''
    return (
        f'<div class="content"><div class="title">{t1}{gap}<span class="o">{t2}</span><br>{t3}</div>{sub}'
        f'<div class="tag">{esc(d["tagline_short"])}</div>{hl}'
        f'<div class="when">{esc(d["date_short"])}{times(d, "time_short")}</div></div>'
    )


def date_time(d):
    parts = [f'{s["label"]} session {s["time"]}' for s in d['sessions']]
    return f'{d["date_copy"]}: {", ".join(parts)}. {d["sessions_note"]}'.strip()


def copy(d):
    boxes = []
    for b in d['copy']:
        if b.get('auto') == 'date_time':
            text = date_time(d)
        elif 'text' in b:
            text = b['text']
        else:
            sys.exit(f'page.yaml: copy box "{b.get("label")}" needs text or auto')
        boxes.append(f'<div class="cbox"><div class="cbox-label">{esc(b["label"])}</div>'
                     f'<div class="copy-text">{lines(text)}</div></div>')
    return f'<div class="copy-wrap"><div class="section-title">{esc(d["copy_title"])}</div>{"".join(boxes)}</div>'


def main():
    d = yaml.safe_load((ROOT / 'page.yaml').read_text())
    need(d, 'page_title', 'title', 'subtitle', 'tagline_short', 'tagline_long', 'date_short',
         'date_long', 'date_copy', 'sessions', 'sessions_note', 'audience_label', 'tags',
         'copy_title', 'copy')
    if len(d['title']) != 3:
        sys.exit('page.yaml: title needs exactly three words/lines')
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
    out_dir = ROOT / '_build'
    out_dir.mkdir(exist_ok=True)
    (out_dir / 'index.html').write_text(out)
    shutil.copyfile(ROOT / 'src' / 'index.css', out_dir / 'index.css')
    (out_dir / 'preview.html').write_text(
        '<!doctype html>\n<html lang="en"><head><meta charset="UTF-8">\n'
        '<link rel="stylesheet" href="index.css">\n</head>\n' + out + '\n</html>\n')
    print('built _build/index.html, _build/index.css, _build/preview.html')


if __name__ == '__main__':
    main()
