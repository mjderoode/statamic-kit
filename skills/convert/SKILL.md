---
name: convert
description: This skill should be used when the user asks to convert an existing website, or its homepage, into the Statamic site they are in — "convert this website to Statamic", "rebuild the homepage of <url> in Statamic", "rebuild the homepage of <url> on this Statamic site", "migrate this site to our Statamic setup", "convert the page in source/index.html to this site", or Dutch phrasing such as "zet deze site om naar Statamic", "zet de homepage in <bestand> om naar deze Statamic-site" or "neem de homepage van <url> over". Also when the user approves or continues a conversion in progress ("the analysis is good, go on", "de analyse is goed, ga door", "bouw het maar", "doe je tweaks"). Not for creating a new empty site (the setup skill) or for adding a single block, field or collection (the blueprints skill).
---

# Convert a website to Statamic

Rebuild the **homepage** of one existing website (a URL, or a local HTML file)
on a clean statamic-kit site: header and footer into navigations and globals,
everything between into reusable page-builder blocks filled with the real
text. First as close to the original as possible, then a separate pass of
small improvements.

This skill **recognises**: it finds the blocks, sees which ones are the same
and separates content from design. The Statamic writing is done by the
`blueprints`, `templates` and `template-review` skills, with the plan the
user approved here.

It runs in **four phases, and stops after each one** for the user:

| Phase | Name (commit) | Writes | Checkpoint |
|---|---|---|---|
| 1 | fetch and analyse | `analysis.md`, `progress.md` | 1 |
| 2 | map and theme | `mapping.md`, `blocks/<handle>.md`, the theme in `site.css` | 2 |
| 3 | build and compare | sets, partials, collections, taxonomies, globals, navigations, content; deviations in `analysis.md` | 3 |
| 4 | tweaks | small improvements, `tweaks.md` | 4 (end) |

The references this skill needs are inlined at the end of this file
(**Inlined references**): **Conversion rules** (what counts as a block, the
same-block rule, taxonomy evidence, theme, fonts, comparison, the tweak
boundary) and **Conversion documents** (the templates of every file in
`docs/conversion/`). Do not read reference files from the plugin folder.
Statamic facts come from those references, the other kit skills and the
site's own files, never from memory.

Run from inside the target site's directory; that site is where everything
is written.

## Start — every run

Do these checks in order, before writing anything.

### 1. Resume or start

- If `docs/conversion/progress.md` exists, this is a conversion in progress.
  Read it and `docs/conversion/*.md`. The source is the one in
  `progress.md`. A ticked phase is done and committed; the user's reply
  to its checkpoint approves it or asks for changes. A phase marked
  "not committed" is **not done**: its work is already in the working tree,
  so do not redo it; make its missing commit first (and tick it in that
  commit), then handle the reply as for a ticked phase. The next phase is
  the **first unticked** one; never redo a ticked phase.
  - The user approves ("good, go on", "bouw het maar") → run that next
    phase.
  - The user asks for changes to the last phase instead → make them in that
    phase's documents and files, commit as
    `convert: phase N — <name> (revised)`, report and stop again.
  - All four ticked → the conversion is done; say so and offer a single
    change through the other skills.
  - The user names a different source than `progress.md` → ask before
    doing anything.
- Otherwise this is phase 1 on the source the user named.

### 2. Is this a statamic-kit site?

Follow **Project detection** (inlined below) for the Statamic version and
the Eloquent stop (where it says "SKILL.md step 1", read this check); its
page-builder sections tell you how to find the builder.
A site as `/statamic-kit:setup` leaves it has all of:

- `resources/views/blocks/` with set partials;
- `resources/blueprints/collections/pages/page.yaml` with a `page_builder`
  replicator;
- `resources/css/site.css` with a `@theme` block;
- a git repository.

If one is missing, **stop**: say this is not a statamic-kit site (name what
is missing) and point to `/statamic-kit:setup` to create one, then convert
on that site. Write, edit and create nothing — no `docs/conversion/` either.
The same for the Eloquent stop.

### 3. Can the source be read?

- **Local file**: the path relative to the site root (or absolute) exists
  and is readable (`test -r <path>`). Its folder is the page's base for
  relative CSS and images.
- **URL**: `curl -sSL -o /dev/null -w '%{http_code} %{url_effective}' <url>`
  gives 200, and the body is not a bot check (Cloudflare "Just a moment",
  `cf-chl`, "Attention Required", a captcha, a login wall). Many sites refuse
  `curl` but render in a browser, so on another status or a bot-check body,
  open the URL with headless Playwright (see **Looking at pages with
  Playwright**). The source is readable when the rendered page is the real
  page; take the raw HTML from it then
  (`playwright-cli eval "() => document.documentElement.outerHTML"`). It is
  unreadable only when the rendered page is also a challenge, a login wall or
  an error page, or Playwright is not available.

If not, **stop**: say the source cannot be read and why (missing file, 404,
bot check, login wall), and ask for the right path, file or URL (or a saved copy of the
page). Write, edit and create nothing — no `docs/conversion/` either — and
never convert another page in its place.

### 4. Language

Write the documents in `docs/conversion/` and the checkpoint reports in the
**language of the user's request** (a Dutch request gets Dutch documents;
the heading table in **Conversion documents** has the Dutch names). Commit
messages stay in the fixed English format below. Content is the source's
own text, never translated.

## Looking at pages with Playwright

Shell variables and `cd` do not carry over from one Bash call to the next.
So, once per run, create a work folder **outside** the site repo and note
its absolute path:

```bash
mktemp -d    # prints e.g. /tmp/tmp.Ab12Cd — call it <work> below
```

