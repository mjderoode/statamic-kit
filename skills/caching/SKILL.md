---
name: caching
description: This skill should be used when the user asks to set up, change or debug caching on an existing Statamic site — static caching (half or full measure), `nocache` regions, the `cache` tag, the Stache, or a change that does not show up — "turn on static caching", "use full-measure caching", "my change doesn't show up on the live site", "the form doesn't show the thank-you message since we enabled static caching", "the form token breaks with static caching", "exclude the search page from the cache", "clear the cache when a news item is saved", "the Stache is slow / stale on production", "what should I run on deploy for caching", or Dutch phrasing such as "zet static caching aan", "mijn wijziging is niet zichtbaar" or "de cache wordt niet geleegd". Applies to Statamic sites with Antlers or Blade templates. Not for building a page, a form or a blueprint (the templates, forms and blueprints skills).
---

# Statamic caching

Set up and fix Statamic's caching layers on an existing site: static caching
(half and full measure), `nocache` regions, the `cache` tag and the Stache,
and find out why a change does not show up. **Explain the cause before
changing anything**, and change only cache settings.

The references this skill needs are inlined at the end of this file
(**Inlined references**); **Caching facts** holds every config key, rewrite
block and command. Do not read reference files from the plugin folder, and
do not state cache facts that are not there or in the site's own files.

## Workflow

### 1. Detect

Follow **Project detection** (inlined below) for the Statamic version and
the template language. Its Eloquent stop does not apply here: cache settings
are files. Its page-builder and edition sections can be skipped. Then read:

- `config/statamic/static_caching.php`: `strategy` (and, when it is an
  `env()` call, the value in `.env`), the `strategies`, `exclude`,
  `invalidation.rules`, `ignore_query_strings` (read it, never assume a
  default), `allowed_query_strings`, `nocache`, `script_delivery`,
  `background_recache`;
- `.env`: `APP_ENV`, `APP_URL`, `STATAMIC_*` cache variables. If the user
  says the problem is on a server, ask whether this `.env` is the server's
  one when it is not clear;
- `config/statamic/stache.php` `watcher`; `config/statamic/system.php`
  `cache_tags_enabled`; `config/statamic/assets.php` `image_manipulation`
  when images are involved; `resources/sites.yaml` (multisite);
- the layout (does it close `</body>`?) and the templates on the affected
  URLs: forms (`form:create`, `<s:form:create>`), `csrf_token` outside a
  hidden input or meta tag, `logged_in` / `current_user`, `get:` or
  `request()` query strings, `sort="random"`, existing `nocache` and `cache`
  tags;
- for a full-measure switch: signs of the web server (`public/.htaccess`,
  `web.config`, a Forge/Ploi/Herd/Valet hint in the repo). Nginx config is
  outside the project.

### 2. Explain the cause

For a symptom ("my change does not show up", "the form does nothing",
"everyone sees the same results"), name the layer and the reason first, from
**What breaks under static caching** and **The Stache**, using what you read:
"half measure is on and a git pull does not invalidate pages", "the watcher
is `auto` and `APP_ENV=production`, so it is off". When more than one layer
can explain it, name each and say how to tell them apart.

For a **form** on a statically cached page, always say where its CSRF token
stands, because it is the usual suspect: in the hidden `_token` input (what
`form:create` outputs) or a `<meta name="csrf-token">` tag it is replaced
automatically (under full measure by the injected script, so it also needs
`</body>`); anywhere else it needs `nocache`. Then say what is actually
cached: the success message, errors and old input.

A question only
("what's wrong?", "why…?") gets the explanation and the commands to run —
**not** a run of those commands.

### 3. Stop on scope or real ambiguity

Ask, and change no files (by any tool) until answered, when:

- **Full measure and the server is unknown.** The rewrite block depends on
  Nginx, Apache or IIS and on `ignore_query_strings`. Ask which server; or
  give both blocks and say the site is not cached until the right one is in
  place. Herd, Valet, Laravel Cloud and Forge's Statamic site type already
  have the rules.
- **The request is really a page, a form or structure**: "add a search
  page", "add a form", "add a field" belong to `templates`, `forms` and
  `blueprints`. Say so, and offer the cache part (exclusion, `nocache`)
  once that exists.
