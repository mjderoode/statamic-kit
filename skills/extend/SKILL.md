---
name: extend
description: This skill should be used when the user asks to write PHP that extends an existing Statamic site — a custom tag, a modifier, a query scope or Control Panel filter, a computed value, or an event listener on Statamic events — "make a custom tag that lists upcoming events", "add a modifier that formats prices", "add a query scope for featured entries", "add a filter for featured entries in the CP", "add a computed value for reading time", "run something when an entry is saved", "send a Slack message when a form is submitted", or Dutch phrasing such as "maak een custom tag", "schrijf een modifier", "voeg een query scope toe" or "doe iets als een entry wordt opgeslagen". Applies to Statamic sites with Antlers or Blade templates. Not for blueprint fields, collections or page templates (blueprints, templates), forms (forms), roles (users), a new site (setup), or installing addons.
---

# Statamic PHP extensions

Write custom tags, modifiers, query scopes and filters, computed values and
event listeners **the way this site already writes PHP**, register them the
way Statamic expects, and show how to use them in the site's template
language.

The references this skill needs are inlined at the end of this file
(**Inlined references**); the sections named in bold below are there. Do not
read reference files from the plugin folder — they are all inlined.

## Workflow

### 1. Detect

Follow **Project detection** (inlined below) for the Statamic version and
the edition. For the Eloquent driver, this replaces its stop: PHP
extensions work on both drivers (see **Eloquent driver** below). Then read:

- **PHP conventions** from two or three existing classes under `app/`
  (prefer the same kind: `app/Tags`, `app/Modifiers`, `app/Scopes`,
  `app/Listeners`, then `app/Providers`): `declare(strict_types=1)`, `final`,
  argument and return types, docblock style, sub-folders and namespaces,
  `protected static $handle` usage, naming (`UpcomingEvents` vs.
  `EventsTags`). Copy them. With no existing class, follow the `make:*` stub
  plus the style of `app/Providers/AppServiceProvider.php`.
- **Providers and events**: `bootstrap/providers.php` (or
  `config/app.php`), a dedicated provider that already holds Statamic code,
  `app/Providers/EventServiceProvider.php` (its `$listen`), or
  `Event::listen` calls; otherwise Laravel's listener discovery applies.
- **Tests**: `tests/Pest.php` or `pestphp/pest` in `composer.json` → Pest;
  else PHPUnit classes. Note the folder (`tests/Unit`, `tests/Feature`, by
  kind), the base `TestCase`, file naming and how Statamic values are set up.
  No `tests/` directory and no runner in `composer.json` → no test suite;
  do not create one.
- **Template language**: the layout and two page templates (Antlers
  `*.antlers.html` or Blade `*.blade.php`). Usage snippets use that language.
- **Data the code touches**: the collection config and blueprint(s) — every
  field handle the code reads or writes must exist there (`starts_at`, not a
  guessed `start_date`). Note the date fields' `time_enabled`.
- `config/statamic/static_caching.php` (`strategy`) when output depends on
  the time or the visitor.
- Whether `php` and `vendor/` exist (generators, `php -l`, tests can run).

### 2. Stop on missing structure or real ambiguity

Ask, and change no files (by any tool) until answered, when:

- **A field the code needs does not exist** (a `featured` toggle for a
  scope, an `end_date` a listener fills). Say what is missing and offer to
  add it first with the `blueprints` skill. Never add a field from this
  skill — even when the request pre-approves the plan.
- **Several collections** (or forms, or user groups) could be meant. Name
  them and recommend one.
- **The handle collides** with a core tag or modifier or an existing class
  (see **Generators and registration**). Propose another name.
- **The request is not PHP**: a page template (`templates`), a field
  (`blueprints`), a form (`forms`), roles (`users`), or an addon to install
  (out of scope: say so and stop).

### 3. Present the plan — hard gate

Present, before any edit:

- every file to create and every file to change;
- the generator command when it can run (`php please make:modifier Money`),
  or that the file is written by hand because `php`/`vendor/` is missing;
