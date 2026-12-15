# Changelog

## 2026-12-14 — Bump zjleblanc.kasa to 2.1.0 in ee-default

### ee-default

| Category | Action | Item | From | To |
|----------|--------|------|------|-----|
| Galaxy | update | `zjleblanc.kasa` | 2.0.0 | 2.1.0 |

## 2026-12-14 — Bump zjleblanc.kasa in ee-default

### ee-default

| Category | Action | Item | From | To |
|----------|--------|------|------|-----|
| Galaxy | update | `zjleblanc.kasa` | 1.1.0 | 2.0.0 |

## 2026-12-08 — Use definition basename in EE build matrix

### Changed

- GitHub Actions matrix jobs now key and display by definition basename (e.g. `ee-default.yml`) instead of `definitions/…`
- Push path filters no longer rebuild on workflow or helper-script-only changes

## 2026-12-08 — Bump galaxy collections in ee-default

### ee-default

| Category | Action | Item | From | To |
|----------|--------|------|------|-----|
| Galaxy | update | `ansible.controller` | 4.8.6 | 4.8.15 |
|  | update | `ansible.hub` | 1.1.0 | 1.1.2 |
|  | update | `ansible.netcommon` | 8.6.2 | 8.8.0 |
|  | update | `ansible.platform` | 2.7.20260812 | 2.7.20260930 |
|  | update | `ansible.utils` | 6.1.0 | 6.1.1 |
|  | update | `ansible.windows` | 3.8.0 | 3.9.2 |

## 2026-12-08 — Add ansible-lint to ee-default

### ee-default

| Category | Action | Item | From | To |
|----------|--------|------|------|-----|
| Python | add | `ansible-lint` | | |

## 2026-12-08 — Add pre-commit with secret scan and conventional commits

### Added

- Repository pre-commit config covering file hygiene, gitleaks, yamllint, ruff on helper scripts, GitHub workflow schema checks, and ansible-lint
- Conventional commit message enforcement via `commit-msg` hook
- Shared `.yamllint` companion config

### Changed

- Helper scripts under `scripts/` cleaned up so the new hooks pass (shebang executability, ruff/format, unused dependency)

## 2026-12-08 — Add standalone GitHub Actions EE build

### Added

- GitHub Actions workflow that converts changed `definitions/*.yml` files to ansible-builder v3, builds images, pushes to `quay.io/zleblanc/<name>`, and registers the EE via the AAP Platform Gateway API
- Converter and helper scripts for definition conversion, Galaxy server config (required RH Automation Hub token, optional Private Automation Hub, plus galaxy.ansible.com), and Gateway EE registration
- Secrets setup documentation for Quay, Red Hat registry, Automation Hub, optional PAH, and Gateway

### Changed

- Baked-in controller CLI config placeholders from `CONTROLLER_*` to `GATEWAY_*`
- README now points at the GitHub Actions secrets doc