Write that path **literally** in every later command (never `$tmp`), and
start every `playwright-cli` command with `cd <work> &&`: it writes a
`.playwright-cli/` folder into the current directory, which must never land
in the site repo. Screenshots go to `<work>/…` too, so nothing of this is
committed.

**Background servers.** Each server is one process on its own port:

1. **Port free first:** `lsof -nP -iTCP:<port> -sTCP:LISTEN -t` prints
   nothing. If it prints a pid, something else is serving there and Playwright
   would measure the wrong page: take the next port, or stop and say so when
   none is free. Never kill a process you did not start.
2. **Start** with output redirected and the pid saved, or the Bash call
   hangs, and **check it answers** in the same call:

   ```bash
   python3 -m http.server 8765 --bind 127.0.0.1 --directory "<source-folder>" >"<work>/src.log" 2>&1 & echo $! >"<work>/src.pid"
   curl -sS --retry 10 --retry-connrefused --retry-delay 1 -o /dev/null -w '%{http_code}\n' "http://127.0.0.1:8765/<file>"; kill -0 "$(cat "<work>/src.pid")"
   ```

   No 200, or the process is gone: read the log; do not capture the page.
3. **Stop** it by its pid before the checkpoint, also when something failed
   on the way, then check the port is free again:

   ```bash
   kill "$(cat "<work>/src.pid")"; sleep 1; lsof -nP -iTCP:8765 -sTCP:LISTEN -t
   ```

1. **`playwright-cli`** (headless by default). It refuses `file://` URLs, so
   serve a local source with the `http.server` line above and open
   `http://127.0.0.1:8765/<file>`.

   ```bash
   cd <work> && playwright-cli open "<url>"
   cd <work> && playwright-cli resize 1440 900
   cd <work> && playwright-cli eval "() => document.documentElement.scrollHeight"
   cd <work> && for i in 0 1 2 3 4 5; do playwright-cli eval "() => scrollTo(0, $((i*850)))"; playwright-cli screenshot --filename "<work>/source-1440-$i.png"; done
   cd <work> && playwright-cli eval "() => [...document.querySelectorAll('main > *')].map(e => [e.tagName, e.className, getComputedStyle(e).backgroundColor, Math.round(e.getBoundingClientRect().height)])"
   cd <work> && playwright-cli resize 390 844
   cd <work> && for i in 0 1 2 3 4 5 6 7 8 9; do playwright-cli eval "() => scrollTo(0, $((i*800)))"; playwright-cli screenshot --filename "<work>/source-390-$i.png"; done
   cd <work> && playwright-cli close
   ```

   **Screenshots per viewport, not per page.** Scroll and take one
   viewport-sized screenshot per step (a step a little under the viewport
   height, so the shots overlap), as many steps as `scrollHeight` needs:
   adjust the loop to the height you measured. Do not take a `--full-page`
   screenshot and cut it up (`sips --cropOffset` and similar give wrong
   crops), and do not read a full-page image whole: a tall page is scaled
   down until its text and gaps cannot be judged. A fixed header that shows
   in every shot is expected. Use the same steps for the rebuild in phase 3,
   so source and rebuild shots line up.

   Use `eval` with `getComputedStyle` / `getBoundingClientRect` for every
   measurement listed under **Fetching**, and look at the screenshots.
2. **`npx playwright`** if `playwright-cli` is missing or fails:
   `cd <work> && npx -y playwright screenshot --full-page --viewport-size "1440,900" <url> "<work>/source-1440.png"`
   (and `390,844`); a local file may be passed as `file://<absolute path>`.
   This can only shoot the whole page: look at it for order and colours, do
   not crop it, and take sizes and gaps from the CSS.
3. **Neither works** (not installed, no browser, sandbox): say so, go on
   with the raw HTML and CSS, and write the caveat in `analysis.md` (no
   rendered colours, gaps or wrapping). Do not stop for this.

## Phase 1 — fetch and analyse

1. Fetch the page (above) at 1440 and 390 px, plus the raw HTML.
2. Apply **Conversion rules**: split off header and footer; cut the rest into
   blocks; give each block its kind; apply the same-block rule; look for
   taxonomy evidence; list left-out parts and doubts.
3. Write `docs/conversion/analysis.md` and `docs/conversion/progress.md`
   (phase 1 ticked) from **Conversion documents**.
4. Commit: `convert: phase 1 — fetch and analyse`.
5. **Checkpoint 1** (below), then stop. Write no theme, mapping, blueprint,
   template or content in this phase.

## Phase 2 — map and theme

1. **Theme**: write the extracted values into the `@theme` block of
   `resources/css/site.css` per **Theme** and **Fonts** — keep the token
   names, replace the values, add role-named tokens where needed. Free fonts:
   swap the `@import` at the top of `site.css` to the `@fontsource-variable`
   package and add it to `package.json` (`npm install -D <package>` when
   `node_modules/` exists, else edit `devDependencies` and say
   `npm install` is still to run). Paid fonts: the closest free font, with
   the licence note. No CDN or Typekit link in the site.