- class name, namespace and **handle**, and the conventions copied ("strict
  types and `final` like `app/Modifiers/Initials.php`");
- an outline of the code: the query, the fields it reads or writes, edge
  cases (null, empty, drafts via `whereStatus('published')`, other
  collections, localizations);
- **how it is registered**: "auto-registered from `app/Tags`" — or the exact
  line for a provider (`Collection::computed`, `Entry::allowQueryScope`,
  `$listen`), or "discovered from `app/Listeners`";
- **usage in the site's template language**: Antlers or Blade, exactly as it
  will be typed (**Tags**, **Modifiers**, **Query scopes and filters**). Show
  the other language only if the site uses both;
- the test file, in the site's style and folder, and the command that runs
  it — or "no test suite in this site, no test added";
- consequences: static caching for time-dependent output, `event:cache` on
  deploy for a new listener, a Control Panel field for a computed value
  (offered as a `blueprints` change), the Eloquent driver when relevant.

Then **stop and wait for approval. Do not create or change any file in the
same turn as the plan — not with Write or Edit, not through Bash (`cat >`,
`sed -i`, `tee`, …), and not by running a generator (`php please make:*`
writes files)** unless the user's request explicitly pre-approves it (e.g.
"I approve your plan in advance", "go ahead without waiting"). Without such
words, the turn ends with the plan and a question.

### 4. Write

- Run the planned generator when `php` and `vendor/` exist, then replace the
  stub's body and bring it in line with the site's conventions (strict types,
  `final`, types, docblocks). Without them, write the same file by hand.
- Follow **Statamic PHP extensions** (inlined) for each kind. Use the
  facades (`Entry`, `Collection`, `User`), never read or write files under
  `content/` or the Stache directly.
- Do not register auto-registered classes in a provider. Add a provider line
  only for computed values, `allowQueryScope`, or a site whose
  `EventServiceProvider` lists its listeners.
- Do not put the new tag or modifier into a template unless the user named
  that template; give the usage snippet instead (templates are the
  `templates` skill).
- Write the test next to its closest sibling test, in the same style.
- Only change files that were in the plan.

### 5. Verify

- `php -l` on every new or changed PHP file, when `php` exists.
- When `vendor/` exists, run **only the new test** with the site's runner
  (`vendor/bin/pest <file>`, `vendor/bin/phpunit --filter=…`). Report the
  result. Otherwise report **"tests not run"** and why. Never report an
  unrun check as passed.
- Every field handle in the code exists in the blueprint; the handle in the
  usage snippet matches the class.

End with a summary: what was created and changed, how it is registered, the
usage snippet(s) in the site's template language, the test and its result,
and anything the user must still do (a `blueprints` change for a CP field,
`php artisan event:cache` or `optimize` on deploy, a static cache clear).

## Eloquent driver

No blanket stop: tags, scopes and computed values go through the query
builder and facades, and listeners fire on both drivers. It matters only
when:

- the plan needs a blueprint or collection change and those are stored in
  the database → that part is a Control Panel step; say so, write no YAML;
- a test needs saved content → use the site's database test setup
  (`RefreshDatabase` or what its tests use), not Stache files.

Mention the driver in the plan when it is installed.

## Out of scope

Phase 2, not yet covered (say so and offer to help without this workflow):
fieldtypes (Vue components and the Control Panel Vite build), actions,
widgets, dictionaries, custom routes and controllers, hooks, form
connectors. Never covered: installing or building addons (`make:addon`,
`composer require`), blueprint fields and collections (`blueprints`), page
templates and partials (`templates`), forms (`forms`), roles and groups
(`users`), new sites (`setup`).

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

<!-- source: skills/extend/references/extensions.md -->
### Statamic PHP extensions

Facts checked against the Statamic 6 docs and `statamic/cms` 6.x.

#### Generators and registration

| Kind | Generator | Folder (auto-registered) | Base class |
|---|---|---|---|
| Tag | `php please make:tag Events` | `app/Tags` | `Statamic\Tags\Tags` |
| Modifier | `php please make:modifier Money` | `app/Modifiers` | `Statamic\Modifiers\Modifier` |
| Query scope | `php please make:scope Featured` | `app/Scopes` | `Statamic\Query\Scopes\Scope` |
| CP filter | `php please make:filter Featured` | `app/Scopes` | `Statamic\Query\Scopes\Filter` |
| Listener | `php artisan make:listener SetEndDate --event=…` | `app/Listeners` (Laravel discovery) | none |
| Computed value | none | a service provider's `boot()` | none |

- `php please x` is `php artisan statamic:x`. Generators need `php` and the
  project's `vendor/`; they write a stub that still has to be filled in.
- Statamic registers every subclass of the base class found in
  `app/Tags`, `app/Modifiers`, `app/Scopes` (also `app/Actions`,
  `app/Fieldtypes`, `app/Widgets`, `app/Dictionaries`), **including
  sub-folders**. Do not register those again in a provider. A class outside
  these folders needs `ClassName::register()` in a provider's `boot()`.
