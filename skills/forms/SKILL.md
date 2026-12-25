---
name: forms
description: This skill should be used when the user asks to create or change a Statamic form — "create a newsletter signup form", "add a phone field to the contact form", "make the message field required", "email form submissions to sales@…", "store the submissions", "add a form to the contact page", "add a file upload to the form", "give the notification email a custom template", "submit the form without a page reload", "add live validation to the form", "add a captcha to the contact form", or Dutch phrasing such as "maak een contactformulier" or "voeg een veld toe aan het formulier" or "formulier versturen zonder te herladen". Applies to Statamic sites with Antlers or Blade templates.
---

# Statamic forms

Create and edit Statamic forms — config, blueprint, email and the front-end
template — **the way this project already does it**. Detect the existing forms
and follow them; never impose a structure.

The references this skill needs are inlined at the end of this file
(**Inlined references**); the sections named in bold below are there. Do not
read reference files from the plugin folder — they are all inlined.

## Workflow

### 1. Detect

Follow **Project detection** (inlined below)
completely before planning (Statamic version, template language, moved paths,
Eloquent driver, edition). Then read every existing form config, form blueprint and every
template that renders a form.

**Stop condition — Eloquent driver.** If the driver backs forms or blueprints,
stop and change **no files by any tool**. Explain why YAML edits would have no
effect and point to the Control Panel instead.

**Stop condition — Core edition.** Core allows one form. When the site runs
Core and already has a form, a new form follows the **Core stop** in
**Project detection §7**: say so, offer enabling Pro or extending the
existing form, and change no files until answered — even when pre-approved.
A request that **replaces** the existing form (deletes it and creates the
new one) is not a second form: no stop, delete the old form's two files.

### 2. Stop on real ambiguity

Ask, naming the options, and change no files (by any tool) until answered, when:

- More than one form could be meant ("add a field to the form").
- The requested form or field handle already exists — offer to extend it.
- Recipients, storage or fields are genuinely underspecified.

Prefer proposing a default over an open question. A pre-approved plan does not
clear real ambiguity.

### 3. Present the plan — hard gate

