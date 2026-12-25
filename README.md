# Statamic Kit

[![Version](https://img.shields.io/github/v/tag/mjderoode/statamic-kit?label=version)](CHANGELOG.md)
[![License: MIT](https://img.shields.io/github/license/mjderoode/statamic-kit)](LICENSE)
[![Claude Code plugin](https://img.shields.io/badge/Claude%20Code-plugin-D97757)](https://code.claude.com)
[![Statamic 6](https://img.shields.io/badge/Statamic-6-FF269E)](https://statamic.com)

**A Statamic development toolkit for Claude Code.**

Statamic Kit is a free, open-source Claude Code plugin for AI-assisted
Statamic development. Build, extend and maintain Statamic sites with Claude
Code: skills for blueprints, forms, templates, caching and PHP extensions,
homepage conversion, site identification (colours, type and blocks of any page), a template reviewer, and automatic checks that catch common mistakes while
Claude works.

- **Follows your site** — reads your blueprints, templates, naming and folders
  first, in Antlers or Blade, and builds in the same style.
- **Plan first** — writing skills show a plan and wait for your approval
  before they touch a file; `convert` works in phases and stops after each.
- **Checks built in** — YAML validated with your site's own parser, missing
  partials and blueprints flagged, templates reviewed against your blueprints.
- **Plain language** — ask in English or Dutch; no slash commands needed.

> An independent community plugin: not made, endorsed or supported by the
> makers of Statamic. "Statamic" is their trademark and is used here only to
> say which CMS the plugin works with.

## Installation

From the [mitsol-labs](https://github.com/mjderoode/mitsol-labs) marketplace,
in a Claude Code session:

```text
/plugin install statamic-kit --marketplace mjderoode/mitsol-labs
```

Or add the marketplace first and install by name:

```text
/plugin marketplace add mjderoode/mitsol-labs
/plugin install statamic-kit@mitsol-labs
```

The same from your terminal:

```bash
claude plugin marketplace add mjderoode/mitsol-labs
claude plugin install statamic-kit@mitsol-labs
```

### Automatic updates

Claude Code doesn't auto-update third-party marketplaces unless you turn it
on. Run `/plugin`, open the **Marketplaces** tab, select `mitsol-labs` and
enable auto-update, or add this to `~/.claude/settings.json`:

```json
{
  "extraKnownMarketplaces": {
    "mitsol-labs": {
      "source": { "source": "github", "repo": "mjderoode/mitsol-labs" },
      "autoUpdate": true
    }
  }
}
```

For a team, put the same block in the project's `.claude/settings.json` and
commit it. Everyone who opens and trusts the repository gets the marketplace
with auto-update on; each person still installs the plugin once.

With auto-update on, Claude Code checks for a new version shortly after a
session starts; the next session (or `/reload-plugins`) loads it.

## Usage

Just ask. For example:

```text
Add an FAQ block to the page builder.
```

```text
Create a collection for vacancies with two entry types.
```

```text
Build an overview page for the news collection, with pagination.
```

```text
Add a contact form with a file upload and an email notification.
```

```text
Make a custom tag that shows the reading time of an entry.
```

```text
My change doesn't show up on the live site.
```

```text
Review the FAQ block's template.
```

```text
Rebuild the homepage of https://example.com on this site.
```

The kit finds the relevant parts of your site, presents a plan, and writes
only after you approve (a conversion instead stops after each phase). Each skill can also be started directly with its
slash command (see [Skills](#skills)).

## What can it do?

### New sites

A fresh Statamic 6 site with Antlers, Tailwind 4 and Vite, a page-builder
skeleton, a home page with a sample of every block, globals, a main navigation, a contact form, a super
user and a first git commit — on [MageBox](https://github.com/qoliber/magebox)
(`https://<name>.test`) or with `php artisan serve`.

### Converting a website

Rebuild the homepage of an existing site (a URL or a local HTML file) on a
clean `setup` site: header and footer into navigations and globals, the rest
into reusable page-builder blocks with the real text, the colours and fonts
into the theme. Images become placeholders and working functionality (search,
maps, logins) is rebuilt in looks only. It runs in four phases (analyse, map
and theme, build and compare, small tweaks), stops after each for your
review, and documents its choices in `docs/conversion/`.

### Content structure

- Collections (including several entry types per collection), taxonomies,
  global sets and navigations — config and blueprints in one go.
- Blueprints and fieldsets — add or change fields without hand-writing YAML.
- Page-builder blocks — a new set plus its Antlers or Blade partial.
- Asset containers and the user blueprint.

### Forms

- Complete forms: config, validation, front-end template and email.
- File uploads, kept as assets or sent as attachments, with correct size limits.
- Plain-text and Markdown email templates that render correctly.
- Submitting without a page reload: AJAX, or live validation with Precognition.
- Spam protection: honeypot, and captchas through the
  [Captcha addon](https://github.com/aryehraber/statamic-captcha).

### Pages

- Collection overview pages with pagination, and detail pages.
- Taxonomy term pages.
- Navigation with dropdowns, and breadcrumbs.
- Search and 404 pages.
- A reusable responsive image partial.
- SEO meta tags, an XML sitemap and a language switcher — or left to your
  SEO addon when one is installed.

### Caching

- Static caching, half or full measure, with the rewrite rules for Nginx,
  Apache or IIS, exclusions, query strings and invalidation rules per
  collection.
- `nocache` regions for forms, logged-in content and search, with the
  full-measure caveats explained.
- The `cache` tag and the Stache watcher.
- "My change doesn't show up": the cause named first (static cache, Stache,
  Glide, view or config cache), then the commands to run.

### PHP extensions

- Custom tags and modifiers, with their usage in your templates.
- Query scopes and Control Panel filters.
- Computed values and listeners on Statamic events.
- Your conventions copied: strict types, `final`, folders and namespaces from
  your existing classes; a Pest or PHPUnit test when the site has a suite.

### Users and permissions

- Roles and groups with Statamic's exact permission strings and their parent
  chain (`access cp` → `view` → `edit`).
- Edition-aware: stops and explains when roles, groups or a second form need
  Statamic Pro.

### Quality checks

- **Template review** — field handles, escaping, accessibility and form
  handling checked against your blueprints. Runs after a skill writes a
  template, or when you ask for it.
- **YAML check** — parse errors and duplicate handles, caught right after
  Claude writes a file, using your site's own YAML parser.
- **Missing pieces** — a block without a partial, a form without its
  blueprint, a form left out of the captcha config.
- **Common traps** — a file upload without `enctype`, indented Markdown in
  mails, upload limits that count files instead of size.

## Components

### Skills

| Skill | What it does |
|---|---|
| `/statamic-kit:setup` | Creates a new Statamic 6 site with a starter foundation. Not for existing sites. |
| `/statamic-kit:convert` | Rebuilds the homepage of an existing website on a clean `setup` site, in four phases. |
| `/statamic-kit:identify` | Reports a page's colours (with hover and active states), typography, shape and blocks, or a brand palette from a social profile or images: one readable page with embedded JSON. Needs no Statamic site. |
| `/statamic-kit:blueprints` | Collections, taxonomies, globals, navigations, asset containers, blueprints, fieldsets, the user blueprint and page-builder blocks with their partials. |
| `/statamic-kit:forms` | Forms with config, validation, templates, uploads, email, AJAX/Precognition and spam protection. |
| `/statamic-kit:users` | User roles and groups with Statamic's exact permission strings. |
| `/statamic-kit:templates` | Overview and detail pages, term pages, navigation, breadcrumbs, search, 404, images, SEO meta, sitemap, language switcher. |
| `/statamic-kit:extend` | Custom tags, modifiers, query scopes, CP filters, computed values and event listeners. |
| `/statamic-kit:caching` | Static caching, `nocache`, the `cache` tag, the Stache, and "my change doesn't show up". |
| `/statamic-kit:template-review` | A read-only review of an Antlers or Blade template by the `template-reviewer` agent. |

Not covered yet: custom fieldtypes, Control Panel actions and widgets,
dictionaries, custom routes, and installing addons.

### Agent

`statamic-kit:template-reviewer` reviews set, form and page templates against
the site's own blueprints and sibling templates: field handles, robustness,
escaping, headings and focus, form labels, errors, old input and honeypot,
and site helpers you already have. Findings are grouped by severity, with a
separate **Bad practice** list for weaknesses the whole site shares. It is
read-only and never edits.

### Mods

Mods run on their own after Claude writes or edits a file, and report back
to Claude only when they find something. They never write files.

| Mod | What it checks |
|---|---|
| `yaml-check` | Statamic YAML, parsed with the site's own Symfony YAML parser: parse errors, duplicate field or set handles, and `max:`/`min:` used as a size on upload fields (they count files). Needs `php` and the site's `vendor/`; silent without them. |
| `template-check` | A hand-written `<form>` with a file input but no `enctype="multipart/form-data"`, Markdown indented inside `<x-mail::message>` (renders as code), and `message` output in a form's email view (Laravel's mail object, not the field). |
| `paired-files` | A new page-builder set without a partial, a partial with no matching set, a form config without its blueprint or the other way round, and a new form missing from the Captcha addon's `forms` list. |

## Requirements

- **Claude Code**, working in a local Statamic project. The skills and mods
  read and write that project's files, so they do little without one.
- **Statamic 6.** The kit is built and tested against Statamic 6; Statamic 5
  is untested. Antlers and Blade are both supported.
- **No Composer package needed** in your site. Some features use what the
  site already has: `php` and `vendor/` for the YAML check, generators and
  cache commands; the Captcha addon for captchas; Pest or PHPUnit for tests.
- **For `convert`:** a site as `setup` leaves it, `git` and `curl`, and
  headless Playwright (`playwright-cli`, or `npx playwright`) to measure and
  compare pages; without it the skill works from the HTML and CSS only.
  `python3` serves a local source file.
- **For `identify`:** `curl`, headless Playwright for rendered measurements
  (without it, HTML and CSS only), and `python3` for the palette script
  (it creates a venv with pillow and numpy). Social profiles need a visible
  Playwright window to log in to.
- Sites that store blueprints or collections in the database (Eloquent
  driver) are detected and not edited.

**Platforms:** built and tested on macOS. Linux should work, but is untested.
On native Windows the skills and the agent work, but the mods expect `/`
paths and stay silent; the `setup` skill needs `bash` and `perl`, so use WSL.

<details>
<summary><strong>What it runs and what it accesses</strong></summary>

### Network

- The mods, the agent and all skills except `setup`, `convert` and
  `identify` send, upload and fetch nothing (apart from the cache warming
  below), and call no external service or API.
- `convert` fetches the page you name (see below).
- `identify` fetches the page or profile you name, downloads pillow and
  numpy from PyPI for its palette script, and, when the Claude artifacts
  connector is available, publishes its report as a private artifact (see
  below).
- `setup` runs Composer and npm, which download packages.
- `caching` can run `php please static:warm`, which requests only the site's
  own pages at its `APP_URL`.

### Data

The plugin collects no personal data. The only files of its own are
`convert`'s and `identify`'s temporary screenshots and server logs, and
`identify`'s browser profile for social logins in
`~/.cache/statamic-kit/identify-browser/` (see below).

### Files

The skills read the Statamic project you have open and write to it only
after you approve a plan (for `convert`, see below), through Claude Code's
normal edit permissions. The exception is `identify`, which changes nothing
in your project: without the artifacts connector it writes only its report
folder `./site-identity-<name>/` in the current directory. The
`template-reviewer` agent can only read (Read, Grep, Glob). The mods read
project files after Claude writes or edits one, and only return text to
Claude.

### `setup`

Runs only after you approve its plan. It first checks `command -v`,
`php -v`, `composer --version`, `npm --version` and `git --version` (the
script also needs `perl`, and uses `uuidgen`, or the system's UUID source or
`php` if that is missing), then runs the bundled script
`skills/setup/scripts/new-statamic.sh` in a new directory it creates
(`<dir>/<name>`, by default under the current directory):
`composer create-project` for Statamic 6 (plus `composer show`),
`php artisan key:generate`, `npm install`, `php please make:user` for the
super user you chose, `npm run build`, `php please stache:clear`,
`php please cache:clear`, and `git init` with one commit. It writes the new
project's files, including `.env` (with a generated `APP_KEY`) and a
`CLAUDE.md` with the project's conventions.

When `gh` is installed and signed in, it reads its GitHub token
(`gh auth token`) and hands it to the Composer commands only, through
`COMPOSER_AUTH`, for that one run, to avoid GitHub rate limits; the token is
not written to any file.

To check the result it runs `php please stache:warm`, uses `lsof` to see
whether port 8000 is free and to stop only the server it started (`kill`),
and makes HTTP requests to the new site (`https://<name>.test`, or
`http://localhost:8000`). Without MageBox it starts `php artisan serve` on
port 8000 for that check only and stops it again. With `--bare` it writes a
temporary `public/setup-check.txt` with a random token to prove the response
comes from the new site, and deletes it afterwards.

With MageBox, the site is also registered outside the project
(`magebox init` and `magebox start`): an nginx vhost, a PHP-FPM pool, local
TLS certificates under `~/.magebox` and the `.test` domain. `magebox stop`
removes the vhost and the pool, but the certificates and a line in MageBox's
PHP ini file stay behind. `setup` never writes into an existing project
directory.

### `identify`

Asking for an identification is the go-ahead; there is no plan step,
because it changes nothing in your project.

- **Fetching:** as `convert` (`curl`, headless Playwright, a temporary
  `python3 -m http.server` on 127.0.0.1 port 8765 for a local file). It
  also hovers and presses buttons and links in the headless browser to read
  their hover and active colours.
- **Social profiles:** opens a **visible** Playwright window with a
  persistent profile in `~/.cache/statamic-kit/identify-browser/`; you log
  in yourself, Claude never types credentials. That profile keeps your
  login between runs; delete the folder to remove it. The report names only
  the profile analysed, never your account, and contains no cookies or
  session data. Image URLs are read from the page and downloaded with
  `curl`.
- **Palette script:** `skills/identify/scripts/colors.py`, run with a venv
  it creates in the temporary folder (`pip install pillow numpy`).
- **Report check:** `skills/identify/scripts/check-report.py` (standard
  library only) reads the report before it is published.
- **Temporary files:** screenshots, images, the venv and server logs go into
  a `mktemp -d` folder outside your project. The skill does not delete it.
- **Output:** with the Claude artifacts connector, one new **private**
  artifact (the report and its screenshots); without it, a folder
  `./site-identity-<name>/` in the current directory. No commits, no other
  writes to your project.

### `convert`

Starting a conversion is the go-ahead for its first phase, which writes
`docs/conversion/` and commits without a separate plan. It stops after each
phase, and your approval starts the next; phase 2 writes the theme (and may
add a font package), phase 3 builds the content structure and content, phase
4 applies small tweaks, one commit each.

- **Fetching:** `curl` requests the URL you give. Headless Playwright
  (`playwright-cli`, or `npx -y playwright`, which downloads the package
  from npm if needed) loads that page (also when the site refuses `curl`),
  including whatever the page itself loads from other hosts, and runs its
  scripts in the headless browser. A local source file is read from the path
  you give and served by a temporary `python3 -m http.server` on 127.0.0.1
  (port 8765), which serves that file's whole folder. `lsof` checks that a
  port is free first.
- **Temporary files:** screenshots, server logs and pid files go into a
  `mktemp -d` folder outside your site. The skill does not delete it.
- **Building:** `npm install -D` for a free `@fontsource` font package
  (downloads from npm), `npm run build`, and, to compare the rebuild, a
  request to the site's `APP_URL`; only when that does not answer, PHP's
  built-in server with Laravel's router on 127.0.0.1 (port 8766, or the next
  free one); `uuidgen` for entry ids. These run the
  project's own code. It stops the servers it started (`kill`).
- **Git:** commits in your site's repository. When git has no identity it
  uses `git -c user.name=… -c user.email=…` for that commit only; it never
  changes your git config.

### `extend`

Runs PHP in the project, only after you approve its plan. When `php` and the
project's `vendor/` exist it runs Statamic's or Laravel's generators
(`php please make:tag`, `make:modifier`, `make:scope`, `make:filter`,
`php artisan make:listener`), which write a class into `app/`; `php -l` on
the PHP files it wrote; and the site's own test runner (`vendor/bin/pest` or
`vendor/bin/phpunit`) on the one new test. The generators and the test run
boot the project, so the project's own code and test setup run.

### `caching`

Runs cache commands only after you approve its plan. It may run `php -l` on
a config file it changed, and the cache commands in the approved plan, in
the project folder and only when `php` and `vendor/` exist:
`php please static:clear`, `static:warm`, `stache:clear`, `stache:warm`,
`stache:refresh`, `glide:clear`, and `php artisan view:clear`,
`config:clear` or `cache:clear`. It never runs them on a production server;
it lists them for you instead. It never writes web-server config.

### `yaml-check`

Runs one local process, `php ${CLAUDE_PLUGIN_ROOT}/mods/lib/yaml-parse.php`,
in the project folder with a 15-second timeout. It loads the project's own
`vendor/autoload.php` to use the site's Symfony YAML parser, which means
Composer's autoloader and the project's autoloaded files run. The helper
only parses the YAML it is given and prints the result as JSON; it writes no
files. If `php` or `vendor/` is missing, the check is skipped without a
message.

</details>

## FAQ

### Is there an AI tool for Statamic development?

Yes. Statamic Kit is a Claude Code plugin made for Statamic development. It
adds Statamic-specific skills, a template reviewer and automatic file checks
to Claude Code, so Claude builds blueprints, forms, templates, caching setups
and PHP extensions the way your site already does them.

### Can I use Claude Code with Statamic?

Yes. Claude Code works on any project, and Statamic Kit adds what it needs to
know about Statamic: blueprint and fieldset YAML, page-builder sets and their
partials, forms, user permissions, static caching and Statamic's PHP
extension points. Install it from the
[mitsol-labs](https://github.com/mjderoode/mitsol-labs) marketplace with
`/plugin install statamic-kit@mitsol-labs`.

### Does it work with Cursor, Copilot or ChatGPT?

Statamic Kit is a Claude Code plugin. Its skills, agent and automatic checks
are built for and tested in Claude Code only; other tools are not supported.

### Does it work with Antlers and Blade?

Yes. Statamic Kit detects whether a site uses Antlers or Blade and writes
templates, partials and forms in that language, following the site's own
patterns. The `setup` skill creates new sites with Antlers.

### Which Statamic versions does it support?

Statamic Kit is built and tested against Statamic 6. Statamic 5 is untested.

### Does it work with Statamic Core and Pro?

Yes. It detects the edition and stops to explain when a request needs
Statamic Pro, such as user roles and groups or a second form.

### Can it create a new Statamic site?

Yes. The `setup` skill creates a fresh Statamic 6 site with Antlers,
Tailwind 4 and Vite, a page-builder skeleton, globals, a main navigation, a
contact form, a super user and a first git commit.

### Will it change my site without asking?

No. Skills that write files first show a plan and wait for your approval;
`convert` starts when you ask for a conversion and stops after each of its
phases. The template reviewer and the automatic checks only read files and
report what they find.

### Does it need a Composer package or addon in my site?

No. Statamic Kit works from your project files alone. Some features use what
your site already has: `php` and `vendor/` for the YAML check and generators,
the Captcha addon for captchas, and Pest or PHPUnit for tests.

### Does it work with the Eloquent driver?

Sites that store blueprints or collections in the database are detected and
not edited; Statamic Kit works on flat-file blueprints and collections.

### Does the plugin send my code anywhere?

The plugin uploads nothing of yours. Its network requests are `setup`
downloading packages with Composer and npm, `caching` warming the site's own
pages, `convert` and `identify` fetching the page you name (and downloading
a font, Playwright or Python package when needed), and `identify`
publishing its report about that page as a private artifact when the Claude
artifacts connector is available. Claude Code itself sends your conversation and the files Claude
reads to the model, as in any Claude Code session.

### Is it free? Is it official?

Statamic Kit is free and open source under the MIT license. You need Claude
Code to use it. It is an independent community plugin, not made or endorsed
by the makers of Statamic.

## Contributing

Bug reports and ideas are welcome in
[GitHub Issues](https://github.com/mjderoode/statamic-kit/issues). When
Claude produced something wrong, please include:

- your Statamic, Laravel and PHP versions,
- Antlers or Blade, and the relevant part of the project structure,
- the request you gave Claude Code,
- what it produced and what you expected.

## Changelog

See [CHANGELOG.md](CHANGELOG.md) for what changed in each release.

## License

MIT — see [LICENSE](LICENSE).
