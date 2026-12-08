#!/usr/bin/env python3
"""Write ansible.cfg galaxy server list for EE builds and wire it into an EE file."""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

import yaml

RH_AH_URL = "https://console.redhat.com/api/automation-hub/content/published/"
RH_AH_AUTH_URL = (
    "https://sso.redhat.com/auth/realms/redhat-external/protocol/openid-connect/token"
)
GALAXY_URL = "https://galaxy.ansible.com/"
GALAXY_CFG_DEST = "configs"
GALAXY_CFG_COPY = "COPY _build/configs/ansible.cfg /etc/ansible/ansible.cfg"


def write_config(
    output: Path,
    rh_ah_token: str,
    pah_token: str | None,
    pah_url: str | None,
) -> list[str]:
    servers = ["automation_hub"]
    lines = [
        "[galaxy]",
        "server_list = {server_list}",
        "",
        "[galaxy_server.automation_hub]",
        f"url = {RH_AH_URL}",
        f"auth_url = {RH_AH_AUTH_URL}",
        f"token = {rh_ah_token}",
        "",
    ]

    if pah_token or pah_url:
        if not (pah_token and pah_url):
            raise ValueError(
                "PAH_TOKEN and PAH_URL must both be set when using private hub"
            )
        servers.append("private_hub")
        lines.extend(
            [
                "[galaxy_server.private_hub]",
                f"url = {pah_url.rstrip('/')}/",
                f"token = {pah_token}",
                "",
            ]
        )

    servers.append("galaxy")
    lines.extend(
        [
            "[galaxy_server.galaxy]",
            f"url = {GALAXY_URL}",
            "",
        ]
    )

    rendered = "\n".join(lines).format(server_list=",".join(servers))
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(rendered, encoding="utf-8")
    return servers


def inject_into_ee(ee_path: Path, ansible_cfg: Path) -> None:
    """Ensure the EE definition copies ansible.cfg before galaxy installs."""
    ee = yaml.safe_load(ee_path.read_text(encoding="utf-8")) or {}
    build_files = list(ee.get("additional_build_files") or [])
    cfg_entry = {"src": str(ansible_cfg.resolve()), "dest": GALAXY_CFG_DEST}
    build_files = [
        item
        for item in build_files
        if not (
            isinstance(item, dict)
            and str(item.get("dest", "")).rstrip("/") == GALAXY_CFG_DEST
            and str(item.get("src", "")).endswith("ansible.cfg")
        )
    ]
    build_files.append(cfg_entry)
    ee["additional_build_files"] = build_files

    steps = dict(ee.get("additional_build_steps") or {})
    prepend_galaxy = list(steps.get("prepend_galaxy") or [])
    if GALAXY_CFG_COPY not in prepend_galaxy:
        prepend_galaxy.insert(0, GALAXY_CFG_COPY)
    steps["prepend_galaxy"] = prepend_galaxy
    ee["additional_build_steps"] = steps

    with ee_path.open("w", encoding="utf-8") as fh:
        yaml.safe_dump(ee, fh, default_flow_style=False, sort_keys=False)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=Path("ansible.cfg"),
        help="Path to write ansible.cfg (default: ./ansible.cfg)",
    )
    parser.add_argument(
        "--ee-file",
        type=Path,
        default=None,
        help="Optional execution-environment.yml to inject galaxy ansible.cfg copy steps",
    )
    args = parser.parse_args(argv)

    rh_ah_token = os.environ.get("RH_AH_TOKEN", "").strip()
    if not rh_ah_token:
        print("error: RH_AH_TOKEN is required", file=sys.stderr)
        return 1

    pah_token = os.environ.get("PAH_TOKEN", "").strip() or None
    pah_url = os.environ.get("PAH_URL", "").strip() or None

    try:
        servers = write_config(args.output, rh_ah_token, pah_token, pah_url)
        if args.ee_file is not None:
            if not args.ee_file.is_file():
                raise ValueError(f"EE file not found: {args.ee_file}")
            inject_into_ee(args.ee_file, args.output)
    except (OSError, ValueError, yaml.YAMLError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    msg = f"wrote {args.output} with servers: {', '.join(servers)}"
    if args.ee_file is not None:
        msg += f"; injected into {args.ee_file}"
    print(msg)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
