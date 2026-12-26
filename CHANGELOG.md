# Changelog

Releases ship when `version` in `.claude-plugin/plugin.json` changes.

## 0.10.2 — 2026-12-26

- `identify`: pages wrapped in single-child containers (`#app`, `.page`, a
  framework root) are cut into blocks correctly: the skill descends through
  wrappers with one visible child (fixed elements such as a cookie dialog
  do not count) and inside any child that still holds several `h2`s, with
  a ready-made Playwright snippet.

## 0.10.1 — 2026-12-26

- `identify`: block crops hide fixed and sticky elements (a fixed header
  no longer lands on top of a crop); interactive states start from a
  reload with every rest value read first and focus last, so an earlier
  hover or focus no longer leaks into the rest colours; text colours are
  read from the element that holds the text (a `<span>` inside a link),
  not the outer link.

## 0.10.0 — 2026-12-26

- New skill `identify`: give it one page URL (or local HTML file), social
  profile or folder of images and get one HTML report with a readable page
  and an embedded JSON (`<script type="application/json"
  id="site-identity">`, schema 0.1). For a page: primary, secondary and
  tertiary colours plus neutrals with contrast, hover / active / focus
  states, fonts (paid ones with a free alternative), radii, shadows,
  widths, header, footer and every block with its kind, fields and real
  text. For imagery: a curated palette with provenance and caveats, from a
  bundled `colors.py` (CIELAB clustering). Social profiles open in a visible
  window you log in to yourself. The report is published as a private
  Claude artifact, or written to `./site-identity-<name>/` without the
  connector. Before publishing, a bundled `check-report.py` checks that the
  page and its JSON agree and that no local paths are in it. Needs no
  Statamic site.

## 0.9.2 — 2026-12-25

- `setup`: new sites run Statamic Pro (`STATAMIC_PRO_ENABLED=true` in `.env`
  and `.env.example`), so several forms, roles and multisite work from the
  start. The plan and the generated `CLAUDE.md` say a production site needs
  a Pro license.
- `convert`: a form on the source is added next to the existing forms; the
  sample `contact` form stays. The Core replacement route is gone; a site
  that still runs Core gets the Core stop at checkpoint 2.

## 0.9.1 — 2026-12-25

- `setup`: the plan includes the site's language (from the request: a Dutch
  request gets `nl_NL`), and the scaffolder takes `--locale`. It writes
  `resources/sites.yaml` and `APP_LOCALE`, so `<html lang>` is right from
  the start instead of `en`. Interface strings in the stub templates (form
  errors, the submit button, "Skip to content", the 404 page, aria labels)
  go through `{{ trans }}`; a Dutch site gets `lang/nl.json` with their
  translations. The generated `CLAUDE.md` explains the convention.
- `forms` and project detection: replacing the only form on Core (delete
  it, create the new one) is no longer treated as a second form.
- `convert`: a form on the source maps to the `form` set plus a Statamic
  form built by the `forms` skill. On Core it replaces the setup's sample
  `contact` form. Phase 3 runs the template review only after the content
  is written, in the foreground. An SVG pulled out into a file keeps (or
  gets) a `viewBox`, also after svgo. Screenshots are taken per viewport
  while scrolling instead of one full-page image, which was either scaled
  down too far to judge or cut up into wrong crops.

## 0.9.0 — 2026-12-25

- New skill `convert`: rebuilds the homepage of an existing website (a URL or
  a local HTML file) on a clean `setup` site. Header and footer become
  navigations and globals, the rest reusable page-builder blocks with the
  real text, colours and fonts into the theme. It runs in four phases (fetch and
  analyse, map and theme, build and compare, tweaks), stops after each for
  review, documents its choices in `docs/conversion/` and commits per phase
  and per tweak. When git has no identity it commits with a one-off
  `git -c user.name=… -c user.email=…` and never changes the git config.
  The README lists what it fetches and runs.

## 0.8.1 — 2026-12-23

- `setup`: the scaffolded home page now shows one sample of every
  page-builder block (hero, page header, highlights, rich text, two columns,
  image band, directory, people, video, form, CTA panels), with copy that
  explains each block, so a new site shows what it can do from the first
  load. Two placeholder images in the theme's colours ship in
  `public/assets` for the hero, image band and people blocks. The `form`
  block's section gets the form handle as its id, so `#contact` links jump
  to the contact form. The generated `CLAUDE.md` says the home page is a
  showcase to trim.

## 0.8.0 — 2026-12-23