Present, before any edit: every file to modify or create, the exact YAML to add
or change, the template markup outline, and the conventions followed. Then
**stop and wait for approval — no Write, Edit or Bash writes in the same turn**
unless the request explicitly pre-approves it ("I approve your plan in
advance"). A YAML mistake breaks the Control Panel.

### 4. Write

- Minimal edits; keep existing order, indentation, comments and quote style.
- Forms (config, email, blueprint, templates): **Forms** below.
- YAML shapes: **Blueprint and fieldset YAML** below.
  Choosing a fieldtype: **Picking a fieldtype** below.

### 5. Verify

- Every touched YAML file parses (PHP with `vendor/autoload.php` and
  `Symfony\Component\Yaml\Yaml::parseFile()`, else `ruby -ryaml`, else `python3`
  with `yaml`).
- Config and blueprint handles match; every field in the blueprint is rendered
  by each template that lists fields by hand.
- Runtime, when `php` and `vendor/` exist:
  `php artisan tinker --execute='echo implode(",", \Statamic\Facades\Form::find("<handle>")->blueprint()->fields()->all()->keys()->all());'`
  (read-only). If it cannot run, report **"runtime check not run"** and why.

**Template review** — run it when this run wrote or changed a form
template, **or created a new form that an existing generic template renders**
(one that loops over the form's fields, so the new form needs no template of
its own). Any other YAML-only change skips it.
- Dispatch the read-only reviewer: Agent tool with
  `subagent_type: "statamic-kit:template-reviewer"`, giving the template
  path(s) — for a generic template, that template — the form blueprint path
  and the form handle.
- Fix small **must-fix** findings yourself, only in files that were in the
  approved plan, then dispatch the reviewer once more at most. Anything
  larger, or in another file, becomes a question for the user — never edit a
  file outside the plan.
- Never fix **Bad practice** items (weaknesses the template shares with the
  rest of the site): list them under a heading named exactly `Bad practice`
  for a site-wide decision.
- List the **should-fix** findings and suggestions and offer to apply them;
  do not apply them unasked.
- End the final reply with a **Template review** section: what the reviewer
  found, what you changed, the should-fix items you offer, and the
  `Bad practice` list — or that it came back clean. Never leave it out.

A failed check: show it, fix it, re-verify. Then summarise what changed and
where to find the form in the Control Panel.

## Out of scope

Editing or exporting submissions, and styling beyond the existing markup.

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

<!-- source: skills/forms/references/forms.md -->
### Forms

A form is a config plus a blueprint, and almost always a hand-written template.
Mirror the existing forms.

| Part | Default path | Holds |
|---|---|---|
| Config | `resources/forms/<handle>.yaml` | `title`, `honeypot` (field name), `store` (save submissions), `email:` list |
| Blueprint | `resources/blueprints/forms/<handle>.yaml` | The form's fields, with `validate:` rules |

Submissions are stored under `storage/forms/` — never edit them.

#### Email entries

Each item under `email:` sends one mail: `to` (required), optional `from`,
`reply_to` (often `'{{ email }}'`), `subject`, and `html` / `text` (view names) or
`markdown: true`. Copy the shape of existing entries.

Without `html` / `text` Statamic sends a plain list of every field.

#### Email templates

- **View names** in `html:` / `text:` use dot notation relative to
  `resources/views`, without extension: `html: emails.contact` →
  `resources/views/emails/contact.antlers.html` (or `.blade.php`). Follow the
  site's existing email views and folder; otherwise use `emails/<form>`, in the
  site's template language. `text:` is a plain-text view.
- **Variables:** every submitted field by handle (augmented: an `assets` field
  is an asset, checkboxes a list), a `fields` list (`display`, `handle`,
  `value`, `fieldtype`, `config`), plus `site_url`, `date`, `now`, `config`,
  `email_config` and global sets.
- **`message` is reserved.** Laravel puts its mail `Message` object in the
  view data as `message`, so `{{ message }}` / `{{ $message }}` never shows a
  field named `message`. Show that field through `fields` — Antlers
  `{{ fields }}{{ if handle == 'message' }}{{ value }}{{ /if }}{{ /fields }}`,
  Blade `collect($fields)->firstWhere('handle', 'message')['value'] ?? ''` —
  or loop over all `fields`. Say why in the plan. Renaming the field is the
  user's call: stored submissions keep the old handle.
- **Markdown mail** (`markdown: true`): the `html:` view must be **Blade**,
  wrapped in `<x-mail::message>` (with `<x-mail::panel>`,
  `<x-mail::button :url="…">`, `<x-mail::table>` as needed). **Do not indent**
  anything inside it: Laravel's Markdown parser renders a line indented four
  spaces or more as a code block. Write every line flush left, even nested
  components.

#### Fields

- Put front-end validation in `validate:` (`required`, `email`, `max:…`).
- Optional fields have no `required` rule.

#### Templates — update them, don't just mention them

Front-end forms usually list fields by hand. When adding a field, add its input
to every template that renders the form, matching the siblings exactly
(label, `old` value, error output). When creating a form, write a template in the
same style as the existing ones, including the success message, error output
and the honeypot input.

- **Antlers:** `{{ form:create in="<handle>" }} … {{ /form:create }}`, with
  `{{ old:<field> }}`, `{{ error:<field> }}`, `{{ if success }}`.
- **Blade:** follow the project's route — e.g. a `<form method="POST"
  action="{{ route('statamic.forms.submit', '<handle>') }}">` with `@csrf`, errors
  from `$errors->getBag('form.<handle>')`, success from
  `session('form.<handle>.success')`.

#### File uploads

**Pick the fieldtype by what happens to the file afterwards:**

| Fieldtype | Use when | What happens |
|---|---|---|
| `files` | The file only has to reach someone by email (a CV, an attachment) | Attached to the email, then **deleted**; a stored submission keeps no file. Held meanwhile on `file_uploads_disk` / `file_uploads_path` (`config/statamic/system.php`, default the private `local` disk) |
| `assets` | The file must be kept and seen in the Control Panel | Stored in an asset container: `container: <handle>` (must exist), optional `folder:` |

When the request does not say whether files are kept, propose `files`.
Personal uploads (CVs, IDs, photos of people) in an `assets` container on a
public disk are reachable by URL: say so in the plan and propose a private
container.

**Count, size and type — never `max:`/`min:` for size.** On upload fields
`max:` and `min:` count *files*, so `max:5120` allows 5120 files and limits
nothing.

| Want | Write |
|---|---|
| One file / up to N | `max_files: 1` / `max_files: N` (field config, not `validate:`) |
| Max size | `max_filesize:<kilobytes>` in `validate:` (5 MB = `max_filesize:5120`) |
| Min size | `min_filesize:<kilobytes>` |
| File types | `mimes:pdf,doc,docx` (or `mimetypes:application/pdf`); images: `image`, optionally `dimensions:…` |

**Email.** Add `attachments: true` to each `email:` entry that should carry
the uploads.

**Template.**

- The form tag (`{{ form:create }}`, `<s:form:create>`) adds
  `enctype="multipart/form-data"` itself once the form has an upload field. A
  hand-written `<form>` (Blade posting to `statamic.forms.submit`) does
  **not**: add `enctype="multipart/form-data"` or the upload never arrives.
- `<input type="file" name="<handle>">` for one file;
  `name="<handle>[]" multiple` for several. Add `accept=` matching the
  allowed types (`.pdf,.doc,.docx`, `image/*`). Label and error output like
  the sibling fields; there is no `old` value for a file.

#### Submitting without a page reload

Keep the normal form working without JavaScript (server-rendered errors and
success message stay); the script only improves it. Check how the layout
loads JavaScript (a `{{ vite }}` / `@vite` tag, `resources/js/app.js`) and
whether the site uses Alpine (`package.json`); say in the plan if the layout
loads no script at all.

**Plain AJAX (no Alpine, or the user wants no Precognition):**

- `fetch(form.action, { method: 'POST', body: new FormData(form), headers: {
  'X-Requested-With': 'XMLHttpRequest', Accept: 'application/json' } })`.
  Post the form's own `action` (the `/!/forms/` prefix is configurable in
  `config/statamic/routes.php`) and `FormData` from the form: it carries
  `_token`, `_params` (both required), the honeypot and any files. Without the
  header Statamic answers with a redirect, not JSON.
- **Success:** status 200, `{ success: true, submission_created, submission,
  redirect }`. A tripped honeypot also returns `success: true` (with
  `submission_created: false`) — show the thank-you message either way.
- **Validation error:** status **400**, `{ error: { <handle>: '<first
  message>' }, errors: ['<all messages>'] }`. **`error` is the per-field
  object, `errors` the flat list** — read field messages from `error`.
  `fetch` does not reject on a 400: branch on `response.status === 400` /
  `response.ok`, and treat other failures (network, 419 expired token, 500)
  as a general error.
- Clear old errors before each submit; put each message where the
  server-rendered error for that field goes, with the same markup.

**Precognition (live validation, site already uses Alpine):**

- Use Statamic's driver on the form tag: `{{ form:create in="<handle>"
  js="alpine_precognition" }}` (Blade: `<s:form:create … js="alpine_precognition">`).
  It builds the Alpine `$form('post', <action>, {…})` object under `form`,
  including the errors of a failed normal submit. Do **not** write your own
  `x-data="… $form(…)"` instead, and plain `js="alpine"` is not Precognition.
- Hand-written inputs: `x-model="form.<handle>"` and
  `@change="form.validate('<handle>')"`; errors from
  `form.invalid('<handle>')` / `form.errors.<handle>`.
- For submit-by-AJAX as well: `js="alpine_precognition:form:<component>"`
  with `@submit.prevent="submit"`, and an `Alpine.data('<component>', data =>
  ({ ...data, submit() { this.form.submit().then(() => this.form.reset()) } }))`.
- Install: `laravel-precognition-alpine` in `package.json`, then
  `import Precognition from 'laravel-precognition-alpine'` and
  `Alpine.plugin(Precognition)` **before** `Alpine.start()`. Tell the user to
  run `npm install` and rebuild assets.

#### Spam protection and captchas

Keep the honeypot in every case; a captcha adds to it.

Statamic has no built-in captcha. Use an addon — **never hand-write captcha
verification** (no own listener, middleware or `siteverify` call), and never
create a config file that may already exist in the real project
(`config/services.php`): add to it, or use the addon's own config.

1. **Detect** in `composer.lock` / `composer.json`: `aryehraber/statamic-captcha`
   (reCAPTCHA v2, hCaptcha, Cloudflare Turnstile, ALTCHA) is the common one;
   follow any other captcha addon the site already uses the same way.
2. **Addon installed:** read `config/captcha.php`. A form is verified only
   when its handle is in `forms` (or `forms` is `'all'`) — **add every new
   protected form's handle**, or its captcha is never checked. Copy the
   template markup of a form that already has the captcha.
3. **No addon:** propose `aryehraber/statamic-captcha` in the plan. Steps:
   `composer require aryehraber/statamic-captcha` (run it only when the
   environment can; otherwise tell the user), then `php please vendor:publish
   --tag=captcha-config` or write `config/captcha.php`:
   `'service' => env('CAPTCHA_SERVICE', '<Turnstile|Recaptcha|Hcaptcha|Altcha>')`,
   `'sitekey' => env('CAPTCHA_SITEKEY', '')`,
   `'secret' => env('CAPTCHA_SECRET', '')`, `'forms' => ['<handle>']`.
   Add the env names (empty) to `.env.example` if the site has one. **Never
   invent keys**: tell the user to create them (Cloudflare dashboard for
   Turnstile, Google reCAPTCHA admin, hCaptcha dashboard) and set
   `CAPTCHA_SITEKEY` / `CAPTCHA_SECRET` in `.env`.
4. **Templates:** `{{ captcha:head }}` in the layout's `<head>` (once);
   inside the form tag `{{ captcha }}` plus the error like the other fields:
   Antlers `{{ if error:captcha }}…{{ error:captcha }}…{{ /if }}`; Blade
   `<s:captcha />` / `<s:captcha:head />` and
   `$errors->getBag('form.<handle>')->first('captcha')`. Shared form
   templates: wrap it in `{{ if {captcha:is_enabled form="<handle>"} }}`.
   AJAX submissions carry the token in `FormData` automatically.

<!-- source: skills/blueprints/references/blueprint-yaml.md -->
### Blueprint and fieldset YAML

#### Follow the file's own shape

Statamic accepts more than one shape. Match the file being edited, never convert:

- **Tabs and sections** (Statamic 4+ default, used by the CP):
  ```yaml
  title: Page
  tabs:
    main:
      display: Main
      sections:
        -
          display: Optional heading    # optional
          fields:
            -
              handle: title
              field:
                type: text
                display: Title
  ```
- **Flat** `fields:` at the top level (older or hand-written blueprints, and all
  fieldsets).
- Fields are always a **list** of `{handle, field}` / `{import}` entries in
  blueprints and replicator/bard sets. The **map** form keyed by handle
  (`fields: { title: { type: text } }`, seen in older docs) is legacy and only
  normalised for fieldsets — never write it into a blueprint or a set.

Indentation: two spaces. CP-written files put `-` on its own line before each
list item; keep that if the file does.

#### Three ways to declare a field

| Form | YAML | Use when |
|---|---|---|
| Inline | `- handle: x` + `field: { type: …, … }` | A one-off field. |
| Reference | `- handle: x` + `field: <fieldset>.<field>` (+ optional `config:` overrides) | Reuse one field from a fieldset. |
| Import | `- import: <fieldset>` (+ optional `prefix: <prefix>_`) | Pull in all of a fieldset's fields. Use `prefix` when importing the same fieldset twice or to avoid handle clashes. |

A field's `config:` override applies to references only, not to inline fields.

#### Fieldset file shape

```yaml
title: 'SEO'
fields:
  -
    handle: meta_title
    field:
      type: text
      display: 'Meta title'
```

File name = handle: `resources/fieldsets/seo.yaml` is imported as `import: seo`.

#### Extracting repeated fields into a fieldset

1. Copy the fields **verbatim** (every option: `character_limit`, `validate`,
   `instructions`, labels) into `resources/fieldsets/<handle>.yaml`.
2. Replace the inline fields in **every** blueprint that had them with one
   `- import: <handle>` at the same position.
3. Keep handles unchanged (no `prefix`) so existing content still maps.
4. Verify each blueprint still exposes the same field handles (runtime check).

#### Minimal-edit rules

- Insert; don't rewrite. Untouched lines stay byte-identical.
- Keep comments, blank lines, key order and quote style (`'single'`, `"double"`
  or bare) as found.
- Quote a value when it contains `:`, `#`, a leading special character, or is a
  YAML boolean-ish word (`yes`, `no`, `on`, `off`).

<!-- source: skills/blueprints/references/fieldtypes.md -->
### Picking a fieldtype

Prefer the fieldtypes and options sibling fields already use (same asset
`container`, same Bard `buttons`, same `mode`). This table is the fallback.

| Need | Fieldtype | Key options |
|---|---|---|
| Short text, heading, label | `text` | `character_limit`, `placeholder`, `input_type` |
| Plain multi-line text | `textarea` | `character_limit` |
| Rich text | `bard` | `buttons`, `save_html`, `sets` |
| Markdown | `markdown` | — |
| Whole number / decimal | `integer` / `float` | `min`, `max` (hours, counts, prices: never `text`) |
| Yes/no | `toggle` | `default` |
| One of a few options | `select`, `button_group`, `radio` | `options`, `default` |
| Several options | `checkboxes`, `select` with `multiple: true` | `options` |
| URL or internal link | `link` | `collections` |
| Image or file | `assets` | `container`, `max_files`, `mode`, `folder` |
| Repeating rows of the same fields (FAQ items, links) | `grid` | `fields`, `min_rows`, `max_rows`, `mode`, `add_row` |
| Repeating mixed blocks | `replicator` | `sets` (see **Page builders**) |
| A named group of fields | `group` | `fields` |
| Date / date-time | `date` | `time_enabled`, `mode` |
| Link to entries | `entries` | `collections`, `max_items`, `mode` |
| Link to taxonomy terms | `terms` | `taxonomies`, `max_items` (omit for many), `mode`, `create` |
| Slug | `slug` | `from` |

`required: true` marks a field required in the CP; `validate:` takes Laravel
rules. Copy the project's habit — some sites use both.

<!-- END INLINED REFERENCES -->
