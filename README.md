# eoy-gg — End of Year Gathering assets

Promo assets for *Community Driven Technology: End of Year Gathering*, exported from the
page on Mautic (Electron Workshop): landing page 22, preview at
public at https://engage.electronworkshop.com.au/2612-community-tech-eoy (preview/22 needs a login).
Five artboards: square 1080², Meetup 1200×675, and
three A4 posters (full colour, ink friendly, black and white).

## Executive summary

As at 2026-12-06:

1. **What:** local working copy of the Mautic page, so it can be edited here and pasted back.
2. **Where it stands:** text now comes from `page.yaml`, built into `index.html`; two free sessions and a hardware exchange tag added, not yet pasted back into Mautic.
3. **Next action:** human pastes `index.html` + `index.css` into Mautic page 22 and checks the public URL.
4. **Risk:** Mautic may rewrite markup on re-import; check the page there after pasting back.

## Workflow

1. Edit **`page.yaml`**: every line of text on the page (title, taglines, date, session
   times, tags, event copy). Look and layout: `index.css`. Markup, logos and the page
   script: `src/template.html` (rarely needed).
2. `./run.sh preview` builds `index.html` and `preview.html` (`src/build.py`) and opens the
   preview. `index.html` is generated: don't edit it by hand, it is overwritten.
3. When good enough, paste `index.html` and `index.css` into the page 22 builder in Mautic.
   Keep the `<script>` at the end of `index.html`: it draws the logos and mesh, fills the
   ink/BW posters, scales the cards and adds the Save/Copy buttons. Then check the public
   URL still shows those.
4. Mautic's own export drops the script; if a fresh copy is ever pulled, take it from the
   public URL and re-derive `src/template.html` from it.