2. **Mapping** per **Mapping blocks to sets**: compare each block with the
   sets already in `page.yaml` (reuse, adapted, or new), each list to a
   collection (and taxonomy), header and footer to navigations and globals.
   Choose the set handles here (snake_case, named after what the block is,
   not after the source's wording).
3. Write `docs/conversion/mapping.md` and one `docs/conversion/blocks/<handle>.md`
   per set; tick phase 2 in `progress.md`.
4. Commit: `convert: phase 2 — map and theme`.
5. **Checkpoint 2**, then stop. No blueprint, partial or content changes in
   this phase: those wait for approval of the mapping.

## Phase 3 — build and compare

The user's approval at checkpoint 2 approves `mapping.md` and
`blocks/*.md` as the plan for the build. **That approval is the explicit
pre-approval the `blueprints` and `templates` hard gates ask for**: hand them
the mapping as their plan, say it is pre-approved, and let them present it
and write in the same turn, without stopping for a second approval.

1. **Structure — the `blueprints` skill.** Call the Skill tool with
   `statamic-kit:blueprints` once for all of it, with `args` like:

   > Pre-approved plan from the convert skill: the user approved this
   > mapping at convert checkpoint 2 ("<the user's words>"). I approve your
   > plan in advance — go ahead without waiting. Page builder:
   > `page_builder` in `resources/blueprints/collections/pages/page.yaml`.
   > <per set from `blocks/*.md`: handle, new or "extend the existing set",
   > fields and options, partial in `resources/views/blocks/` built on the
   > theme tokens>; <per list: collection handle, route, entry blueprint
   > fields, taxonomy and terms>; <global fields>; <navigation `footer`>.

   Forms are not part of this call (`blueprints` leaves them to `forms`).

   Then follow the `blueprints` instructions as loaded, including its
   verification and template review. Its ambiguity stops still apply, but
   the mapping answers the usual ones: the builder is `page_builder`, and a
   handle that exists is extended as the mapping says. Stop and ask only for
   an ambiguity the mapping does not settle.
2. **Form — the `forms` skill**, when the mapping has one: Skill tool with
   `statamic-kit:forms` and the same kind of pre-approved plan: the form
   handle, title, fields with labels and validation, `store`, and — when
   the mapping replaces the sample form — "replace the sample form
   `contact`: delete its config and blueprint, the site keeps one form".
   The `form` set's partial and fields go in the `blueprints` call.
3. **Header and footer — the `templates` skill**, when the header or footer
   partials must change (the header button from `brand`, a footer
   navigation): Skill tool with `statamic-kit:templates` and the same kind
   of pre-approved plan from the **Header and footer** table.
4. **Content — yourself**, following the format of the files already there
   and **Building**:
   - `content/collections/pages/home.md`: replace the sample `page_builder`
     items with the converted blocks in source order (`id`, `type`,
     `enabled: true`, the fields), real text exactly as the source has it;
   - the list entries (only the items shown on the homepage), each with a
     unique `id` (`uuidgen | tr A-Z a-z`), and their taxonomy terms;
   - global values in `content/globals/default/*.yaml`, navigation trees in
     `content/trees/navigation/*.yaml` (entries by `id`, URLs as `url:`);
   - placeholders for images; large inline SVGs as files in
     `public/assets/` (never inline in a partial or in content).
5. **Review**, only once steps 1–4 are finished: every new or changed
   partial goes through the `statamic-kit:template-reviewer` agent. Run it
   in the foreground (never `run_in_background`) and do not write while it
   runs: it reads the content and blueprints too, and a review of files
   still being written reports problems that are already gone. If the `blueprints` or
   `templates` run did not dispatch it for a partial, dispatch it yourself
   (Agent tool, `subagent_type: "statamic-kit:template-reviewer"`, the
   partial paths and the blueprint path) and fix its must-fix findings in
   those partials. If the Agent tool is not available, call the Skill tool
   with `statamic-kit:template-review` and the partial paths instead. If
   that cannot run either, write "review not run: <reason>" in the
   checkpoint report; never report an unrun review as done.
6. **Check** that every touched YAML file parses (as in the `blueprints`
   skill) and that every set has its partial.
7. **Compare** per **Comparing**. When `vendor/` and `node_modules/` exist,
   run `npm run build`, then first check whether the site is already served: a
   site from `setup` usually runs on MageBox at `https://<name>.test`. Take
   the URL from `APP_URL` in `.env` (or the site's `CLAUDE.md`) and request it
   with `curl -sSk -L -w '\n%{http_code}\n' <APP_URL>` (`-k` accepts the
   local MageBox certificate). It counts when the status is 200 **and** the
   body holds a heading you just converted (another project's catch-all vhost
   can answer a `.test` domain with 200). Then capture that URL like the
   source and **start no server**.

   Only when it does not (or Playwright cannot open it), start a local one as
   under **Background servers** (port 8766). Use PHP's built-in server with Laravel's router, not
   `php artisan serve`, which starts a second process that can outlive the
   saved pid. From the site root:

   ```bash
   (cd public && exec php -S 127.0.0.1:8766 ../vendor/laravel/framework/src/Illuminate/Foundation/resources/server.php >"<work>/site.log" 2>&1) & echo $! >"<work>/site.pid"
   curl -sS --retry 10 --retry-connrefused --retry-delay 1 -o /dev/null -w '%{http_code}\n' http://127.0.0.1:8766/; kill -0 "$(cat "<work>/site.pid")"
   ```

   Capture `http://127.0.0.1:8766/` like the source at 1440 and 390 px. Stop
   it with `kill "$(cat "<work>/site.pid")"` (and the source server with its
   pid), and check both ports are free, before the commit. When the site
   can neither be reached nor served, compare
   without rendering as the rule says and record
   "rebuild not rendered: <reason>". Fix what you can in the theme or the
   partials; write the rest under **Unresolved deviations** in
   `analysis.md`.
8. Tick phase 3 in `progress.md`; commit:
   `convert: phase 3 — build and compare`.
9. **Checkpoint 3**, then stop. No tweaks before the user approves the
   rebuild.

## Phase 4 — tweaks

The user's approval at checkpoint 3 starts the tweak pass. Look over the
rebuild for improvements inside the **Tweak boundary**; the brand colours,
the typography's character, the block order and layout and every text stay
exactly as they are.

For **each** tweak, one at a time:

1. make the change (in the theme first where it applies);
2. add its row to `docs/conversion/tweaks.md` (what, why, where, and the
   commit message as the commit);
3. commit only those files, in its own Bash call, before starting the next
   tweak: `git add <its files> docs/conversion/tweaks.md && git commit -m "convert: tweak — <what, in a few words>"`.

Because each tweak is committed before the next one starts, two tweaks in
the same file (`site.css`, a partial, `tweaks.md`) are never a reason to
combine them: change, commit, then make the next change in that file.
Never combine two tweaks in one commit, and never commit a tweak together
with documents of another tweak — and never suggest, offer or recommend a
combined commit to the user either, not even as advice after failed
commits. Never batch the commits at the end or
hand them to the user as a script: each tweak's `git commit` runs right
after that tweak, also when an earlier git command failed (see
**Commits**). Ideas outside the boundary go under
**Proposals** in `tweaks.md`, not into the site. Then tick phase 4 in
`progress.md` and commit `convert: phase 4 — tweaks`, and give
**Checkpoint 4** as the closing report.

## Commits

- One commit per phase, after its documents are written and `progress.md`
  is ticked: `convert: phase N — <name>` with the names from the table at
  the top. Tweaks: one commit each, `convert: tweak — <what>`.
- Stage only files this run wrote (`git add <paths>`), never unrelated
  changes that were already in the working tree.
- Run every commit at its own moment, as its own `git commit` call, even
  when git failed earlier in the run. If it fails, leave the files in place,
  go on with the phase, and list each failed commit with its message and
  the error in the checkpoint report so the user can make them one by one,
  in that order. Never replace the commits with a script or a single commit
  at the end, and never advise one.
- If the **phase** commit fails, the phase is not done: in `progress.md`
  leave its box unticked and add "(done, not committed)" (Dutch: "(klaar,
  niet gecommit)") to its line, and say in the checkpoint report that the
  phase still needs its commit. Never report a phase as ticked or committed
  when its commit failed.
- If `git commit` fails for lack of a git identity, commit with
  `git -c user.name="statamic-kit convert" -c user.email=convert@localhost commit …`
  for that commit only, and mention it. Never change the git config.

## Checkpoint report

At the end of every phase, in the user's language:

- **Done** — what this phase produced, with the document paths and the
  commit.
- **Doubts** — where signals disagreed or a choice could go either way, and
  what was chosen.
- **Left out** — what was not converted and why (cookie banners, widgets,
  functionality, deviations not fixed).
- **Kit issues** — problems found in other statamic-kit skills this phase,
  or "none".

Before the report, every background server this run started is stopped
(`kill` by its saved pid, port free) and `playwright-cli close` has run.

End with what the next phase will do and a question: approve to continue,
or say what to change. Then **stop**: the turn ends with the report. Do not
start the next phase in the same turn, even if it seems obvious.

## Problems in other statamic-kit skills

When a `blueprints`, `templates`, `template-review` or `setup` instruction
is wrong, has a gap, or writes something broken, write it in
`docs/conversion/kit-issues.md` (template in **Conversion documents**),
work around it within this conversion, and mention it at the next
checkpoint. Never edit another skill or the plugin itself.

## Blocks across sites

Every site gets its own blocks. When the user asks which blocks keep coming
back across their sites, take the parent folder they name (or the current
site's parent), read every `*/docs/conversion/blocks/*.md` below it and
group the blocks by what they are and their fields. Report; change nothing.

## Out of scope

Pages other than the homepage and detail pages of list items; working
functionality (search, checkers, maps, logins, forms that post somewhere
new); real images unless asked; copying paid font files; a block library
shared across sites; a new site (`setup`). Changing a single block, field
or template outside a conversion is the `blueprints` or `templates` skill.

<!-- BEGIN INLINED REFERENCES: generated by scripts/inline-references.py, edit references/ instead -->

## Inlined references

<!-- source: skills/blueprints/references/project-detection.md -->
### Project detection

Establish all of the following before planning. Report anything uncertain
instead of guessing.

#### 1. Statamic version

- Read `composer.lock` → package `statamic/cms` → `version`.
- No lock file: read `composer.json` → `require["statamic/cms"]` and state that
  the constraint is used, not the installed version.
- Neither mentions `statamic/cms`: this may not be a Statamic project — ask.

#### 2. Storage driver (stop condition)

- `statamic/eloquent-driver` installed (lock or `composer.json`) **and**
  `config/statamic/eloquent-driver.php` sets `'driver' => 'eloquent'` under
  `blueprints`, `fieldsets`, `collections` or `taxonomies` → that structure lives
  in the database. Stop (see SKILL.md step 1); write nothing at all.
- Driver installed but only `entries`/`terms`/other content types on `eloquent`
  → blueprints are still files. Continue, and mention it in the plan.

#### 3. Paths

| What | Default location |
|---|---|
| Collection blueprints | `resources/blueprints/collections/<collection>/<blueprint>.yaml` |
| Taxonomy (term) blueprints | `resources/blueprints/taxonomies/<taxonomy>/<blueprint>.yaml` |
| Globals / forms / assets / user blueprints | `resources/blueprints/globals/`, `forms/`, `assets/`, `user.yaml` |
| Fieldsets | `resources/fieldsets/<handle>.yaml` |
| Collection config | `content/collections/<handle>.yaml` |
| Taxonomy config | `content/taxonomies/<handle>.yaml` |
| Navigation config / tree / blueprint | `content/navigation/<handle>.yaml` / `content/trees/navigation/<handle>.yaml` / `resources/blueprints/navigation/<handle>.yaml` (see **Navigation**) |
| Form config / blueprint | `resources/forms/<handle>.yaml` / `resources/blueprints/forms/<handle>.yaml` (forms skill) |
| Asset container config / blueprint | `content/assets/<handle>.yaml` / `resources/blueprints/assets/<handle>.yaml`; its disk in `config/filesystems.php` |
| Global set config / values | `content/globals/<handle>.yaml` / `content/globals/<site>/<handle>.yaml` (see **Globals**) |

These are only defaults. **Always** check the config, even when the default
directories exist (a fresh install leaves `resources/blueprints/user.yaml` and
`default.yaml` behind after the paths are moved):

| Config | Key | Moves |
|---|---|---|
| `config/statamic/system.php` | `blueprints_path` (string, or per-type array like `['default' => …, 'forms' => …]`) | Blueprints |
| `config/statamic/system.php` | `fieldsets_path` | Fieldsets |
| `config/statamic/stache.php` | `stores.collections.directory` | Collection configs (entries live under `stores.entries.directory`) |
| `config/statamic/stache.php` | `stores.taxonomies.directory` | Taxonomy configs |
| `config/statamic/stache.php` | `stores.navigation.directory`, `stores.nav-trees.directory` | Navigation configs and trees |
| `config/statamic/forms.php` | `forms` | Form configs |
| `config/statamic/stache.php` | `stores.asset-containers.directory` | Asset container configs |
| `config/statamic/stache.php` | `stores.globals.directory`, `stores.global-variables.directory` | Global set configs and values |

Resolve `base_path(...)` / `resource_path(...)` to project-relative paths and use
those for every read and write. Mention moved paths in the plan.
- A collection uses a taxonomy via `taxonomies: [<handle>]` in its collection
  config; entries link terms with a `terms` field.

#### 4. Page builders

- Grep blueprints and fieldsets for `type: replicator` and `type: bard` fields
  that have `sets:`.
- Record for each: file, field handle, tab, **inline** (in a blueprint) or
  **fieldset** (pulled into blueprints with `- import: <fieldset>`), the set
  groups (`sets: <group>: { display, sets: … }`) and the sets in each.
- More than one candidate → stop and ask (SKILL.md step 2).

#### 5. Template dispatch

Find where the builder field is rendered, to learn the template language and the
path a new partial needs:

- **Antlers:** `{{ <field> }} … {{ partial src="<dir>/{type}" }} … {{ /<field> }}`
  → partials at `resources/views/<dir>/<set>.antlers.html`.
- **Blade:** a loop over the field rendering
  `<x-dynamic-component :component="'<prefix>.'.$block['type']" …>`
  → anonymous components at `resources/views/components/<prefix>/<set>.blade.php`
  (dots in the prefix are directories).
- Anything else (`@include("blocks.{$type}")`, a custom tag, a view composer):
  describe it in the plan and follow it, or ask if unclear.

The template language is that of the dispatching template and the sibling
partials, not a guess from the file tree.

#### 6. Conventions

- **CP label language:** read existing `display:` values. New labels use that
  language **regardless of the language of the user's request**.
- **Handles:** match existing style (Statamic's norm is snake_case).
- **Set metadata:** add `icon:` / `instructions:` only if sibling sets have them.
- **Ordering:** obey rules stated in YAML comments (e.g. "keep sets alphabetical");
  otherwise append at the end of the group.

#### 7. Edition (Core or Pro)

Some features only work on **Statamic Pro**. Determine the edition:

- `config/statamic/editions.php` → `'pro'`. A literal `true` / `false` is
  the answer. `env('STATAMIC_PRO_ENABLED', <default>)` → the value of
  `STATAMIC_PRO_ENABLED` in `.env`, or the default when `.env` does not set
  it.
- No `editions.php` → the edition is **unknown**; do not warn about it.

Pro-only on **Core** (the free edition):

| Feature | Core limit |
|---|---|
| User roles and permissions (and the groups that grant roles) | Not enforced |
| Forms | One form |
| Multisite (more than one site in `resources/sites.yaml`) | One site |
| Revisions, REST API, GraphQL, Git automation | Not available |
| Control Panel users | One admin account |

**Core stop.** When the edition is Core and the request needs a Pro-only
feature (a role or group, a second form, a new site), say so in the plan:
the site runs Core, what the limit is, and how to lift it — `php please
pro:enable` (or `'pro' => true` / `STATAMIC_PRO_ENABLED=true`), free in
development, with a license for production. Then **ask how to proceed and
change no files** until answered, even when the plan was pre-approved; for a
form, offer extending the existing form as the alternative. Never enable Pro
yourself. **Replacing** the only form is not a second form: when the
request (or an approved plan) deletes the existing form and creates the new
one, the site stays at one form, so there is no stop: delete the old form's
config and blueprint and create the new one in the same run. A Core site that already uses a Pro feature (two forms, several
sites): mention it in the plan and continue.

<!-- source: skills/convert/references/conversion.md -->
### Conversion rules

The rules `convert` applies to recognise, map, build, compare and tweak. Each
rule is checkable: a reviewer can look at the documents in `docs/conversion/`
and see whether it was followed. Where a rule asks for a note, the note goes
in the document named in **Conversion documents**.

#### Fetching

- Look at the **rendered** page, never the raw source alone: many stacks
  (WordPress builders, Wix, Livewire, React) put little of what a visitor
  sees in the HTML. Use headless Playwright at **1440 px** (desktop) and
  **390 px** (mobile) wide.
- Collect per width: screenshots of the whole page, one per viewport
  height while scrolling (never one full-page image cut into pieces), the
  top-level structure (`header`, `main` and its direct children, `section`,
  `footer`), headings in order with their level, and computed styles of the
  main elements
  (background colour per section, text colour, font family, size, weight
  and line height of body text and each heading level, button colours,
  radii, shadows, the content container's max width, vertical gaps between
  sections). Measure with `getComputedStyle` and `getBoundingClientRect`;
  do not guess from class names.
- Read the raw HTML as well, for what rendering hides: font sources
  (`fonts.googleapis.com`, `use.typekit.net`, `@font-face` URLs), link
  targets, list URLs, inline SVG sizes, `<script>` handlers.
- Without Playwright, work from the HTML and CSS only and say so in
  `analysis.md`: colours and fonts come from the CSS, and the rendered gaps,
  backgrounds and wrapping are not verified.

#### Header and footer

- Split them off first. They are not page-builder blocks.
- Header menu → a Statamic navigation (the kit's `main`). Logo, wordmark and
  header buttons → globals (the kit's `brand`).
- Footer menu → its own navigation (`footer`), never the main one. Address,
  phone, e-mail, opening hours → `brand` (or a new global when there is a lot
  of it); social profiles → `social`.
- Cookie banners, chat widgets, newsletter popups, consent dialogs and
  tracking pixels → left out, each listed under left-out parts.

#### Cutting the page into blocks

Combine these signals; none decides alone:

1. **Page structure**: `<section>` elements and the top-level containers in
   `<main>`.
2. **Content structure**: a new `<h2>` almost always starts a block.
3. **What you see**: a change of background colour, or a large vertical gap,
   measured in the rendered layout (not read from the source).
4. **Repetition**: a thing repeated three or more times is a set of items
   inside one block, not three blocks.

When the signals disagree (two `<section>`s with one background and no gap,
one `<section>` holding two `<h2>`s), pick one cut and write the conflict
down as a doubt.

**Block size.** One block is what an editor would want to move or remove on
its own. A hero with a row of steps directly under it is two blocks, even on
the same background. A heading with its own intro paragraph stays in the
block it introduces.

#### Kind of each part

Every part between header and footer gets exactly one kind:

- **Fixed block** → a page-builder set with fields; the content goes into
  the home page.
- **List from a source** → a collection holding only the items shown on the
  homepage as entries, plus a block that shows the latest of them. Signs of
  a source: each item links to its own detail URL under a shared path
  (`/news/…`), a "more" / "all" link to an overview, dates or authors per
  item. A repeated row without those signs (a static logo row, a row of USPs,
  team photos without links) is a fixed block with a repeating field, not a
  collection.
- **Functionality** (a search, a checker, a calculator, an interactive map,
  a login, a booking widget, a filter that works) → rebuilt to look the same
  without working, and marked exactly **"not converted: functionality"**
  with one line on what no longer works.

#### Same-block rule

Reuse within a site is mandatory: no two near-identical blocks.

- Same structure, different content → **one block**.
- Same structure with small visual differences (background colour, image
  left or right, 3 or 4 columns, a list source) → **one block with an option
  field** per difference (a `button_group` or `select`).
- Separate blocks only when the difference does not fit in one or two
  options.
- Every merge is written down: which source sections, what they share, which
  option fields carry the difference.

Example: two sections "Latest articles" and "Customer stories", each a
heading, three cards with image and title and a "see all" link, one on white
and one on a light background, are one `collection_teaser` block with a
`source` field choosing the collection and a `background` field.

#### Taxonomies

Only with evidence on the source page:

- labels or badges on cards;
- a fixed title prefix used for several items ("Training: …",
  "Webinar | …");
- filter buttons or tabs above a list;
- URLs like `/news/category/training` or `?topic=`.

Create only the terms actually seen, and write the evidence down per
taxonomy. A taxonomy without such evidence is at most a tweak proposal. A
title prefix that becomes a term stays in the entry title as the source
shows it (the text does not change).

#### Theme

- Extract colours, fonts, font sizes, radii, shadows and the content width
  from the rendered page into the Tailwind 4 `@theme` block in
  `resources/css/site.css`.
- Use the kit's **semantic token names** and replace their values (`brand`,
  `brand-dark`, `accent`, `accent-dark`, `accent-ink`, `deep`, `surface`,
  `line`, `ink`, `mute`, `--font-sans`, `--font-display`, `--font-mono`,
  `--text-display`, `--text-section`). Add a token only for a role the kit
  has no name for (for example `--radius-card`, `--shadow-card`,
  `--container-content`), named for its role, never for its value
  (`--color-gold` is wrong, `--color-accent` is right).
- Hex values as the source has them, in lower case.
- Blocks use theme tokens only: no hex values, pixel font sizes or arbitrary
  values (`bg-[#1f4d3a]`) in partials.
- The theme keeps growing: a discrepancy found later (phase 3 or 4) is fixed
  in the theme, not patched per block.
- `accent-ink` must reach 4.5:1 contrast on white; derive it from the accent
  when the source has no such colour.
- The kit's sample theme values are overwritten; the kit's component classes
  (`.btn`, `.on-dark`, `.eyebrow`, …) are restyled or left unused, not
  deleted.

#### Fonts

- **Free fonts** (Google Fonts, Fontsource, SIL OFL): taken over, self-hosted
  through an `@fontsource-variable/*` package (or `@fontsource/*` when no
  variable build exists), imported at the top of `site.css` and set in the
  `--font-*` token. No Google Fonts CDN link.
- **Paid fonts** (Adobe Fonts / Typekit, `use.typekit.net`, foundry
  licences, MyFonts, Monotype): never copy the font file or keep the
  font URL. Replace with the closest free font (same classification, similar
  width and x-height) and note: "font X replaced by Y, discuss the licence
  with the client".
- Recognise a font by its family name in the CSS and its source URL, not by
  the screenshot.

#### Mapping blocks to sets

- For each block, first check the kit's existing sets (the clean install's
  `page_builder` sets: `hero`, `page_header`, `rich_text`, `columns`,
  `highlights`, `directory`, `people`, `image_band`, `video`, `cta_panels`,
  `form`, and anything the site added). Reuse one when its fields cover the
  block, with at most a field or an option added; say "existing, adapted"
  and what changes.
- Otherwise a new set, with a snake_case handle named for what the block is
  (`logo_row`, `collection_teaser`), never for the client or a page.
- Each list → a collection named as the source names it (its URL segment or
  heading, in the site's language), its entry blueprint, and its taxonomy if
  there is evidence.
- The clean install's sample home content is replaced. Sample sets the page
  does not use stay available; they are not deleted.
- A **form** on the source (newsletter, contact) → the kit's `form` set plus
  a Statamic form named after it (`nieuwsbrief`), with the source's fields,
  labels and button text. On **Core** (one form): when the only form is the
  setup's sample `contact`, the mapping **replaces** it — delete `contact`
  and create the source's form, so the site keeps one form — and
  `mapping.md` says so. When the site already has a form of its own, that
  is the Core stop: ask at checkpoint 2 (extend that form, or enable Pro).

#### Building

- Real text only, copied exactly from the source (spelling, capitals,
  punctuation). No lorem ipsum, no rewriting, no translation.
- Images: placeholders. Use the kit's `placeholder-wide.png` (landscape) and
  `placeholder-portrait.png` (portrait) from the `assets` container; the
  user asks for real images later if they matter.
- A logo that is an image becomes the `brand` wordmark text, or a
  placeholder, until real images are asked for.
- Inline SVG larger than an icon (over about 2 KB, or anything with more than
  a handful of `<path>`s: maps, illustrations, backgrounds) becomes its own
  file in `public/assets/` (in the `assets` container), referenced from an
  assets field or an `<img>`. Never paste it into a partial or into content.
  Small icons may stay inline. The file's root `<svg>` must have a
  `viewBox`, or an `<img>` cannot scale it: when the source has only
  `width` and `height`, add `viewBox="0 0 <width> <height>"`, and check it
  is still there after any optimisation (svgo's `removeViewBox` drops it).
- Functionality blocks render their static look only; no copied `<script>`.

#### Comparing

- Per block, original next to rebuild, at 1440 px and 390 px, on:
  **layout** (order, columns, alignment, what stacks on mobile),
  **colours** (backgrounds, text, buttons), **typography** (family, size,
  weight, line height, wrapping of headings), **proportions** (widths,
  heights, gaps, image ratios). Not pixels.
- Fix a deviation in the theme first, then in the block's partial.
- Every deviation not fixed is written under unresolved deviations in
  `analysis.md`, per block.
- When the rebuild cannot be served (no `vendor/` or `node_modules/`, PHP or
  the build fails, no browser), compare what can be compared without
  rendering: the partials and theme tokens against the measurements of the
  original (structure, order, colours, fonts, sizes, columns). Write
  "rebuild not rendered: <reason>" in `analysis.md` and in the checkpoint
  report. Never report an unrendered comparison as visual.

#### Tweak boundary

**Allowed** (applied without asking, one commit each):

- **Accessibility**: contrast below 4.5:1 (via the theme), heading order,
  visible focus states, alt attributes from the asset, link names (only wired
  from text that already exists, e.g. `aria-labelledby` to an existing
  heading), `lang`.
- **Mobile**: overflow, tap targets under 44 px, text that is too small,
  stacking that breaks.
- **Consistency**: spacing and sizes that are nearly equal, made equal via
  the theme.
- **Interaction**: missing hover and focus states, smooth transitions,
  `prefers-reduced-motion`.
- **Speed**: making heavy things light (an oversized SVG, image sizes through
  Glide, lazy loading below the fold, fewer font weights).

**Not allowed** (only written down as proposals):

- changing block order or a block's layout;
- changing brand colours (the extracted `brand`, `accent`, `deep`, `surface`
  values) or the character of the typography (family, weight scale);
- rewriting, shortening, translating or removing text or content — any
  string a visitor or a screen reader gets (labels such as "Skip to
  content", button texts, alt texts) counts as text: wiring an alt field
  that already exists into a template is a tweak, writing new alt texts or
  translating labels is a proposal;
- new structure: taxonomies, collections, fields or pages without evidence.

A tweak that would need a "not allowed" change to work (a contrast fix that
needs a different brand colour) becomes a proposal. Proposals are possible
sales material: write each with what, why and the expected gain.

<!-- source: skills/convert/references/documents.md -->
### Conversion documents

Every conversion writes the same files at the same paths in the site repo,
in `docs/conversion/`, so a reviewer always knows where to look and a later
scan across sites can compare them. Write them in the **language of the
conversation** (a Dutch request gets Dutch documents, headings included);
the templates below are in English. Keep the sections, their order and the
table columns; leave a section in with "none" (or "not yet applicable")
rather than dropping it.

Headings and labels for a Dutch conversation:

| English | Dutch |
|---|---|
| Conversion progress | Voortgang conversie |
| Source | Bron |
| Phase 1: fetch and analyse / 2: map and theme / 3: build and compare / 4: tweaks | Fase 1: ophalen en analyseren / 2: indelen en thema / 3: bouwen en vergelijken / 4: verbeteringen |
| Next step | Volgende stap |
| Homepage analysis | Analyse homepage |
| Header and footer · Part · Content · Destination | Header en footer · Onderdeel · Inhoud · Bestemming |
| Blocks · Source section · Kind · Notes | Blokken · Bronsectie · Soort · Toelichting |
| fixed block · list from a source · functionality | vast blok · lijst uit een bron · functionaliteit |
| Merges · Taxonomy · Left out · Doubts · Unresolved deviations | Samenvoegingen · Taxonomie · Weggelaten · Twijfels · Niet opgeloste afwijkingen |
| not converted: functionality | niet omgezet: functionaliteit |
| Mapping and theme · Set · Reuse · Lists · Collection · Items | Indeling en thema · Set · Hergebruik · Lijsten · Collectie · Items |
| Theme tokens · Token · Value · Use · Fonts | Thematokens · Token · Waarde · Gebruik · Lettertypen |
| What · Source sections · Fields · Options · Particulars | Wat · Bronsecties · Velden · Opties · Bijzonderheden |
| Tweaks · Applied · Why · Where · Commit · Proposals | Verbeteringen · Toegepast · Waarom · Waar · Commit · Voorstellen |
| Kit issues · Skill · Problem · Workaround | Kitproblemen · Skill · Probleem · Omweg |

#### `progress.md`

Written in phase 1, updated at the end of every phase, committed with it.
Tick the phase as the last edit before its commit, so the tick lands in
the same commit as the phase's work. If that commit fails, untick it again
and mark the line "(done, not committed)"; a phase is only ticked when its
commit exists. Resume from the first unticked phase.

```markdown
# Conversion progress

Source: `<url or path as the user gave it>`

- [x] Phase 1: fetch and analyse (checkpoint 1)
- [ ] Phase 2: map and theme (checkpoint 2)
- [ ] Phase 3: build and compare (checkpoint 3)
- [ ] Phase 4: tweaks (checkpoint 4)

Next step: waiting for approval of the analysis, then phase 2.
```

#### `analysis.md`

Written in phase 1; phase 3 fills **Unresolved deviations**.

```markdown
# Homepage analysis

Source: `<url or path>`, viewed with headless Playwright at 1440 and 390 px wide.
<!-- Without Playwright instead: "read from the HTML and CSS only; Playwright
was not available (<reason>), so rendered colours, gaps and wrapping are not
verified." -->

## Header and footer

| Part | Content | Destination |
|---|---|---|
| Header: logo | "<wordmark or alt>" | global |
| Header: menu | <links in order> | main navigation |
| Header: button | "<label>" (`<url>`) | global |
| Footer: menu | <links in order> | own footer navigation |
| Footer: address | <address> | global |
| Footer: social | <profiles> | global |

## Blocks

| # | Source section | Kind | Notes |
|---|---|---|---|
| 1 | `<selector>` ("<h2 or label>") | fixed block | <what it holds, background> |
| 2 | `<selector>` ("<h2>") | list from a source | <n cards, "all" link (`<url>`)> |
| 3 | `<selector>` ("<h2>") | functionality | <what it does> |

## Merges

- Sections <a> and <b> become one block (`<handle>`): <shared structure>.
  Difference: <what differs>; carried by <option fields>.
- <Sections kept apart on purpose, and why (block size).>

## Taxonomy

Evidence: <labels / title prefix / filters / URLs, with counts>. Terms:
<terms seen>. <Lists without evidence: no taxonomy.>

## Left out

- <Cookie banner, chat widget, popup… with selector.>
- Not converted: functionality. <What no longer works, per block.>

## Doubts

- <Signals that disagreed, and the choice made.>

## Unresolved deviations

Not yet applicable (phase 3).
<!-- Phase 3: "Compared at desktop (1440px) and mobile (390px). What remains:"
then one bullet per block; or "Rebuild not rendered: <reason>. Compared the
templates and theme with the measurements of the original:" then the
bullets. -->
```

#### `mapping.md`

Written in phase 2.

```markdown
# Mapping and theme

## Blocks

| Source section | Set | Reuse |
|---|---|---|
| <name> | `<handle>` | existing kit block, <what is adapted> |
| <name> | `<handle>` | new |
| <name> | `<handle>` | same block as <name>, <option value> |

<Sample sets of the kit that the page does not use stay available.>

## Lists

| List | Collection | Taxonomy | Items |
|---|---|---|---|
| <name> | `<handle>` | `<handle>` (<terms>) or none | <n> |

## Header and footer

| Part | Destination |
|---|---|
| Header menu | navigation `main` |
| Logo, header button | global `brand` (`<fields>`) |
| Footer menu | navigation `footer` |
| Address | global `brand` (`<field>`) |
| Social profiles | global `social` |

## Theme tokens

| Token | Value | Use |
|---|---|---|
| `--color-brand` | `#xxxxxx` | <use> |
| `--font-sans` | <family> | body text |
| `--font-display` | <family> | headings |

<Content width, radii, shadows.>

## Fonts

- <Free font> (<source>, free): taken over, self-hosted via `@fontsource-variable/<name>`.
- <Paid font> (<source>, paid) replaced by <free font> (<licence>): discuss
  the licence with the client. The font file was not copied.
```

#### `blocks/<handle>.md`

One file per block (per set, so a merged block has one file), written in
phase 2. The file name is the set handle.

```markdown
# <handle>

**What:** <one sentence: what the block is>.
**Source sections:** `<selector>` ("<h2>")[, `<selector>` ("<h2>")]
**Reuse:** existing kit block `<handle>`, <adapted how> | new
**Fields:** `<field>`, `<field>` (`<sub-field>`, …)
**Options:** `<field>` (`<value>`, `<value>`) | none
**Particulars:** <merges and why, mobile behaviour, functionality not converted, SVG as file…>
```

#### `tweaks.md`

Written in phase 4. Each applied tweak is added in the same commit as the
change itself, so the commit is named by its message.

```markdown
# Tweaks

## Applied

| What | Why | Where | Commit |
|---|---|---|---|
| <change> | <accessibility / mobile / consistency / interaction / speed: reason> | `<file>` | `convert: tweak — <what>` |

## Proposals

Outside the tweak boundary; not applied.

- **<proposal>**: <why, expected gain>.
```

#### `kit-issues.md`

Created only when an issue is found; mentioned at the next checkpoint.

```markdown
# Kit issues

| Phase | Skill | Problem | Workaround |
|---|---|---|---|
| <n> | `<skill>` | <wrong instruction, gap or bug in what it wrote> | <what convert did instead> |
```

<!-- END INLINED REFERENCES -->
