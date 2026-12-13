/* Community Driven Technology: End of Year Gathering 2026
   - fills in any artwork missing from the HTML (logos, network), and copies the
     full colour poster's text into the ink friendly and black and white posters
   - scales the artwork to fit small screens
   - adds Save PNG / Copy PNG / Save PDF / Print under each image
   - adds Copy buttons to the event copy boxes
   Self-contained: logos are inlined, export libraries load from a CDN. */
(function () {
  'use strict';

  const LOGOS = null;

  const LIBS = {
    htmlToImage: 'https://cdn.jsdelivr.net/npm/html-to-image@1.11.13/dist/html-to-image.js',
    jspdf: 'https://cdn.jsdelivr.net/npm/jspdf@4.2.1/dist/jspdf.umd.min.js',
  };
  const FONTS = 'https://fonts.googleapis.com/css2?family=Bebas+Neue&family=Bricolage+Grotesque:opsz,wght@12..96,800&family=Space+Mono:wght@400;700&family=IBM+Plex+Sans:ital,wght@0,300;0,400;0,600;1,400&display=swap';
  const FILE_PREFIX = 'community-tech-eoy-2026-';
  const PRERENDER = /[?&]prerender\b/.test(location.search);

  const $$ = (sel, root) => Array.from((root || document).querySelectorAll(sel));
  const theme = card => card.classList.contains('bw') ? 'bw' : card.classList.contains('ink') ? 'ink' : 'dark';

  /* ════════ artwork ════════ */

  // A4 landscape sheets: copy the poster in twice at A5 (artwork only, no export buttons)
  $$('.half[data-copy-of]').forEach(half => {
    const src = document.querySelector(`.card[data-name="${half.dataset.copyOf}"]`);
    if (!src || half.firstElementChild) return;
    const copy = src.cloneNode(true);
    ['id', 'data-name', 'data-scale', 'data-pdf', 'data-clone-of'].forEach(a => copy.removeAttribute(a));
    half.appendChild(copy);
  });

  // poster variants always take the main poster's text, so only that one needs editing
  $$('[data-clone-of]').forEach(card => {
    const src = document.getElementById(card.dataset.cloneOf);
    const from = src && src.querySelector('.content');
    const to = card.querySelector('.content');
    if (from && to) to.innerHTML = from.innerHTML;
  });

  // fit: if a card's text runs into the logo strip, shrink the title, then the tagline,
  // then the date (never below the given fraction) until it clears
  const fitText = () => $$('.card .content').forEach(c => {
    const over = () => c.scrollHeight > c.clientHeight + 1;
    [['.title', .7], ['.tag', .8], ['.when', .8]].forEach(([sel, min]) => {
      const el = c.querySelector(sel);
      if (!el || !over()) return;
      const base = parseFloat(getComputedStyle(el).fontSize);
      for (let f = base - 1; over() && f >= base * min; f--) el.style.setProperty('font-size', f + 'px', 'important');
    });
    if (over()) console.warn('text does not fit:', c.closest('.card').dataset.name);
  });
  (document.fonts ? document.fonts.ready : Promise.resolve()).then(fitText);

  $$('.card .logos').forEach(row => {
    if (!LOGOS || row.querySelector('img')) return; // the Mautic script has no logos: they're baked into the HTML
    const lv = theme(row.closest('.card')) === 'dark' ? LOGOS.lvLight : LOGOS.lvDark;
    row.innerHTML =
      `<div class="cell"><img class="lv" src="${lv}" alt="Linux Victoria"></div>` +
      `<div class="cell"><div class="mbt"><span class="a">Merri-</span><span class="b">bek</span><span class="c">Tech</span></div></div>` +
      `<div class="cell"><span class="by">facilitated by</span><img class="ew" src="${LOGOS.ew}" alt="Electron Workshop"></div>`;
  });

  // mesh network: community nodes linked to their nearest neighbours
  const MESH = {
    dark: { line: 'rgba(137,194,229,.16)', cols: ['#89c2e5', '#fc931d', '#c9a6e0', '#c63c1a', '#ffffff'], dot: .55, halo: .08 },
    ink:  { line: 'rgba(25,53,73,.10)',    cols: ['#89c2e5', '#fc931d', '#c9a6e0', '#e0532e', '#89c2e5'], dot: .6, halo: .1 },
    bw:   { line: 'rgba(0,0,0,.12)',       cols: ['#999', '#bbb', '#777', '#aaa', '#ccc'], dot: .7, halo: 0 },
  };
  $$('.card .mesh').forEach(svg => {
    if (svg.childElementCount) return;
    const st = MESH[theme(svg.closest('.card'))];
    const [, , W, H] = svg.getAttribute('viewBox').split(' ').map(Number);
    let seed = (+svg.dataset.seed || 1) * 9973 + 1;
    const r = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
    const pts = [], n = Math.round(W * H / 26000);
    for (let tries = 0; pts.length < n && tries < 5000; tries++) {
      const p = { x: Math.round(r() * W), y: Math.round(r() * H) };
      if (pts.every(q => Math.hypot(p.x - q.x, p.y - q.y) > Math.min(W, H) / 7.5)) pts.push(p);
    }
    let out = '';
    pts.forEach((p, i) => {
      pts.map((q, j) => ({ j, d: Math.hypot(p.x - q.x, p.y - q.y) }))
        .filter(o => o.j > i).sort((a, b) => a.d - b.d).slice(0, 2)
        .forEach(o => { const q = pts[o.j];
          out += `<line x1="${p.x}" y1="${p.y}" x2="${q.x}" y2="${q.y}" stroke="${st.line}" stroke-width="1.5"></line>`; });
    });
    pts.forEach((p, i) => {
      const c = st.cols[i % st.cols.length], s = (3 + r() * 5).toFixed(1);
      if (st.halo) out += `<circle cx="${p.x}" cy="${p.y}" r="${(s * 2.6).toFixed(1)}" fill="${c}" opacity="${st.halo}"></circle>`;
      out += `<circle cx="${p.x}" cy="${p.y}" r="${s}" fill="${c}" opacity="${st.dot}"></circle>`;
    });
    svg.innerHTML = out;
  });

  if (PRERENDER) return; // build step: artwork only

  /* ════════ UI styles (kept here so the page builder can't touch them) ════════ */
  const css = document.createElement('style');
  css.textContent = `
    /* keep the page at screen width even if the builder kept old body styles */
    html, body { display: block !important; padding: 0 !important; margin: 0 !important; gap: 0 !important; }
    .page { width: 100%; max-width: 100%; min-width: 0; }
    .asset, .frame { min-width: 0; }
    .eoy-actions { display: flex; flex-wrap: wrap; justify-content: center; gap: 10px; margin-top: 6px; }
    .eoy-actions button, .eoy-copy {
      font-family: 'Space Mono', monospace; font-size: 13px; font-weight: 700; line-height: 1;
      cursor: pointer; border: 0; border-radius: 6px; padding: 10px 16px; margin: 0;
      background: #193549; color: #fff; transition: background .15s;
    }
    .eoy-actions button:hover, .eoy-copy:hover { background: #803d99; }
    .eoy-actions button.busy { opacity: .6; cursor: progress; }
    .eoy-actions button.done, .eoy-copy.done { background: #2f8f5b; }
    .eoy-actions button.fail { background: #c63c1a; }
    .eoy-copy { position: absolute; top: 9px; right: 10px; padding: 8px 14px; }
    @media (max-width: 700px) { .eoy-actions button { flex: 1 1 calc(33% - 10px); padding: 11px 8px; font-size: 12px; } }
  `;
  document.head.appendChild(css);

  /* ════════ fit artwork to screen ════════ */
  function fit() {
    $$('.frame').forEach(frame => {
      const card = frame.querySelector('.card');
      if (!card) return;
      const s = Math.min(1, frame.clientWidth / card.offsetWidth);
      card.style.transform = s < 1 ? `scale(${s})` : '';
      frame.style.height = s < 1 ? card.offsetHeight * s + 'px' : '';
    });
  }
  fit();
  window.addEventListener('resize', fit);
  if (window.ResizeObserver) new ResizeObserver(fit).observe(document.body);

  /* ════════ export ════════ */
  const loaded = {};
  function loadScript(src) {
    return loaded[src] || (loaded[src] = new Promise((res, rej) => {
      const s = document.createElement('script');
      s.src = src; s.onload = res; s.onerror = () => rej(new Error('Could not load ' + src));
      document.head.appendChild(s);
    }));
  }

  // only the latin font files, fetched once, as data URLs
  let fontCSS;
  function getFontCSS() {
    return fontCSS || (fontCSS = (async () => {
      const text = await (await fetch(FONTS)).text();
      const blocks = text.split('/* ').filter(b => b.startsWith('latin */'));
      const parts = await Promise.all(blocks.map(async b => {
        const url = (b.match(/url\(([^)]+)\)/) || [])[1];
        if (!url) return '';
        const blob = await (await fetch(url)).blob();
        const data = await new Promise(res => { const fr = new FileReader(); fr.onload = () => res(fr.result); fr.readAsDataURL(blob); });
        return b.slice('latin */'.length).replace(url, data);
      }));
      return parts.join('\n');
    })().catch(e => { fontCSS = null; throw e; }));
  }

  async function render(card, type) {
    const [fontEmbedCSS] = await Promise.all([getFontCSS(), loadScript(LIBS.htmlToImage), document.fonts.ready]);
    const opts = {
      pixelRatio: +card.dataset.scale || 1,
      fontEmbedCSS,
      width: card.offsetWidth,
      height: card.offsetHeight,
      style: { transform: 'none', boxShadow: 'none' },
    };
    // a tiny first pass warms up image decoding (Safari), the second is the real one
    await window.htmlToImage.toBlob(card, { ...opts, pixelRatio: .2 }).catch(() => {});
    if (type === 'jpeg') return window.htmlToImage.toJpeg(card, { ...opts, quality: .95, backgroundColor: '#ffffff' });
    return window.htmlToImage.toBlob(card, opts);
  }

  const fileName = (card, ext) => FILE_PREFIX + card.dataset.name + '.' + ext;

  function download(href, name) {
    const a = document.createElement('a');
    a.href = href; a.download = name;
    document.body.appendChild(a); a.click(); a.remove();
  }

  // page size for print and PDF: A4 for posters, the image's own size otherwise
  function pageSize(card) {
    if (card.dataset.pdf === 'a4l') return { css: '297mm 210mm', w: '297mm', h: '210mm' };
    return card.dataset.pdf === 'a4'
      ? { css: '210mm 297mm', w: '210mm', h: '297mm' }
      : { css: `${card.offsetWidth}px ${card.offsetHeight}px`, w: card.offsetWidth + 'px', h: card.offsetHeight + 'px' };
  }

  const ACTIONS = {
    png: {
      label: 'Save PNG',
      done: 'Saved',
      async run(card) {
        const url = URL.createObjectURL(await render(card, 'png'));
        download(url, fileName(card, 'png'));
        setTimeout(() => URL.revokeObjectURL(url), 10000);
      },
    },
    copy: {
      label: 'Copy PNG',
      done: 'Copied',
      async run(card) {
        if (!window.ClipboardItem || !navigator.clipboard || !navigator.clipboard.write) throw new Error('Image copy not supported');
        // pass the promise straight in so Safari keeps the click
        await navigator.clipboard.write([new ClipboardItem({ 'image/png': render(card, 'png') })]);
      },
    },
    pdf: {
      label: 'Save PDF',
      done: 'Saved',
      async run(card) {
        const [dataUrl] = await Promise.all([render(card, 'jpeg'), loadScript(LIBS.jspdf)]);
        const { jsPDF } = window.jspdf;
        const w = card.offsetWidth, h = card.offsetHeight;
        const doc = card.dataset.pdf === 'a4l'
          ? new jsPDF({ orientation: 'landscape', unit: 'mm', format: 'a4' })
          : card.dataset.pdf === 'a4'
          ? new jsPDF({ orientation: 'portrait', unit: 'mm', format: 'a4' })
          : new jsPDF({ orientation: w > h ? 'landscape' : 'portrait', unit: 'px', format: [w, h], hotfixes: ['px_scaling'] });
        doc.addImage(dataUrl, 'JPEG', 0, 0, doc.internal.pageSize.getWidth(), doc.internal.pageSize.getHeight());
        doc.save(fileName(card, 'pdf'));
      },
    },
    print: {
      label: 'Print',
      done: 'Printing',
      async run(card) {
        const url = URL.createObjectURL(await render(card, 'png'));
        const size = pageSize(card);
        const frame = document.createElement('iframe');
        frame.style.cssText = 'position:fixed;right:0;bottom:0;width:0;height:0;border:0;visibility:hidden';
        document.body.appendChild(frame);
        const d = frame.contentDocument;
        d.open();
        d.write(`<!DOCTYPE html>\x3Chtml>\x3Chead><title>${fileName(card, 'png')}</title><style>
          @page { size: ${size.css}; margin: 0; }
          html, body { margin: 0; padding: 0; }
          img { display: block; width: ${size.w}; height: ${size.h}; }
        </style>\x3C/head>\x3Cbody><img src="${url}">\x3C/body>\x3C/html>`);
        d.close();
        const img = d.querySelector('img');
        await (img.complete ? Promise.resolve() : new Promise(res => { img.onload = res; img.onerror = res; }));
        frame.contentWindow.focus();
        frame.contentWindow.print();
        setTimeout(() => { frame.remove(); URL.revokeObjectURL(url); }, 60000);
      },
    },
  };

  function flash(btn, cls, text, label) {
    btn.textContent = text; btn.classList.add(cls);
    setTimeout(() => { btn.textContent = label; btn.classList.remove(cls); }, 1600);
  }

  $$('.card[data-name]').forEach(card => {
    const anchor = card.closest('.frame') || card;
    if (anchor.nextElementSibling && anchor.nextElementSibling.classList.contains('eoy-actions')) return;
    const bar = document.createElement('div');
    bar.className = 'eoy-actions';
    Object.values(ACTIONS).forEach(action => {
      const b = document.createElement('button');
      b.type = 'button'; b.textContent = action.label;
      b.addEventListener('click', async () => {
        if (b.classList.contains('busy')) return;
        b.classList.add('busy'); b.textContent = 'Working…';
        try { await action.run(card); b.classList.remove('busy'); flash(b, 'done', action.done, action.label); }
        catch (e) { console.error(e); b.classList.remove('busy'); flash(b, 'fail', 'Failed', action.label); }
      });
      bar.appendChild(b);
    });
    anchor.insertAdjacentElement('afterend', bar);
  });

  /* ════════ event copy boxes ════════ */
  $$('.cbox').forEach(box => {
    if (box.querySelector('.eoy-copy')) return;
    const btn = document.createElement('button');
    btn.type = 'button'; btn.className = 'eoy-copy'; btn.textContent = 'Copy';
    btn.addEventListener('click', async () => {
      const text = box.querySelector('.copy-text').innerText.trim();
      try { await navigator.clipboard.writeText(text); }
      catch { const t = document.createElement('textarea'); t.value = text; document.body.appendChild(t); t.select(); document.execCommand('copy'); t.remove(); }
      flash(btn, 'done', 'Copied', 'Copy');
    });
    box.appendChild(btn);
  });
})();