- **Handle**: snake_case of the short class name (`UpcomingEvents` →
  `upcoming_events`), unless `protected static $handle = '…';`.
  `protected static $aliases = [...]` adds more names. Check that the handle
  does not collide with a core tag or modifier (`collection`, `nav`,
  `partial`, `form`, `user`, `upper`, `format`, `currency`, …) or an existing
  class.

#### Tags

- `{{ events }}` calls `index()`; `{{ events:upcoming }}` calls `upcoming()`
  (snake_case in the template, camelCase method); `wildcard($method)` catches
  `{{ events:anything }}`. Every public method is a tag.
- Parameters: `$this->params->get('key', $default)`, `->bool()`, `->int()`,
  `->float()`, `->explode('a|b')`. A parameter written `:key="var"` is
  resolved from the context. Context: `$this->context->get('title')`,
  `->value('field')` (augmented), `->raw('field')`.
- **Single tag**: return a string (or a bool for use in conditions).
- **Tag pair**: return an array or Collection; it becomes the context between
  the tags (the parent context is not available unless passed along). A list
  of items (a multi-dimensional array, or a Collection of entries) loops.
  Antlers sets `no_results` when the array is empty.
- **Blade**: for `as="events"` to work, return
  `$this->aliasedResult($items)`; Antlers aliases on its own. Use
  `$this->parse()`, not `Antlers::parse()`, to render the pair's content.
- Querying entries: `Statamic\Facades\Entry::query()->where('collection',
  'events')->where('starts_at', '>=', now())->orderBy('starts_at')->limit($n)->get()`.
  Add `->whereStatus('published')` so drafts and scheduled entries do not
  show (the `collection` tag does this by default; a raw query does not). Use the field handles from the blueprint.

Usage:

| | Antlers | Blade |
|---|---|---|
| Single | `{{ events:count }}` | `<s:events:count />` |
| Pair | `{{ events:upcoming limit="3" }} {{ title }} {{ /events:upcoming }}` | `<s:events:upcoming limit="3"> {{ $title }} </s:events:upcoming>` |
| Empty | `{{ if no_results }}…{{ /if }}` inside the pair | `<s:no_results>…</s:no_results>`, or `as="events"` with `@forelse` |
| Fluent | — | `Statamic::tag('events:upcoming')->limit(3)` / `->param('limit', 3)->fetch()` |

`<statamic:…>` works too. Multi-word parameters in the fluent form are
camelCase (`queryScope`).

#### Modifiers

- One method: `index($value, $params, $context)`; return the new value.
  `$params` is always an array (`{{ price | money:EUR }}` → `['EUR']`;
  Blade's single argument is cast to an array). Handle empty and
  non-scalar input without throwing — a modifier runs on every value it is
  given, including `null`.

| Antlers | Blade |
|---|---|
| `{{ price \| money }}`, `{{ price \| money:EUR }}` | `{{ Statamic::modify($price)->money() }}`, `->money('EUR')` |

Multi-word handles are camelCase in Blade (`format_price` →
`->formatPrice()`). Blade's `{{ }}` escapes; output that is HTML needs
`{!! !!}`. A `@php use function Statamic\View\Blade\{modify}; @endphp`
helper exists if the site already uses it.

#### Query scopes and filters

- Scope: `apply($query, $values)`; `$values` holds the tag's parameters
  (`{{ collection:events query_scope="featured" venue="hall" }}` → `$values['venue']`).
  Several scopes: `query_scope="featured|upcoming"`. `filter=` is an alias.
- Antlers `{{ collection:events query_scope="featured" }}`; Blade
  `<s:collection:events query_scope="featured">`; fluent
  `Statamic::tag('collection:events')->queryScope('featured')`.
- Programmatic use (`Entry::query()->featured([...])`) needs
  `Entry::allowQueryScope(Featured::class);` in a provider's `boot()`, and
  takes one array argument, not separate arguments. Only plan this when the
  request needs it in PHP.
- A scope can only filter on stored fields; computed values cannot be
  queried.
- Filter (Control Panel listing): `extends Filter` with `fieldItems()`
  (blueprint-style field config), `apply($query, $values)`,
  `badge($values)`, `visibleTo($key)` (`$key === 'entries' &&
  $this->context['collection'] === 'events'`), optional `autoApply()` and
  `public $pinned = true;`.

#### Computed values

```php
use Statamic\Facades\Collection;

Collection::computed('news', 'reading_time', function ($entry, $value) {
    return $value ?? max(1, (int) ceil(str_word_count(strip_tags((string) $entry->get('content'))) / 200));
});
```

- In a service provider's `boot()` (the site's `AppServiceProvider` unless it
  has a dedicated Statamic provider). One collection, an array of
  collections, or an array of `handle => closure`. Users:
  `Statamic\Facades\User::computed('handle', fn ($user, $value) => …)`.
