# eoy-gg — End of Year Gathering assets

Promo assets for *Community Driven Technology: End of Year Gathering*, exported from the
page on Mautic (Electron Workshop): landing page 22, preview at
https://engage.electronworkshop.com.au/page/preview/22 (needs a Mautic login).
Five artboards: square 1080², Meetup 1200×675, and
three A4 posters (full colour, ink friendly, black and white).

## Executive summary

As at 2026-12-06:

1. **What:** local working copy of the Mautic page, so it can be edited here and pasted back.
2. **Where it stands:** Version 1 imported; local preview does NOT match the hosted page yet (cause open).
3. **Next action:** decide what to change (human), then edit `index.html` / `index.css`.
4. **Risk:** Mautic may rewrite markup on re-import; check the page there after pasting back.

## Workflow

1. `./run.sh preview` — wraps the export in a `<head>` that links `index.css`, writes
   `preview.html` (gitignored) and opens it in the browser.
2. Edit `index.html` and `index.css` only. Keep them in Mautic's export shape: `index.html`
   starts at `<body>` and has no `<head>`; `{pagetitle}` / `{pagemetadescription}` are
   Mautic placeholders — leave them.
3. When good enough, paste them back into the page 22 builder in Mautic (GrapesJS: the code
   editor / import takes HTML and CSS separately).