- `setup`: new default frontend for scaffolded sites, "terminal, but tidy".
  A dark base with one lime accent, light sections for reading, Schibsted
  Grotesk and JetBrains Mono self-hosted through `@fontsource-variable`
  (bundled by Vite, no CDN), mono labels (`// label`) and bracketed buttons.
  The main menu moves from the left rail to a fixed top header that slides
  away while scrolling down and returns on scroll up (never while the mobile
  menu is open or focus is inside it), with a dropdown for child items. New
  footer with the wordmark, the top level of the menu and the social
  profiles. All eleven page-builder blocks, the 404 page and the default
  template are restyled; blueprints, globals and the navigation are
  unchanged. The `sidebar` partial is replaced by `header`, `footer` and a
  shared `social` partial, and the generated `CLAUDE.md` documents the new
  tokens and components.

## 0.7.5 — 2026-12-23

- `setup`: the scaffolder works again with the current Statamic skeleton,
  which ships Vite+ (`vite` aliased to vite-plus-core and pinned in
  `overrides`). It no longer installs `vite@^8` on top of that (npm failed
  with EOVERRIDE), keeps the skeleton's own `vite.config.ts` instead of
  adding a second config beside it, and no longer hides npm's error output.

## 0.7.4 — 2026-12-01

- README: an FAQ section answering the questions people ask AI assistants
  about Statamic development (Claude Code with Statamic, Antlers and Blade,
  Statamic versions, Core and Pro, approval, privacy, cost), and the intro
  now says what the kit is in one sentence.

## 0.7.3 — 2026-12-01

- `plugin.json`: more keywords (`claude-code-plugin`, `agent-skills`,
  `ai-development`, `page-builder`, `statamic-6`).

## 0.7.2 — 2026-12-01

- README: badges for version, license, Claude Code plugin and Statamic 6.

## 0.7.1 — 2026-12-01

- README rewritten: shorter opening with the key points first, usage
  examples, a compact skills table, Statamic 6 stated as the tested
  version, and "What it runs and what it accesses" moved into a collapsible
  section (content unchanged).
- `plugin.json`: more keywords (`blade`, `forms`, `templates`,
  `static-caching`, `claude-code`).

## 0.7.0 — 2026-11-28

- New skill `extend`: writes custom tags, modifiers, query scopes and
  Control Panel filters, computed values and listeners on Statamic events in
  an existing site, following the site's own PHP conventions and test style
  (Pest or PHPUnit, only when the site has a suite). Uses `php please
  make:*` when PHP and `vendor/` are available, relies on Statamic's
  auto-registration and Laravel's listener discovery, and shows the usage in
  the site's Antlers or Blade templates. Same plan-and-approve flow. It runs
  generators, `php -l` and the new test, so the README's "What it runs and
  what it accesses" section now lists it.
- New skill `caching`: sets up and fixes caching on an existing site —
  static caching (half or full measure, the rewrite block for Nginx, Apache
  or IIS, exclusions, query strings, invalidation rules), `nocache` regions
  in Antlers and Blade with the full-measure caveats, the `cache` tag, and
  the Stache watcher. For "my change does not show up" it names the cause
  (static cache, Stache, Glide, view or config cache) before changing
  anything. Edits only cache config and `.env`, and wraps existing template
  regions in `nocache` when the approved plan says so. It can run cache
  commands (`static:clear`, `stache:refresh`, …) after approval, so the
  README's "What it runs and what it accesses" section now lists them.
- `template-reviewer`: no longer suggests a Markdown modifier on a
  `markdown` field output with `{!! !!}` in Blade; Markdown fields and Bard
  without sets are already HTML. Only a `textarea` needs converting.
- `blueprints`: Blade set partials output Bard with `{!! !!}` whether or not
  `save_html` is on (the old wording said only with `save_html`).
- `templates`: loop and tag variables (`first`, `count`, `no_results`, Blade
  `$loop`) count as valid template variables, next to blueprint fields and
  system variables.

## 0.6.0 — 2026-11-18

- New skill `setup`: creates a new Statamic 6 site with Antlers, Tailwind 4 +
  Vite, a page-builder skeleton, globals, a main navigation, a contact form,
  a super user and a first commit. Runs on MageBox when installed, otherwise
  on `php artisan serve`. Asks for the plan and the super user's
  credentials before it runs anything. It runs Composer and npm, so the
  README's "What it runs and what it accesses" section now lists it.
- `setup` installs fixed major versions (Statamic `^6.0`, Tailwind 4, Vite 8,
  `laravel-vite-plugin` 3), so a new major release cannot break the stubs.
- The README says which platforms are supported (macOS; the mods stay silent
  on native Windows, and `setup` needs WSL there).
- Skills: removed rules that appeared twice within one skill (moved paths for
  globals, navigations and forms; the fieldset-builder, closest-sibling and
  existing-handle rules in project detection). Nothing was dropped that is
  not stated elsewhere in the same skill.
