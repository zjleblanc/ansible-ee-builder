# GitHub Actions secrets for EE builds

The [Build Execution Environment](../.github/workflows/build-ee.yml) workflow builds changed `definitions/*.yml` files with ansible-builder, pushes images to `quay.io/zleblanc/<name>`, and registers the execution environment through the AAP Platform Gateway API.

Configure these repository secrets under **Settings → Secrets and variables → Actions**.

## Required secrets

| Secret | Used for |
| --- | --- |
| `QUAY_USERNAME` | Quay.io username or robot account name for push |
| `QUAY_PASSWORD` | Quay.io password or robot token |
| `RH_REGISTRY_USERNAME` | Red Hat registry service-account username (`registry.redhat.io`) |
| `RH_REGISTRY_PASSWORD` | Red Hat registry service-account password/token |
| `RH_AH_TOKEN` | Red Hat Automation Hub token for certified collections |
| `GATEWAY_HOST` | AAP Platform Gateway hostname (prefer hostname only; see below) |
| `GATEWAY_TOKEN` | OAuth token for Gateway/Controller API access |

## Optional secrets

| Secret | Used for |
| --- | --- |
| `PAH_TOKEN` | Private Automation Hub token (must be set together with `PAH_URL`) |
| `PAH_URL` | Private Automation Hub galaxy API URL (must be set together with `PAH_TOKEN`) |

## Galaxy server order

At build time the workflow writes an `ansible.cfg` with this server list:

1. `automation_hub` → `https://console.redhat.com/api/automation-hub/content/published/` (auth: `RH_AH_TOKEN`)
2. `private_hub` → `PAH_URL` (only when both `PAH_TOKEN` and `PAH_URL` are set)
3. `galaxy` → `https://galaxy.ansible.com/` (public content; no token)

The job fails early if `RH_AH_TOKEN` is missing.

## Setup guides

### Quay.io robot account

1. In Quay, open the `zleblanc` organization (or your user).
2. Create repositories matching each EE `name` (for example `ee-default`), or ensure the robot can create them.
3. Create a robot account with write access to those repositories.
4. Store the robot name as `QUAY_USERNAME` and the token as `QUAY_PASSWORD`.

Images are published as:

- `quay.io/zleblanc/<name>:<short-sha>`
- `quay.io/zleblanc/<name>:latest`

### Red Hat registry (`registry.redhat.io`)

1. Log in to [Red Hat Hybrid Cloud Console](https://console.redhat.com/).
2. Create or open a registry service account.
3. Store the username/password as `RH_REGISTRY_USERNAME` / `RH_REGISTRY_PASSWORD`.

These credentials pull base images such as `ansible-automation-platform-27/ee-minimal-rhel9`.

### Red Hat Automation Hub token

1. Open [Automation Hub](https://console.redhat.com/ansible/automation-hub/) (Hybrid Cloud Console).
2. Create an API token.
3. Store it as `RH_AH_TOKEN`.

This is required for certified collections during the build.

### Private Automation Hub (optional)

1. Create a token in your Private Automation Hub.
2. Set `PAH_URL` to the galaxy API base URL (for example `https://pah.example.com/api/galaxy/`).
3. Set `PAH_TOKEN` to that token.

If only one of the two is set, the workflow fails.

### AAP Platform Gateway

1. Create an OAuth token for a user that can manage execution environments (and read credentials by name).
2. Set `GATEWAY_HOST` to the gateway hostname **without** a scheme.
3. Set `GATEWAY_TOKEN` to the OAuth token.

Example:

```text
GATEWAY_HOST=aap.example.com
GATEWAY_TOKEN=oauth-token-value
```

Prefer `aap.example.com` over `https://aap.example.com`. Registration still works if you include `https://` (it is normalized), but the value is also baked into `controller_cli.cfg` as the CLI `host`, which expects a hostname.

The workflow:

- Optionally substitutes `GATEWAY_HOST` / `GATEWAY_TOKEN` into baked-in `files/*/controller_cli.cfg` before build.
- Creates or updates the Controller EE resource via `/api/controller/v2/execution_environments/`.
- Resolves `ee_reg_credential` from the definition (typically `Automation Hub Container Registry`) by name; that credential must already exist.

## Trigger behavior

- **Push** to paths under `definitions/` builds only the changed definition files.
- Changes to the workflow, converter/helper scripts, or `files/` rebuild **all** definitions.
- **workflow_dispatch** builds one definition (basename input) or all definitions when the input is empty.
