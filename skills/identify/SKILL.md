---
name: identify
description: This skill should be used when the user asks to identify or analyse the look and structure of a website, a social profile or a set of images — "identify this site", "analyse the style of <url>", "what colours and fonts does <url> use", "which components does this page have", "extract the brand palette from this Instagram", "which colours does this business use", or Dutch phrasing such as "identificeer deze site", "welke kleuren gebruikt deze zaak", "kleuren uit instagram halen", "merkkleuren bepalen" or "analyseer de huisstijl van <url>". It produces one report with a readable page and embedded JSON. Not for converting a site to Statamic (the convert skill), and it needs no Statamic site.
---

# Identify a site's look and structure

Take **one source** and report everything worth knowing about its look and
structure in **one HTML report** with two layers:

- a **readable page** for the user (colours, type, shape, structure);
- an embedded **JSON** (`<script type="application/json" id="site-identity">`,
  schema `0.1`) with every finding, for tools that read it later.

The JSON is the source of truth: write it first, write the page from it,
check they agree, then publish.

Sources (one per run):

| Source | Path through this skill | Report sections |
|---|---|---|
| a page URL, or a local HTML file | **Page source** | Colours, Typography, Shape, Structure, Other, Screenshots |
| a social profile URL, an image folder or a logo | **Image source** | Colours, Provenance, Caveats |

The rules — what to measure, how to cut blocks, ranks, the JSON schema, the
report, publishing and privacy — are in the **Inlined references** at the
end of this file. Follow them; this part is the order of work.

This skill reads and reports. It does not change the user's project and
does not commit.

## Start — every run

1. **Which source?** A URL to a page or a local `.html` file → page source.
   An Instagram / other social profile URL, a folder of images or a logo
   file → image source. Two sources in one request: do the first, tell the
   user to ask again for the second.
2. **Language**: the user's language for the readable page (the language
   they wrote in). JSON keys stay English.
