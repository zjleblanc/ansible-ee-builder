---
name: changelog
description: Document new or changed Ansible execution environments under definitions/ in CHANGELOG.md with granular galaxy, python, system, build, and foundational entries (versions included). Use when the user asks for a changelog entry, release note, or to document EE definition changes before committing.
---

# EE definition changelog

Document pending EE work in `CHANGELOG.md`. Do not commit unless the user explicitly asks.

## Workflow

1. **Gather EE diffs**
   - Run `git status` and `git diff` (staged and unstaged), focusing on `definitions/*.yml` and companion `files/<ee-name>/` paths.
   - For each changed definition, compare against `HEAD` (or the prior committed version). Treat a new `definitions/<name>.yml` as a **new EE**.
   - Skim `git log -8 --oneline` for commit-message tone.
   - Use conversation context for intent the diff alone may not show.

2. **Classify every change** into exactly one category (see [format.md](format.md) for YAML → category map):

   | Category | What belongs here |
   |----------|-------------------|
   | **Foundational** | `base_image`, EE `name`/`description`/`pull`/`ee_reg_credential`, `options` |
   | **Galaxy** | `dependencies.galaxy` collections (name + version) |
   | **Python** | `dependencies.python`, `ansible_core`, `ansible_runner` |
   | **System** | `dependencies.system` packages |
   | **Build** | `build_args`, `build_items`, `build_files`, `build_steps`, and companion files under `files/<ee>/` |

3. **Draft the entry** using the extractable table format in [format.md](format.md).
   - Header: `## YYYY-MM-DD — Brief summary` (outcome-focused; name the EE(s) when the batch is EE-scoped).
   - One `### <ee-name>` section per affected EE; mark new EEs as `### <ee-name> (new)`.
   - Under each EE, a single markdown table with columns `Category | Action | Item | From | To`.
   - Group rows by category in order: Foundational → Galaxy → Python → System → Build (skip empty categories).
   - Label Category on the **first row only** of each group; leave it blank on continuation rows.
   - Put versions in **From** / **To** whenever present in the definition (or inferable from the diff).
   - Insert **newest first** after the `# Changelog` title.
   - **Same day, different batch:** new header with a different summary — do not merge unrelated work into an existing same-day section.

4. **Non-definition changes** in the same batch (CI, docs, scripts, pre-commit): append a trailing `### Repo` section with Keep a Changelog bullets (`Added` / `Changed` / `Fixed`), or put them in a separate dated entry if unrelated to the EE update.

5. **Commit message**
   - One line, plain text — **no markdown**.
   - Match `git log` style (this repo uses conventional commits).
   - Align with the changelog header summary.
   - Suggest only; do not run `git commit` unless asked.

6. **Deliver**
   - Confirm `CHANGELOG.md` was updated (or show the draft if text-only was requested).
   - Give the commit message on its own line, copy-paste ready.

## Diff checklist

For each `definitions/*.yml` change, verify you covered:

- [ ] New vs existing EE called out in the `###` heading
- [ ] `base_image` / options → Foundational (full image ref, including tag/digest)
- [ ] Collection add/update/remove with versions → Galaxy
- [ ] Pip requirement add/update/remove with pins/constraints → Python
- [ ] RPM/system package add/update/remove → System
- [ ] build_* keys and `files/<ee>/` content → Build
- [ ] No silent omissions of version bumps (even when only the pin changed)

## Additional resources

- Table columns, grouping rules, and YAML field map: [format.md](format.md)
