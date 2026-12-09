# eoy-gg — End of Year Gathering assets

Promo assets for *Community Driven Technology: End of Year Gathering*, exported from the
page on Mautic (Electron Workshop): landing page 22, preview at
public at https://engage.electronworkshop.com.au/2612-community-tech-eoy (preview/22 needs a login).
Five artboards: square 1080², Meetup 1200×675, and
three A4 posters (full colour, ink friendly, black and white).

## Executive summary

As at 2026-12-09:

1. **What:** local working copy of the Mautic page, so it can be edited here and pasted back.
2. **Where it stands:** logo strip with Linux Victoria and LUV, Merri-bek Tech, Computerbank and Cross Functional Product Builders (Mautic copy: without the last two); A4 landscape sheets with two A5 posters. Earlier: two free sessions, hardware exchange, venue (Kathleen Syme Library and Community Centre, 251 Faraday St, Carlton VIC 3053) and an RSVP QR code on the posters. Not yet pasted into Mautic: the live page still shows one 6 to 8pm session.
3. **Next action:** paste `_build/index.html` and `_build/footer.html` into Mautic page 22 (see Workflow) and check the public URL on laptop and phone.
4. **Risk:** the QR code points at https://electronworkshop.com.au/goto/eoy-gtg-26, which must redirect to Luma before posters go out.

## Workflow

Everything we edit is in `src/`. The build writes three files to `_build/` (gitignored):
`index.html` (the page, CSS inlined, no script), `footer.html` (the script, from
`src/footer.js`) and `preview.html` (both together, for looking at locally).

A second copy goes to `_build/mautic/`: the same page with only the partner logos in
`partners_mautic` (in `src/page.yaml`). That is the one for the Mautic page.

The build needs PyYAML. On a Mac without it: `python3 -m venv .venv && .venv/bin/pip install pyyaml`
(`run.sh` uses `.venv` when it's there).

1. Edit **`src/page.yaml`**: every line of text (title, taglines, date, session times,
   tags, venue, RSVP link, event copy). Look: `src/index.css`. Markup and logos:
   `src/template.html` (rarely needed). Page script: `src/footer.js`. RSVP QR code:
   `src/qr-eoy-gtg-26.svg`. `src/build.py` puts them together.
2. `./run.sh open` builds and opens `_build/preview.html`. `./run.sh build` builds only.
3. When good enough, paste `_build/index.html` into page 22's code editor in Mautic. The
   builder (GrapesJS) should lift the `<style>` block into the page CSS; if it doesn't,
   paste the contents of `src/index.css` into its CSS box instead. Mautic keeps scripts
   apart: paste `_build/footer.html` into the page's "Script inside Footer" box. The
   script fits the text, scales the cards and adds the Save/Copy buttons. Save, then
   check the public URL still shows those.
4. Mautic's own export drops the script; if a fresh copy is ever pulled, take it from the
   public URL and re-derive `src/template.html` from it.