- **Several fixes are reasonable** (exclude the URL vs `nocache` vs
  query-string settings): recommend one, with its trade-off, in the plan.

### 4. Present the plan — hard gate

Present, before any edit or cache command:

- the cause (step 2) in one or two sentences;
- every file and the exact lines to add or change (config keys, `.env`
  values; for `nocache`, the template and which existing pair it wraps);
- every command, where it runs (this checkout, or the server — say which)
  and what it clears;
- what changes for visitors and editors: pages served from cache, dynamic
  regions loaded by JavaScript under full measure, what is no longer cached;
- steps for the server the user must take: the rewrite block, the
  production `.env`, `static:clear` / `stache:refresh` on deploy;
- what this skill does not do (see **Out of scope**), when the request
  touches it.

Turning on static caching also covers what would break on this site: every
form (`form:create` → `nocache`), user-specific output, query-string pages
(search, filters, pagination) against `ignore_query_strings`, and a missing
`</body>` under full measure. Name the files.

Then **stop and wait for approval. Do not create or change any file in the
same turn as the plan — not with Write or Edit, and not through Bash (`cat >`,
`sed -i`, `tee`, …) — and run no cache command (`static:clear`,
`stache:*`, `glide:clear`, `cache:clear`, `optimize:clear`, …)** unless the
user's request explicitly pre-approves it (e.g. "I approve your plan in
advance", "go ahead without waiting"). Without such words, the turn ends
with the plan and a question. Switching caching or clearing caches changes
what every visitor sees.

### 5. Write