3. **Work folder**: once per run, outside any repo, and note its absolute
   path:

   ```bash
   mktemp -d    # prints e.g. /tmp/tmp.Ab12Cd — call it <work> below
   ```

   Shell variables and `cd` do not carry over between Bash calls: write that
   path **literally** in every later command, and start every
   `playwright-cli` command with `cd <work> &&` (it writes a
   `.playwright-cli/` folder into the current directory, which must never
   land in the user's project).
4. **Publishing target**: are the `claude-artifacts` tools (`publish_files`)
   available, loaded or deferred (load deferred ones with `ToolSearch`)?
   Then the report becomes a private artifact; otherwise the local folder
   `./site-identity-<name>/` (see **Publishing**).

## Page source

1. **Reachable?** A URL: `curl -sS -L -o <work>/raw.html -w '%{http_code}\n' "<url>"`.
   Not 200 → say what came back and stop. A local file: check it exists; to
   render it, serve its folder (Playwright refuses `file://`):

   ```bash
   lsof -nP -iTCP:8765 -sTCP:LISTEN -t    # must print nothing; else take the next port
   python3 -m http.server 8765 --bind 127.0.0.1 --directory "<folder>" >"<work>/src.log" 2>&1 & echo $! >"<work>/src.pid"
   curl -sS --retry 10 --retry-connrefused --retry-delay 1 -o /dev/null -w '%{http_code}\n' "http://127.0.0.1:8765/<file>"
   ```

   Stop the server by its pid when done (`kill "$(cat <work>/src.pid)"`),
   also after a failure. Never kill a process you did not start.
2. **Render and measure** (`command -v playwright-cli`; missing → step 3 in
   html-only mode):

   ```bash
   cd <work> && playwright-cli open "<url>"
   cd <work> && playwright-cli resize 1440 900
   cd <work> && playwright-cli eval "() => document.documentElement.scrollHeight"
   cd <work> && for i in 0 1 2 3 4 5; do playwright-cli eval "() => scrollTo(0, $((i*850)))"; playwright-cli screenshot --filename "<work>/desktop-$((i+1)).png"; done
   cd <work> && playwright-cli resize 390 844
   cd <work> && for i in 0 1 2 3 4 5 6 7 8 9; do playwright-cli eval "() => scrollTo(0, $((i*800)))"; playwright-cli screenshot --filename "<work>/mobile-$((i+1)).png"; done
   cd <work> && playwright-cli resize 1440 900
   ```

   Adjust the loops to the measured height (one viewport-sized shot per
   step, a little overlap). No `--full-page` shots. Use `eval` with
   `getComputedStyle` / `getBoundingClientRect` for every measurement in
   **Fetching**, look at every screenshot, take one element screenshot per
   block (**Block crops**), and only then measure the **interactive
   states** (hover, active, focus) as **Fetching** describes. Close with
   `cd <work> && playwright-cli close`.
3. **Read the raw HTML and CSS** (linked stylesheets too) for fonts and
   their sources, links, favicon, languages, stack and social links. In
   html-only mode this is the whole measurement: values `declared`, states
   from the `:hover` / `:active` / `:focus` rules, and the caveat.
4. **Analyse**: header and footer, blocks, kinds, same blocks, left-out
   parts, taxonomies, fonts, colour ranks and contrast — each by its rule.
5. **Write the JSON** to `<work>/site-identity.json`, every top-level key
   present, in schema order. Validate it parses:
   `python3 -c "import json,sys; json.load(open(sys.argv[1]))" <work>/site-identity.json`.
6. **Write the report** `<work>/index.html` from the JSON (see **Report**),
   embedding the JSON in the `site-identity` script element with every
   `</` escaped as `<\/`, and `data-block="<index>"` on each block card.
7. **Consistency check**: run `scripts/check-report.py` on the report (see
   **Report**); fix and re-run until it prints `OK`.
8. **Publish** (see **Publishing**) with the screenshots, and stop any
   server you started.

## Image source

Follow **Image path** step by step: get the images (local folder or logo
directly; a social profile through a visible window the user logs in to
themselves, see **Privacy**), look at every one, curate and record the
exclusions, run `colors.py` from a venv in the work folder (`palette`,
`focus` on the logo, `contrast`), rank, then write the JSON, the report
(Colours, Provenance, Caveats), check and publish as for a page source.

## Finish

Tell the user, in their language, in a few lines: the link or the folder,
the three ranked colours with hex, the fonts, the number of blocks (page
source) or images counted (image source), and the main caveats. Do not
paste the JSON.

## Problems

- **Source unreachable** (no 200, file missing, login wall without a
  login): say what happened; for a social profile offer the image route;
  stop otherwise. Write no report.
- **Playwright missing**: html-only mode with the caveat; do not stop.
- **The consistency check keeps failing**: fix the visible part from the
  JSON, not the other way round.

<!-- BEGIN INLINED REFERENCES: generated by scripts/inline-references.py, edit references/ instead -->

## Inlined references

<!-- source: skills/identify/references/identify.md -->
### Identify rules

How `identify` measures a source, what it records, and how the report is
built. The measuring and cutting rules match `convert`'s, but `identify`
describes what the page **is**; it never says what something becomes in
Statamic.

#### Fetching (page source)

- Look at the **rendered** page, never the raw source alone: many stacks
  (WordPress builders, Wix, Livewire, React) put little of what a visitor
  sees in the HTML. Use headless Playwright at **1440 px** (desktop) and
  **390 px** (mobile) wide.
- Collect per width: screenshots of the whole page, one per viewport
  height while scrolling (never one full-page image cut into pieces), the
  top-level structure (`header`, `main` and its direct children, `section`,
  `footer`, or the top-level `div` wrappers when the page has none of
  those), headings in order with their level, and computed styles of the
  main elements (background colour per block, text colour, font family,
  size, weight and line height of body text and each heading level, button
  colours, radii, shadows, the content container's max width, vertical gaps
  between blocks). Measure with `getComputedStyle` and
  `getBoundingClientRect`; do not guess from class names. Typography,
  shape, container width, gaps and states are measured at **1440 px**;
  resize back to 1440 after the mobile screenshots before measuring.
- **Interactive states.** Start clean: `playwright-cli reload` (hide the
  cookie dialog again if you hid it), then read **every rest value first**,
  before any hover, press or focus. For each distinct button style (primary,
  secondary, header button) and the first body text link: read
  `getComputedStyle` at rest, then `playwright-cli hover <ref>` and read
  again, then `playwright-cli mousedown` (with the pointer on the element)
  and read again; then **move the pointer off the element**
  (`playwright-cli mousemove 0 0`) **before** `playwright-cli mouseup`, so
  the press does not click and navigate. If the URL changed anyway
  (`eval "() => location.href"`), `go-back` and take a fresh `snapshot`.
  Then focus it
  (`playwright-cli press Tab` until it has focus, or `eval` `el.focus()`)
  and read the outline / ring; focus goes **last**, after all hovers and
  presses (a focused element keeps its focus style and can look pressed).
  If a rest value looks like a hover or focus colour, reload and read it
  again. Get `<ref>` from `playwright-cli snapshot`.
- **Read colour where the text is.** A link or button often puts its text
  in a child (`<span>`, an icon wrapper): read `color` and
  `text-decoration` from the deepest element that holds the text, and the
  background from the element that paints it. A text colour of the outer
  `<a>` that differs from what the screenshot shows means you read the
  wrong element.
  Record each in `states`, evidence `measured`. **Measure states last**,
  after every screenshot is taken (or `playwright-cli reload` before taking
  more): a hover, pressed state or focus ring left behind ends up in the
  screenshots as if it were the site's.
- **Block crops**: take one element screenshot per block at 1440 px
  (`playwright-cli screenshot <ref> --filename "<work>/block-<index>.png"`,
  `<ref>` of the block's outer element from `snapshot`) and use that as the
  block's `screenshot`. First hide every `position: fixed` or `sticky`
  element (header, cookie bar, chat button) with `visibility: hidden`
  through `eval`, or it lands on top of the crop; show them again after
  the crops. Never use a scrolled viewport shot as a block crop:
  it does not line up with the block.
- Read the raw HTML and CSS as well, for what rendering hides: font sources
  (`fonts.googleapis.com`, `use.typekit.net`, `@font-face` URLs), link
  targets, list URLs, favicon, `lang` and `hreflang`, generator meta and
  asset paths that reveal the stack (`/wp-content/`, `webflow.js`,
  `_next/`, `wix`), social links.
- **Without Playwright**, work from the HTML and CSS only: every value read
  from CSS rules gets evidence `declared` (not `measured`); `:hover`,
  `:active` and `:focus` rules give the `states`, also `declared`; set
  `source.renderer` to `"html-only"`; add a caveat that the page was not
  rendered (no screenshots, gaps and wrapping not verified) and show that
  caveat in the Screenshots section instead of images. Do not stop for this.

#### Header and footer

- Split them off first. They are not blocks.
- Header: logo (image or wordmark, its alt text and colours), menu items
  with their link targets, header buttons.
- Footer: menus (each its own list), address, phone, e-mail, opening hours,
  social profiles.
- Cookie banners, chat widgets, newsletter popups, consent dialogs and
  tracking pixels → left out: one `left_out` entry each, with why.

#### Cutting the page into blocks

Combine these signals; none decides alone:

1. **Page structure**: `<section>` elements and the top-level containers in
   `<main>` (or in `<body>` when there is no `<main>`). **Descend through
   single-child wrappers first**: as long as a container has only one
   visible child (taller than about 40 px, not `position: fixed`, so a
   cookie dialog or fixed header does not count), go one level down; look for
   blocks only at the first level with several visible children, and
   descend the same way inside any child that still holds several `h2`s.
   Many sites wrap the whole page in `#app`, `.page` or a framework root;
   measuring "the children of `<body>`" there finds one giant block. In
   Playwright:

   ```js
   () => { const kids = e => [...e.children].filter(c => c.getBoundingClientRect().height > 40
       && getComputedStyle(c).position !== 'fixed');
     let n = document.querySelector('main') || document.body;
     while (kids(n).length === 1) n = kids(n)[0];
     return kids(n).map(e => [e.tagName, e.className, getComputedStyle(e).backgroundColor,
       Math.round(e.getBoundingClientRect().height), e.querySelectorAll('h2').length]) }
   ```
2. **Content structure**: a new `<h2>` almost always starts a block.
3. **What you see**: a change of background colour, or a large vertical gap,
   measured in the rendered layout (or read from the CSS in html-only mode).
4. **Repetition**: a thing repeated three or more times is a set of items
   inside one block, not three blocks.

When the signals disagree, pick one cut and write the conflict into that
block's `doubts`.

**Block size.** One block is what an editor would want to move or remove on
its own. A hero with a row of steps directly under it is two blocks, even on
the same background. A heading with its own intro paragraph stays in the
block it introduces.

#### Kind of each block

Every block gets exactly one `kind`:

- **`fixed`** — content written into the page itself.
- **`list`** — items that come from a source: each item links to its own
  detail URL under a shared path (`/news/…`), a "more" / "all" link to an
  overview, dates or authors per item. A repeated row without those signs (a
  static logo row, a row of USPs, team photos without links) is `fixed` with
  a repeating field.
- **`functionality`** — a search, a checker, a calculator, an interactive
  map, a login, a booking widget, a working filter. One line in `notes` on
  what it does.

#### Same block

- Same structure, different content → the later block's `same_as` is the
  `index` of the first; one entry in `differences` per visual difference
  (background colour, image left or right, 3 or 4 columns, list source).
- Separate blocks only when the difference does not fit in one or two
  differences. Say in `notes` why two look-alike blocks are not the same.

#### Taxonomies

Only with evidence on the page: labels or badges on cards; a fixed title
prefix used for several items ("Training: …", "Webinar | …"); filter
buttons or tabs above a list; URLs like `/news/category/training` or
`?topic=`. Record only the terms actually seen, with the evidence, in
`taxonomies`.

#### Fonts

- Recognise a font by its family name in the CSS and its source URL, not by
  the screenshot.
- **Free** (Google Fonts, Fontsource, SIL OFL): `free: true`, the source
  (`google-fonts`, `fontsource`, `self-hosted`).
- **Paid** (Adobe Fonts / Typekit, `use.typekit.net`, foundry licences,
  MyFonts, Monotype): `free: false`, `source: "adobe-fonts"` (or the
  foundry), and `alternative`: the closest free font (same classification,
  similar width and x-height). **Never copy a paid font's URL** (the kit or
  CSS URL) into the report or the JSON; name the service only.

#### Colour ranks

- **primary** — the brand's own colour on the most prominent places
  (header, main buttons, headings) → `token: "brand"`.
- **secondary** — the second colour covering a lot of area (dark sections,
  footer) → `token: "deep"`.
- **tertiary** — the accent used sparingly for highlights and calls to
  action → `token: "accent"`.
- Everything else is `neutral`, with a role token: `ink` (body text),
  `mute` (muted text), `surface` (light section background), `line`
  (borders), `white`, or a role-named addition (`brand-dark`,
  `accent-ink`). Name a token for its role, never its value.
- A colour seen **only** in a hover, active or focus state goes in
  `states`, never in `colors`.
- `accent-ink`: when the accent does not reach 4.5:1 on white, add a
  `derived` darker variant that does, and say so.
- Contrast: every colour gets its ratio against the background(s) it sits
  on or is used with (WCAG 2.x ratio, two decimals), `pass` = ratio ≥ 4.5
  (≥ 3 for text ≥ 24 px or bold ≥ 18.66 px, say which).

#### JSON schema 0.1

One `<script type="application/json" id="site-identity">` in the report,
holding one object with exactly these top-level keys, in this order. Every
key is present; use `[]`, `{}` or `null` when there is nothing. Hex values
lower case, `#rrggbb` (`#rrggbbaa` only for real transparency). Lengths as
the CSS gives them (`"56px"`, `"1.1"`).

```json
{
  "schema_version": "0.1",
  "source": {
    "type": "url | images",
    "url": "page or profile URL, or null",
    "path": "local file or folder relative to the current directory (never absolute), or null",
    "fetched_at": "ISO-8601",
    "renderer": "playwright | html-only | images",
    "viewports": [1440, 390]
  },
  "colors": [
    { "hex": "#0b5d4b", "rank": "primary", "token": "brand",
      "usage": ["header background", "primary buttons", "h1"],
      "contrast": [{ "on": "#ffffff", "ratio": 7.41, "pass": true }],
      "evidence": "measured", "where": "selector, element or image" }
  ],
  "states": [
    { "element": "primary button",
      "default": { "background": "#…", "text": "#…", "border": "#…" },
      "hover":   { "background": "#…", "text": "#…", "border": "#…" },
      "active":  { },
      "focus":   { "outline": "…" },
      "evidence": "measured" }
  ],
  "typography": {
    "families": [
      { "family": "Inter", "role": "body | display | mono", "free": true,
        "source": "google-fonts", "weights": [400, 700], "alternative": null,
        "evidence": "declared" }
    ],
    "scale": {
      "body": { "family": "Inter", "size": "18px", "weight": 400, "line_height": "1.6" },
      "h1": { }, "h2": { }, "h3": { }, "h4": null
    }
  },
  "shape": {
    "radii": { "button": "999px", "card": "12px" },
    "shadows": { "card": "0 4px 16px rgba(16,36,62,.08)" },
    "container_max_width": "1200px",
    "section_gap": "96px",
    "buttons": [{ "name": "primary", "background": "#…", "text": "#…", "radius": "999px", "padding": "14px 28px" }]
  },
  "header": {
    "logo": { "type": "image | wordmark", "alt": "…", "colors": ["#…"] },
    "menu": [{ "label": "…", "href": "…" }],
    "buttons": [{ "label": "…", "href": "…", "style": "primary" }]
  },
  "footer": {
    "menus": [[{ "label": "…", "href": "…" }]],
    "contact": { "address": null, "phone": null, "email": null, "hours": null },
    "social": [{ "network": "instagram", "href": "…" }]
  },
  "blocks": [
    { "index": 1, "type": "hero", "kind": "fixed | list | functionality",
      "same_as": null, "differences": [],
      "background": "#ffffff", "colors": ["#…"], "type_styles": ["h1", "body"],
      "fields": [{ "name": "heading", "type": "text | rich_text | image | link | list | number | date" }],
      "content": { "heading": "real text as on the page" },
      "screenshot": "block-1.png or null", "notes": "", "doubts": [] }
  ],
  "left_out": [{ "what": "cookie banner", "why": "consent dialog" }],
  "taxonomies": [{ "name": "topic", "terms": ["Training", "Webinar"], "evidence": "title prefixes 'Training:' and 'Webinar |'" }],
  "meta": {
    "title": "…", "favicon": "href or null", "languages": ["nl"],
    "stack": "wordpress | webflow | … | unknown", "stack_evidence": "…",
    "social": [{ "network": "…", "href": "…" }]
  },
  "provenance": { "counted": [], "excluded": [{ "image": "…", "why": "…" }] },
  "caveats": ["…"]
}
```

- Keep the key order inside each colour entry as shown (`hex`, `rank`,
  `token`, `usage`, `contrast`, `evidence`, `where`).
- `evidence`: `measured` (computed style or pixel data from the rendered
  page), `declared` (read from CSS without rendering), `derived`
  (calculated, e.g. `accent-ink`), `estimated` (from imagery). A value
  guessed from a class name is not allowed at all.
- `content` holds the real text per field (lists as arrays of objects).
- Free-text values the page shows (`usage`, `notes`, `doubts`, `why`,
  `evidence` sentences, `caveats`, state `element` names) are written in the
  **user's language**, like the visible part; keys, enum values, tokens and
  the source's own text stay as they are.
- Image sources fill `colors`, `provenance` and `caveats`; the page-only
  keys stay empty (`[]`, `{}`, `null`).

#### Report

One HTML page, written fresh for each run; layout and styling are free, but:

- **Write the JSON first**, then the visible part from the JSON.
- The visible part is in the **user's language**; JSON keys stay English.
- Built as **visually separate blocks**, in this order:
  1. **Colours** first: swatches of everything found, grouped by rank
     (primary, secondary, tertiary, neutrals), each with hex, token, usage,
     contrast verdict and evidence; then the hover / active / focus states
     side by side with their default.
  2. **Typography**: each family rendered in a sample (system fallback when
     the font is paid; say so), free or paid with the alternative, the scale
     table.
  3. **Shape**: radii, shadows, container width, section gap, button
     samples.
  4. **Structure**: header and footer, then one **card per block** with its
     number, type, kind, `same_as`, fields, the colours and type styles used
     in that block, notes and doubts, and its screenshot crop when there is
     one.
  5. **Other**: logo, favicon, languages, stack, social links, left-out
     parts, taxonomies.
  6. **Screenshots**: desktop and mobile with the block numbers drawn over
     them, or the caveat that the page was not rendered.
  For image sources: **Colours**, **Provenance** (which images counted, "N
  of M counted", each exclusion with its reason), **Caveats**.
- Screenshots are separate files next to `index.html`, referenced by
  relative path (`desktop-1.png`); block numbers are drawn as positioned
  HTML labels over the image, not painted into it.
- Each block card carries `data-block="<index>"` (the JSON block index).
  The report's own styling lives in its `<style>` element; inline `style`
  attributes are only for colours from the JSON (swatches, samples).
- Embed the JSON with every `</` escaped as `<\/` (the site's text may
  contain `</script>`).
- **Consistency check before publishing**:
  `python3 "${CLAUDE_PLUGIN_ROOT}/skills/identify/scripts/check-report.py" <work>/index.html`.
  It checks the JSON (parses, schema `0.1`, the top-level keys), that every
  hex / `rgb()` colour in the visible part (case-insensitive, `<style>` and
  `<script>` left out) is in the JSON, that every font family in the JSON
  is shown, that the block cards match `blocks`, and that no local absolute
  path is in the file. Fix every problem it prints (the visible part from
  the JSON, not the other way round) and run it again until it prints
  `OK`; never publish before that.
- No paid font URLs, no cookies, no session data, no logged-in account.

#### Publishing

- **Artifacts connector available**: the `claude-artifacts` tools are
  listed, either loaded or as **deferred** tools. Deferred tools must be
  loaded first: `ToolSearch` with
  `select:mcp__claude-artifacts__guide,mcp__claude-artifacts__publish_files`
  (if that finds nothing, search for `publish_files`). Look for them before
  choosing the local folder. Read its `guide` first as the connector asks,
  then publish `index.html` and the screenshots as **one new private
  artifact** with `publish_files`, title `Site identity — <name>`; give the
  user the link. Do not share it.
- **Publishing refused or failing** (the client may refuse files outside
  the working folder, such as the `mktemp` work folder): write the files to
  `./site-identity-<name>/` (below) and publish from there once; if that is
  refused too, keep the folder and tell the user why there is no artifact.
- **Otherwise**: write the same files to `./site-identity-<name>/` in the
  current directory and give the path. `<name>`: the URL host without
  `www.`; for a local HTML file, the name of the folder holding it; for an
  image folder, that folder's name; for a social profile, the handle.
- Never both an artifact and a folder, except when publishing from the
  folder after a refusal (say so). Never commit, never write anywhere else
  in the user's project.

#### Privacy (social profiles)

- Open the profile **from the work folder**:
  `cd <work> && playwright-cli open --headed --persistent --profile ~/.cache/statamic-kit/identify-browser/ <url>`
  and ask the user to log in **themselves** in that window; wait for their
  go. Never type credentials, never read them. Every later `playwright-cli`
  command starts with `cd <work> &&` too: playwright-cli saves page
  snapshots in `.playwright-cli/` in the current directory, and a snapshot
  of a logged-in page shows the logged-in account.
- When the images are downloaded: `cd <work> && playwright-cli close`, then
  `rm -rf <work>/.playwright-cli` (the snapshots of the logged-in pages).
  Check `ls -a` in the user's current directory shows no `.playwright-cli/`
  you created; remove it if it is there.
- The browser profile stays in `~/.cache/statamic-kit/identify-browser/`.
  It is never copied, committed, published, or referenced in the report.
- Take images, the profile picture and the handle of the **analysed**
  profile only; never the viewer's own avatar, handle or feed (the page's
  navigation shows the logged-in account: skip those images).
- The report and artifact name only the **analysed** profile. They never
  contain the logged-in account's name, cookies, session data, or
  screenshots that show the logged-in user's own account or feed.
- When login is impossible or declined, ask for images or a logo instead.
#### Image path

Turns a feed, a folder of images or a logo into a defensible palette.
**Measured, curated, and checked — in that order.** Clustering is the easy
part; looking at the images yourself and proving the colours can carry text
decide whether the palette is any good. Dominant is not the same as usable:
the real brand colour often covers a few percent of one image.

1. **Get the images.**
   - Local folder or logo file: use it directly (copy into `<work>/images/`).
   - Social profile URL: open it in a visible window with the private
     profile (see **Privacy**), ask the user to log in themselves and say
     when they are done. Then read the image URLs off the DOM with
     `playwright-cli eval` (`[...document.images].map(i => i.currentSrc)`,
     filtered to post images, 9–24 of them) and download them **in the same
     step** with `curl` into `<work>/images/` (CDN URLs are signed and
     expire). Grab the analysed profile's picture too (never the logged-in
     viewer's avatar): it is often the logo. Blocked,
     or the user declines → ask for images or a logo instead.
2. **Look at every image** with Read. Not optional: this is where you learn
   what the brand looks like and spot foreign material.
3. **Curate, and say what you dropped.** Guest events with their own house
   style, collab posts carrying a partner's identity, reposted creator
   content and third-party flyers drag foreign colours in. Keep only images
   where the brand itself is visible; move the rest to `<work>/excluded/`.
   Record both in `provenance` ("N of M counted", each exclusion with its
   reason) so the user can overrule you.
4. **Set up the script** in a venv in the work folder (never the system
   python):

   ```bash
   python3 -m venv <work>/venv && <work>/venv/bin/pip install -q pillow numpy
   <work>/venv/bin/python "${CLAUDE_PLUGIN_ROOT}/skills/identify/scripts/colors.py" selftest
   ```

   `pip` fails (no network): continue on visual estimates from step 2 and
   write that as a caveat; do not stop.
5. **Cluster**: `colors.py palette <work>/images` — clusters per image and a
   pooled result where each image counts equally.
6. **Find the brand colour**: `colors.py focus <logo>` filters dark
   chromatic pixels before clustering (`--light` for the ground colour,
   `--crop x,y,x2,y2` for a sign or awning). Prefer the logo over photos: a
   logo is unlit, a photographed colour carries the weather. If they differ,
   say which you used and why.
7. **Check legibility**: `colors.py contrast name=#hex ...` prints the full
   matrix and the fill-only colours. Do this before assigning ranks; it often
   disqualifies the most attractive colour from carrying text.
8. **Rank** by **Colour ranks**, with evidence `estimated` (`derived` for a
   colour you calculated). Write hex in lower case (the script prints upper
   case). Fill `colors`, `provenance`, `caveats` (sample size, lighting,
   resolution, anything derived); `source.type` is `"images"`,
   `source.renderer` is `"images"`. Then the report and publishing as for a
   page source.

| Mistake | Why it bites |
|---|---|
| Clustering in RGB | Merges dark colours that read as distinct, splits pastels that do not. Use the script (CIELAB). |
| Trusting numbers without viewing the images | A partner brand or a repost does not show in a hex code. |
| Reporting dominant colours as a palette | Frequent colours have no roles and no contrast guarantee. |
| Nudging a hex by eye without saying so | The value stops being evidence. |
| Using the photographed brand colour | Daylight shifts paint and fabric; the logo is the unlit source. |

<!-- END INLINED REFERENCES -->