- Mods: shared helpers moved to `mods/lib/statamic.ts`; no change in
  behaviour.

## 0.5.0 — 2026-11-14

- A plugin icon (1254 × 1254 PNG) in the plugin manifest folder, for the
  listing in plugin directories. No change to what the plugin does.

## 0.4.5 — 2026-11-14

- README: a note that this is an independent plugin, not affiliated with
  Statamic, that it is built for Claude Code in a local project, and a new
  "What it runs and what it accesses" section: no network access, no stored
  data, mods only read, and the one local `php` process `yaml-check` starts.
  No change to what the plugin does.

## 0.4.4 — 2026-11-14

- The public repo now holds only the files that ship: the manifest, hooks,
  mods, skills, agent, README, CHANGELOG and LICENSE. Evals, design docs,
  tests and development scripts are no longer published. No change to what
  the plugin does.

## 0.4.3 — 2026-11-13

- Development: `tsconfig.json` allows `.ts` import paths (which the hooks
  engine requires), so a strict `tsc` check of the mods, hooks and tests
  passes. No change to what ships.

## 0.4.2 — 2026-11-13

- Development: a root `tsconfig.json` that extends the generated plugin types,
  so editors resolve the `claude-code` imports in the mods; local Claude Code
  settings are ignored by git. No change to what ships.

## 0.4.1 — 2026-11-13

- README: new "What you can do" overview, components split into skills,
  agents and mods, and descriptions checked against what the plugin does.

## 0.4.0 — 2026-11-13

- Edition check: project detection reads `config/statamic/editions.php`
  (and `STATAMIC_PRO_ENABLED` in `.env`). On Statamic Core, `users` stops
  before writing roles or groups and `forms` stops before a second form; both
  explain how to enable Pro and ask how to proceed.
- `forms`: file uploads. Picks `files` (email-only, deleted after sending) or
  `assets` (kept in a container), limits size with `max_filesize` (in KB)
  rather than `max:` (which counts files), sets `attachments: true`, and adds
  `enctype="multipart/form-data"` to hand-written forms.
- `forms`: email templates. View names in dot notation, the variables a
  view gets, Markdown mails in Blade with nothing indented, and the reserved
  `message` handle (shown through `fields` instead).
- `forms`: submitting without a page reload — plain `fetch` (the form's
  `FormData` to its action, the `X-Requested-With` header, field errors from
  the 400 response's `error` object) or live validation with Precognition
  through `js="alpine_precognition"`, including the Alpine plugin. The skill
  now also triggers on uploads, email templates, AJAX and live validation.
- `forms`: captchas through the `aryehraber/statamic-captcha` addon, never
  hand-written verification or a new `config/services.php`. New forms are
  added to the addon's `forms` list; keys come from `.env` and are never
  invented.
- `yaml-check` mod: flags `max:`/`min:` above 20 on `assets`/`files` fields,
  where they count files rather than limit size.
- `paired-files` mod: flags a new form that the Captcha addon's `forms`
  list in `config/captcha.php` leaves out.
- New `template-check` mod: flags a hand-written `<form>` with a file input
  but no `enctype="multipart/form-data"`, indented Markdown inside
  `<x-mail::message>`, and `message` output in a form's email view.

## 0.3.0 — 2026-10-28

- New `templates` skill: collection overview pages with pagination, detail
  pages, taxonomy term pages, navigation with dropdowns, breadcrumbs, a
  responsive image partial, a search page, a 404 page, SEO meta tags, an XML
  sitemap and a language switcher — built on the site's own layout and
  partials, and wired to existing collections. Leaves meta and sitemaps to an
  installed SEO addon.
- `template-reviewer` now also reviews page templates, and runs after
  `templates` writes one.

## 0.2.0 — 2026-10-26

- New mods: `yaml-check` (parses Statamic YAML with the site's own parser
  after each write and reports parse errors and duplicate handles) and
  `paired-files` (a set without a partial, a partial without a set, a form
  config without its blueprint).
- Fixes from the first real-site QA round (Antlers, flat file): all
  `blueprints` references are inlined, so no plugin file needs a permission
  prompt; the reviewer always opens the dispatcher and layout, and rates
  echoed old input in an Antlers form as should-fix; `forms` reviews the
  site's generic form template when a new form is rendered by it.

## 0.1.0 — 2026-10-25

- Skills `blueprints` (blueprints, fieldsets, collections, taxonomies, global
  sets, navigations, asset containers, the user blueprint, page-builder
  blocks), `forms`, `users` (roles and groups) and `template-review`.
- Agent `template-reviewer`: read-only review of set and form templates.
- Every writing skill presents a plan and waits for approval; sites that
  keep structure in the database (Eloquent driver) are detected and not
  edited.
