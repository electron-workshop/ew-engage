# eoy-gg — End of Year Gathering assets

Promo assets for *Community Driven Technology: End of Year Gathering*, exported from the
page on Muatic (Electron Workshop). Five artboards: square 1080², Meetup 1200×675, and
three A4 posters (full colour, ink friendly, black and white).

## Executive summary

As at 2026-12-06:

1. **What:** local working copy of the Muatic page, so it can be edited here and pasted back.
2. **Where it stands:** Version 1 imported as exported; local preview set up; no edits yet.
3. **Next action:** decide what to change (human), then edit `index.html` / `index.css`.
4. **Risk:** Muatic may rewrite markup on re-import; check the page there after pasting back.

## Workflow

1. `./run.sh preview` — wraps the export in a `<head>` that links `index.css`, writes
   `preview.html` (gitignored) and opens it in the browser.
2. Edit `index.html` and `index.css` only. Keep them in Muatic's export shape: `index.html`
   starts at `<body>` and has no `<head>`; `{pagetitle}` / `{pagemetadescription}` are
   Muatic placeholders — leave them.
3. When good enough, paste `index.html` and `index.css` back into Muatic's editor.
