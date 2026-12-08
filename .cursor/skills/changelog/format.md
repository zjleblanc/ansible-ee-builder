# EE changelog format

Extractable conventions for `CHANGELOG.md` entries that touch `definitions/`.

## Entry skeleton

One markdown table per EE. Rows are **grouped by Category** in fixed order (Foundational → Galaxy → Python → System → Build). Omit categories with no changes. Omit `### Repo` when the batch is EE-only.

```markdown
## YYYY-MM-DD — Brief summary naming the EE(s)

### <ee-name>

| Category | Action | Item | From | To |
|----------|--------|------|------|-----|
| Foundational | update | base_image | `old-ref` | `new-ref` |
| Galaxy | update | `community.general` | 12.0.0 | 13.3.0 |
|  | add | `zjleblanc.kasa` | | 1.1.0 |
|  | remove | `infra.aap_utilities` | 2.3.0 | |
| Python | update | `ansible-core` | 2.18.10 | 2.18.15 |
|  | add | `openai` | | >=1.0.0 |
| System | add | `python3.12-devel` | | |
| Build | update | prepend_base | | seed python3.12 ensurepip / pip upgrade |

### <other-ee> (new)

| Category | Action | Item | From | To |
|----------|--------|------|------|-----|
| Foundational | add | base_image | | `registry.redhat.io/…:tag` |
|  | add | description | | network automation EE |
| Galaxy | add | `ansible.netcommon` | | 8.6.2 |
|  | add | `cisco.ios` | | 11.0.0 |
| Python | add | `jmespath` | | |
| Build | add | build_files | | `files/ee-network` → `configs` |

### Repo

### Changed
- …
```

## Table columns (required)

| Column | Content |
|--------|---------|
| **Category** | First row of a group: `Foundational`, `Galaxy`, `Python`, `System`, or `Build`. Continuation rows in the same group: leave **blank** (inherits the last non-empty Category above). |
| **Action** | Exactly one of: `add`, `update`, `remove` |
| **Item** | Dependency FQCN/name, foundational field, or build area (backtick packages/collections) |
| **From** | Prior version, constraint, image ref, or short prior detail; leave empty for pure adds |
| **To** | New version, constraint, image ref, or short new detail; leave empty for pure removes |

Do not invent versions. Copy pins/constraints from the definition (`1.2.3`, `==2.18.15`, `>=1.0.0`). Use `unpinned` in **From** when a previously bare requirement gains a pin.

## Grouping rules

1. Sort rows into category blocks in this order: Foundational, Galaxy, Python, System, Build.
2. Write the category name **only on the first row** of each block; leave Category empty on following rows in that block.
3. Within a category, prefer `remove`, then `update`, then `add` (optional but keeps diffs scannable).
4. Never interleave categories (all Galaxy rows contiguous, etc.) — blank Category only continues the open group.
5. One logical change per row — no combined “updated X and Y” cells.

## Item values by category

| Category | Item examples |
|----------|---------------|
| Foundational | `base_image`, `description`, `pull`, `ee_reg_credential`, `options.package_manager_path` |
| Galaxy | `` `community.general` `` (FQCN, backticked) |
| Python | `` `ansible-core` ``, `` `beautifulsoup4` `` (includes `ansible_core` / `ansible_runner` deps) |
| System | `` `python3.12-devel` `` (package name only; drop `[platform:rpm]` noise unless it matters) |
| Build | `build_args`, `build_items`, `build_files`, `prepend_base`, `prepend_final`, `append_final`, `files` |

## Build / foundational detail

Put the substantive before/after (or new-only) text in **From** / **To**. Summarize intent — do not dump full `RUN` blocks unless the user asks.

| Action | From | To |
|--------|------|-----|
| update base_image | `` `old-ref` `` | `` `new-ref` `` |
| add base_image (new EE) | _(empty)_ | `` `new-ref` `` |
| update prepend_base | _(empty or brief old)_ | `seed python3.12 ensurepip` |
| update files | `CONTROLLER_*` | `GATEWAY_*` in `controller_cli.cfg` |

## New EE

Mark the heading `### <ee-name> (new)`. Use Action `add` for every row; leave **From** empty; put versions and identity values in **To**.

## YAML → category map

| Definition path | Category |
|-----------------|----------|
| `base_image` | Foundational |
| `name`, `description`, `pull`, `ee_reg_credential` | Foundational |
| `options` | Foundational |
| `dependencies.galaxy` | Galaxy |
| `dependencies.python` | Python |
| `dependencies.ansible_core` | Python |
| `dependencies.ansible_runner` | Python |
| `dependencies.system` | System |
| `build_args`, `build_items`, `build_files`, `build_steps` | Build |
| `files/<ee-name>/` (repo paths referenced by the EE) | Build |

Top-level wrapper keys (`ee_definitions`, EE map key) are not changelog material unless they rename the EE — then use Foundational / Item `name` with From/To.

## Extraction cheatsheet

| Need | How |
|------|-----|
| One EE | table under that `### <ee-name>` |
| Category filter | start at the row whose Category is `Galaxy` (etc.); include following rows until the next non-empty Category |
| Version bumps only | Action `update` + non-empty From/To |
| New deps | Action `add` |
| Removals | Action `remove` |
| Image changes | Category `Foundational`, Item `base_image` |
| Build edits | Category `Build` (plus blank-Category rows until the next labeled category) |

Blank Category cells inherit the nearest non-empty Category above — treat that as the group label when parsing.

## Non-EE fallback

When the change batch has **no** `definitions/` or EE `files/` edits, use the repo’s existing Keep a Changelog body (`### Added` / `### Changed` / `### Fixed`) under `## YYYY-MM-DD — Brief summary` — do not invent empty EE tables.
