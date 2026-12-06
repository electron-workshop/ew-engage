# eoy-gg — End of Year Gathering assets

Promo assets for *Community Driven Technology: End of Year Gathering*, exported from the
page on Mautic (Electron Workshop): landing page 22, preview at
public at https://engage.electronworkshop.com.au/2612-community-tech-eoy (preview/22 needs a login).
Five artboards: square 1080², Meetup 1200×675, and
three A4 posters (full colour, ink friendly, black and white).

## Executive summary

As at 2026-12-06:

1. **What:** local working copy of the Mautic page, so it can be edited here and pasted back.
2. **Where it stands:** text comes from `src/page.yaml`, built into `_build/index.html`; two free sessions and a hardware exchange tag added, not yet pasted back into Mautic.
3. **Next action:** human pastes `_build/index.html` into Mautic page 22 and checks the public URL.
4. **Risk:** Mautic may rewrite markup on re-import; check the page there after pasting back.

## Workflow

This repo is local, for us. Everything we edit is in `src/`; the one output is
`_build/index.html` (gitignored), a complete page with the CSS inlined.

1. Edit **`src/page.yaml`**: every line of text (title, taglines, date, session times,
   tags, event copy). Look: `src/index.css`. Markup, logos and the page script:
   `src/template.html` (rarely needed). `src/build.py` puts them together.
2. `./run.sh open` builds `_build/index.html` and opens it. `./run.sh build` builds only.
3. When good enough, paste `_build/index.html` into page 22's code editor in Mautic. The
   builder (GrapesJS) should lift the `<style>` block into the page CSS; if it doesn't,
   paste the contents of `src/index.css` into its CSS box instead. Keep the `<script>` at
   the end: it draws the logos and mesh, fills the ink/BW posters, scales the cards and
   adds the Save/Copy buttons. Then check the public URL still shows those.
4. Mautic's own export drops the script; if a fresh copy is ever pulled, take it from the
   public URL and re-derive `src/template.html` from it.