- `$value` is a stored value under the same handle, so a stored value can
  override the computed one.
- Top-level only (not inside Replicator/Grid), and **not queryable**: no
  `where`, sort or scope on it. Cache slow work (Laravel `Cache`).
- Templates read it like a field: `{{ reading_time }}` / `{{ $reading_time }}`.
- To show it in the Control Panel the blueprint needs a field with the same
  handle and visibility `computed` (read-only, not saved). That is a
  `blueprints` change: offer it, do not make it here.

#### Event listeners

| Event | When | Notes |
|---|---|---|
| `Statamic\Events\EntrySaving` | Before an entry is written | Change `$event->entry` here; it is saved afterwards. Return `false` to cancel the save. |
| `EntrySaved` | After the save | Fires once per localization; `$event->isInitial()` is the one being saved. |
| `EntryCreating` / `EntryCreated` | New entries only | |
| `EntryDeleting` / `EntryDeleted` | | `EntryDeleting` can return `false`. |
| `FormSubmitted` / `SubmissionCreated` | Form posts | `$event->submission` |
| `TermSaved`, `AssetUploaded`, `UserSaved`, `GlobalVariablesSaved`, `NavTreeSaved` | | Same pattern |

- Never call `$entry->save()` on the event's own entry inside `EntrySaved`:
  it fires `EntrySaved` again (endless loop). Prefer `EntrySaving`; if the
  change has to happen after the save, use `$entry->saveQuietly()`.
- Check the collection first: `if ($event->entry->collectionHandle() !== 'events') { return; }`.
  Read fields with `$entry->get('end_date')`, write with
  `$entry->set('end_date', $value)`.
- **Registration**: Laravel 11+ discovers listeners in `app/Listeners` by the
  event type-hinted in `handle()` (or `__invoke`) — no registration line.
  A site with `app/Providers/EventServiceProvider.php` registers in its
  `$listen` array like its other listeners; a site that uses
  `Event::listen(...)` in a provider follows that. With
  `php artisan event:cache` / `optimize` in deploys the cache must be
  rebuilt after adding a listener.
- Slow work (HTTP calls, mail) goes in a queued listener
  (`implements ShouldQueue`) if the site has a queue.

#### Tests

- Statamic's own testing docs are for addons (`AddonTestCase`). In a site,
  follow the site's `tests/TestCase.php` and its existing tests.
- Pest: `tests/Pest.php` with `pest()->extend(...)` / `uses(...)`, or test
  files with `it()` / `test()` closures. PHPUnit: classes extending
  `Tests\TestCase` with `test_…` methods or `#[Test]`.
- Modifier: `expect((string) Statamic::modify(1234.5)->money())->toBe('€ 1.234,50');`
  (`Statamic\Statamic`); call `->fetch()` for a non-string result.
- Tag: `Statamic::tag('events:upcoming')->param('limit', 2)->fetch()`, or
  instantiate the class and call `setParameters([...])` / the method.
- Scope: build a query and call `(new Featured)->apply($query, [])`, or run
  the `collection` tag with `queryScope`.
- Listener: build an entry with `Entry::make()->collection('events')->data([...])`
  and call the listener's `handle(new EntrySaving($entry))` directly — no
  content is written. Tests that save content need the site's own setup
  (Stache fixtures or, on the Eloquent driver, the database).
- Run only the new test: `vendor/bin/pest tests/Unit/…Test.php` or
  `vendor/bin/phpunit --filter=…` (or the site's `composer test` script).

#### Static caching

With `config/statamic/static_caching.php` `strategy` set, a page's HTML is
cached, so a tag's output that depends on the time ("upcoming", "today") or
the visitor stays as it was when the page was cached. Say so in the plan and
offer `nocache` around the tag (`{{ nocache }}…{{ /nocache }}`, Blade
`<s:nocache>…</s:nocache>`) or cache invalidation rules.

<!-- END INLINED REFERENCES -->