- Config: minimal edits in place; keep order, comments and the `env()`
  pattern. Where the value is an `env()` call, change `.env` (and say the
  server's `.env` needs the same) instead of hard-coding it.
- `nocache`: wrap the **existing** pair in the file where it is — the
  `form:create` pair itself, not the page that includes the partial, and not
  a whole layout. Antlers `{{ nocache }} … {{ /nocache }}`; Blade
  `<statamic:nocache>` (or `<s:nocache>` when the site uses `<s:` tags), or
  `@nocache('partial')` where the site uses `@include` for it. Indent the
  wrapped block one level; change nothing inside it.
- No other template, blueprint, collection or form edits. Only change files
  that were in the plan.
- Never write server config files outside the project; give the block for
  the user to add.

### 6. Verify

- Every touched PHP config parses: `php -l <file>` when `php` exists, else
  say it was not checked.
- The rewrite block you gave matches `ignore_query_strings`.
- Every `nocache` you added is closed and wraps the whole pair it was meant
  to (`form:create` … `/form:create`).
- Cache commands: run them only if they were in the approved plan, `php` and
  `vendor/` exist, and this checkout is not the production server; else list
  them as **"not run"** with where to run them. Never report an unrun command
  as done.

End with a summary: the cause, what changed, the commands run and not run,
and what the user must still do on the server (rewrite rules, `.env`,
`php please static:clear`, `php please stache:refresh` or `stache:warm` in
the deploy).

## Out of scope

Building pages, search, filters or 404s (`templates`); forms and their
fields (`forms`); blueprints, collections and fields (`blueprints`); a new
site (`setup`). Template edits beyond wrapping an existing region in
`nocache`. General deploy scripts (only the cache commands a deploy needs),
and server config beyond the static-cache rewrite block. Glide presets,
search indexes, a custom `invalidation.class` or `UrlExcluder` (PHP), CDN or
reverse-proxy caching (Cloudflare, Varnish) and HTTP cache headers.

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

<!-- source: skills/caching/references/caching.md -->
### Caching facts

Checked against the Statamic 6 docs and the 6.x `config/static_caching.php`
on 2026-11-27. Statamic has four caching layers: the **Stache** (content
index), the **application cache** (Laravel), **view fragments** (the `cache`
tag) and **static caching** (whole pages). Glide, compiled Blade views and
Laravel's config cache are separate again.

#### Static caching

##### Strategy

`config/statamic/static_caching.php`:
`'strategy' => env('STATAMIC_STATIC_CACHING_STRATEGY', null)` — `null`
(off), `'half'` or `'full'`. On a site that reads it from `.env`, change the
env value (and tell the user the server's `.env` needs the same), not the
config line.

| | Half measure (`half`, driver `application`) | Full measure (`full`, driver `file`) |
|---|---|---|
| Where pages live | Laravel cache; every request still boots PHP and Statamic | `.html` files in `strategies.full.path` (default `public_path('static')`), served by the web server before PHP runs |
| Speed | Fast | Fastest |
| Server config | None | Rewrite rules (below); Herd, Valet, Laravel Cloud and Forge's "Statamic" site type handle them |
| `expiry` | Minutes; `null` = never (until cleared) | Not available |
| CSRF tokens | Replaced without caveats | Replaced in `<input>` and `<meta>` tags only, by an injected script |
| `nocache` | Rendered on the server per request | Fetched with JavaScript after the page loads |
| `allowed_query_strings` | Works | Not supported (documented for half only) |
| `share_errors` | Supported | Not supported |

Other `full` keys: `lock_hold_length` (default `0`), `permissions`
(`directory`/`file`). Multisite: `path` may be an array per site; sites on
one domain share a path.

**Always on:** whatever the first visitor sees is cached for everyone.
Protected pages (`protect:`) are excluded automatically. A request with the
header `X-Statamic-Uncacheable: true` is not cached. Forms with server-side
validation, page protection and random content need `nocache` or an
exclusion.

##### Full-measure rewrite rules

The rules must match `ignore_query_strings`.

Nginx (in the site's server block, outside the project):

```nginx
set $try_location @static;

if ($request_method != GET) {
    set $try_location @not_static;
}

if ($args ~* "live-preview=(.*)") {
    set $try_location @not_static;
}

location / {
    try_files $uri $try_location;
}

location @static {
    try_files /static${uri}_$args.html $uri $uri/ /index.php?$args;
}

location @not_static {
    try_files $uri /index.php?$args;
}
```

With `'ignore_query_strings' => true`, the `@static` line becomes
`try_files /static${uri}_.html $uri $uri/ /index.php?$args;`. For URLs with a
trailing slash the docs give a variant (`try_files $uri $uri/ $try_location;`,
`rewrite ^/(.*)/$ /$1 last;` in `@static`); point to it instead of guessing.

Apache (`public/.htaccess`):

```htaccess
RewriteCond %{REQUEST_FILENAME} !-d
RewriteCond %{REQUEST_FILENAME} !-f
RewriteCond %{QUERY_STRING} !live-preview
RewriteRule ^ index.php [L]

RewriteCond %{REQUEST_FILENAME} !-d
RewriteCond %{REQUEST_FILENAME} !-f
RewriteCond %{QUERY_STRING} live-preview
RewriteRule ^ index.php [L]

RewriteCond %{DOCUMENT_ROOT}/static/%{REQUEST_URI}_%{QUERY_STRING}\.html -s
RewriteCond %{REQUEST_METHOD} GET
RewriteRule .* static/%{REQUEST_URI}_%{QUERY_STRING}\.html [L,T=text/html]
```

With `'ignore_query_strings' => true`, the last block becomes:

```htaccess
RewriteCond %{DOCUMENT_ROOT}/static%{REQUEST_URI}\.html -f
RewriteRule ^ static%{REQUEST_URI}\.html [L]

RewriteCond %{REQUEST_FILENAME} !-d
RewriteCond %{REQUEST_FILENAME} !-f
RewriteRule ^ index.php [L]
```

IIS (`web.config`): a rule named `Static Caching` rewriting `^(.*)` to
`/static/{R:1}_{QUERY_STRING}.html`. Multi-domain full measure adds the host
to the path (`%{HTTP_HOST}`, `${host}`, `{SERVER_NAME}`); point to the docs.

##### Query strings

- `ignore_query_strings`: the shipped 6.x config sets it to **`false`**
  (each query-string variant cached separately), while the docs' prose says
  query strings are ignored by default. **Read the value in the file; never
  assume a default.**
  - `true`: `/news?page=2`, `/search?q=x` and `/jobs?location=y` get the
    page cached without a query string.
  - `false`: every variant is a separate cache entry, including
    `utm_*`/`fbclid` noise.
- `allowed_query_strings` (half measure): keep only these in the cache key,
  e.g. `['page']`. `disallowed_query_strings`: drop these, e.g.
  `['fbclid', 'gclid', 'msclkid', 'utm_campaign', 'utm_content', 'utm_medium', 'utm_source', 'utm_term']`.
  Both need `'ignore_query_strings' => false`.

##### Exclusions

```php
'exclude' => [
    'class' => null,
    'urls' => [
        '/contact',
        '/blog/*',  // /blog/post-name, not /blog
        '/news*',   // /news, /news/article and /newspaper
    ],
],
```

Query strings are dropped before matching (`/blog` also excludes
`/blog?page=2`). `class`: a custom `UrlExcluder` with `isExcluded()`. An
excluded URL loses all caching: prefer `nocache` for one dynamic region on an
otherwise cacheable page.

##### Invalidation

- Saving an entry, term, global or nav through Statamic clears that item's
  own URL. Nothing else is cleared unless a rule says so. A file changed by
  git, FTP or an editor clears nothing.
- Rules per type and handle, URLs with wildcards:

```php
'invalidation' => [
    'class' => null,
    'rules' => [
        'collections' => [
            'blog' => [
                'urls' => [
                    '/blog',
                    '/blog/category/*',
                    '/',
                ],
            ],
        ],
        'taxonomies' => [
            'tags' => [
                'urls' => ['/blog', '/blog/category/*'],
            ],
        ],
        'globals' => [
            'settings' => [
                'urls' => ['/*'],
            ],
        ],
        'navigation' => [
            'links' => [
                'urls' => ['/*'],
            ],
        ],
    ],
],
```

- `'rules' => 'all'` clears the whole static cache on every save.
- URLs may use the item's fields and simple ifs: `'/{parent_uri}'`,
  `'/offices/{office_slug}/*'`, `'{{ if office_is_headquarters }}/corporate{{ /if }}'`.
- Multi-domain multisite: relative URLs mean the first site; write other
  sites' URLs absolute.
- Scheduled entries fire the same rules when they go live, if the Laravel
  scheduler runs.
- `background_recache` (`STATAMIC_BACKGROUND_RECACHE`): re-render pages in
  the background instead of deleting them. Full measure then needs an extra
  rewrite condition sending `?__recache=<token>` to PHP (token from
  `php please static:recache-token` or `STATAMIC_RECACHE_TOKEN`); point to
  the docs for the block.
- `invalidation.class`: a custom invalidator extending `DefaultInvalidator`
  (PHP; out of scope for this skill).

##### Commands

- `php please static:clear` — clears the static cache (files and the URL
  store). **`php artisan cache:clear` does not clear it**: static caching
  keeps its URL map in its own `static_cache` store (`config/cache.php`).
- `php please static:warm` — visits every URL to fill the cache. Options:
  `--queue` (needs a non-`sync` queue), `--uncached`, `--include=/blog/*`,
  `--exclude=…`, `--max-depth=`, `--max-requests=`, `--insecure`,
  `--user`/`--password` (basic auth), `--header`. It requests the site's own
  URLs, so `APP_URL` must reach it.
- `php please static:recache-token` — prints the background-recache token.

#### `nocache`

Keeps a region dynamic inside a cached page (static cache or `cache` tag).

- Antlers: `{{ nocache }} … {{ /nocache }}`.
- Blade: `<statamic:nocache> … </statamic:nocache>` (or `<s:nocache>` on
  sites that use the short prefix), or `@nocache('partial.name')` in place of
  `@include('partial.name')`. Never `Statamic::tag('nocache')`.
- `select="this|that"` limits the variables it stores; `select="@auto"`
  extracts them from the region (not from partials or custom tags inside it;
  list those by hand).
- It stores the context at that point. Variables from outer loops are
  frozen; top-level variables are fresh on each request. Wrap the loop when
  the query itself must re-run (random order), or put `nocache` inside the
  loop when only one value per item is live.
- Storage: `'nocache' => 'cache'` (default) or `'database'` (then
  `php please nocache:migration`, `php artisan migrate`, `static:clear`).

**Full-measure caveat.** Under `full`, each `nocache` region is an empty
`<span>` in the cached HTML, filled by an AJAX request from a script Statamic
injects just before `</body>`:

- a layout without `</body>` gets no script, so the regions stay empty;
- visitors without JavaScript see nothing there; others see a short flash
  of empty content (`StaticCache::nocachePlaceholder('Loading...')` in a
  service provider sets a placeholder);
- JavaScript that needs the region must wait for the
  `statamic:nocache.replaced` event (CSRF has its own
  `statamic:csrf.replaced` event in v6);
- a Content-Security-Policy that blocks inline scripts needs
  `'script_delivery' => 'external'` (`STATAMIC_STATIC_CACHING_SCRIPT_DELIVERY`);
- `nocache_js_position` was removed in v6; do not add it.

#### What breaks under static caching

| Symptom | Cause | Fix |
|---|---|---|
| Form shows no success message, no errors, no old input after submit | The page is the first visitor's HTML; `success`, `errors`, `old` exist only for the submitter | Wrap the `form:create` pair in `nocache` (docs' own advice), or exclude the URL |
| "Page expired" (419) on submit | Token printed somewhere other than an `<input>`/`<meta>` under full measure, a missing `</body>` (no replace script), or JavaScript off | Print it in the hidden `_token` input or `<meta name="csrf-token">`, or wrap it in `nocache`; check `</body>` |
| Everyone sees "Welcome back, Anna" or a login link that does not change | User-specific output cached | `nocache` around it |
| Search, filters or pagination show the same results for every query | `ignore_query_strings` true | `nocache` around the results, exclude the URL, or `ignore_query_strings` false (+ `allowed_query_strings` on half) |
| Random or time-based blocks never change | Rendered once | `nocache` around the loop, or `expiry` on half |
| A change does not show up | No rule clears that URL, or the change bypassed Statamic | Invalidation rule, or `php please static:clear` |

#### The `cache` tag (fragments)

- Antlers `{{ cache }} … {{ /cache }}`; Blade `<statamic:cache> … </statamic:cache>` (`<s:cache>`).
- `for="1 hour"` (lifetime), `key="homepage_stocks"` (to clear it in code
  with `Cache::forget('homepage_stocks')`), `scope="site"` (default) /
  `"page"` / `"user"` (no effect with `key`). On a cache store that uses
  tags, clearing by `key` does not work; flush the tag instead.
- Lives in the application cache: `php artisan cache:clear` clears it.
- `nocache` inside a `cache` pair stays dynamic.
- Off switch: `'cache_tags_enabled' => env('STATAMIC_CACHE_TAGS_ENABLED', true)`
  in `config/statamic/system.php`.
- Use it for expensive fragments on sites without static caching, or on
  excluded pages. Under static caching the page around it is already cached.

#### The Stache

- Index of the flat-file content, stored in the application cache. It cannot
  be turned off and can always be rebuilt.
- Watcher: `'watcher' => env('STATAMIC_STACHE_WATCHER', 'auto')` in
  `config/statamic/stache.php`. `auto` = on when `APP_ENV=local`, off
  elsewhere (the default for new sites). Production should keep it off: it
  checks file timestamps on every request. `false` = off everywhere.
- With the watcher off, files changed outside Statamic (git pull, FTP, an
  editor on the server) are not seen until the Stache is rebuilt. Edits in
  the Control Panel are always seen.
- `php please stache:clear`, `php please stache:warm`,
  `php please stache:refresh` (clear, then warm). `php artisan cache:clear`
  also clears the Stache (it lives in the application cache).
- On deploy: `php please stache:warm` after the content is in place (the
  docs' Forge example pulls content, then warms). Static-cache pages built
  from the old content still need `static:clear` (or rules).

#### Glide, view and config caches (diagnosis)

- **Glide**: `php please glide:clear` deletes the generated images and the
  path cache. Running it, changing `image_manipulation.defaults` or a
  preset changes image URLs: clear the static cache too, or cached pages
  point to images that no longer resolve. Settings in
  `config/statamic/assets.php` → `image_manipulation` (`cache`, `cache_path`,
  `'hybrid'`).
- **Blade views**: Laravel compiles Blade templates; a template edit on a
  server with a stale compiled view needs `php artisan view:clear`.
- **Config cache**: after `php artisan config:cache` (often in deploys),
  edits to `config/statamic/*.php` or `.env` do nothing until
  `php artisan config:clear` or a new `config:cache`.
- `php artisan optimize:clear` clears several Laravel caches at once,
  including the application cache (so the Stache), but **not** the static
  cache.

<!-- END INLINED REFERENCES -->
