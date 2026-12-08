#!/usr/bin/env python3
"""Convert a custom definitions/*.yml EE definition to ansible-builder v3 format."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import yaml


def load_definition(path: Path) -> dict:
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or "ee_definitions" not in data:
        raise ValueError(f"{path}: missing top-level ee_definitions")

    defs = data["ee_definitions"]
    if not isinstance(defs, dict) or len(defs) != 1:
        raise ValueError(f"{path}: expected exactly one entry under ee_definitions")

    key, definition = next(iter(defs.items()))
    if not isinstance(definition, dict):
        raise ValueError(f"{path}: ee_definitions.{key} must be a mapping")
    if "name" not in definition:
        raise ValueError(f"{path}: ee_definitions.{key} missing required 'name'")
    if "base_image" not in definition:
        raise ValueError(f"{path}: ee_definitions.{key} missing required 'base_image'")
    return definition


def to_absolute_src(repo_root: Path, src: str) -> str:
    src_path = Path(src)
    if src_path.is_absolute():
        return str(src_path)
    return str((repo_root / src_path).resolve())


def build_execution_environment(definition: dict, repo_root: Path) -> dict:
    ee: dict = {
        "version": 3,
        "images": {
            "base_image": {
                "name": definition["base_image"],
            }
        },
    }

    dependencies = definition.get("dependencies")
    if dependencies:
        ee["dependencies"] = dependencies

    options = definition.get("options")
    if options:
        ee["options"] = options

    build_files = definition.get("build_files") or []
    if build_files:
        ee["additional_build_files"] = [
            {
                "src": to_absolute_src(repo_root, item["src"]),
                "dest": item["dest"],
            }
            for item in build_files
        ]

    build_steps = definition.get("build_steps")
    if build_steps:
        ee["additional_build_steps"] = build_steps

    return ee


def build_meta(definition: dict) -> dict:
    meta = {
        "name": definition["name"],
        "description": definition.get("description"),
        "pull": definition.get("pull"),
        "ee_reg_credential": definition.get("ee_reg_credential"),
        "build_args": definition.get("build_args") or {},
    }
    return {k: v for k, v in meta.items() if v is not None}


def convert(definition_path: Path, output_dir: Path, repo_root: Path) -> Path:
    definition = load_definition(definition_path)
    name = definition["name"]
    target = output_dir / name
    target.mkdir(parents=True, exist_ok=True)

    ee_doc = build_execution_environment(definition, repo_root)
    ee_path = target / "execution-environment.yml"
    with ee_path.open("w", encoding="utf-8") as fh:
        yaml.safe_dump(ee_doc, fh, default_flow_style=False, sort_keys=False)

    meta = build_meta(definition)
    meta_path = target / "meta.json"
    meta_path.write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")

    return target


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Convert definitions/*.yml to ansible-builder v3 + meta.json"
    )
    parser.add_argument(
        "definition",
        type=Path,
        help="Path to a definitions/*.yml file",
    )
    parser.add_argument(
        "-o",
        "--output-dir",
        type=Path,
        default=Path(".ee-build"),
        help="Directory for converted build contexts (default: .ee-build)",
    )
    parser.add_argument(
        "--repo-root",
        type=Path,
        default=None,
        help="Repository root for resolving relative build_files src paths",
    )
    args = parser.parse_args(argv)

    definition_path = args.definition.resolve()
    if not definition_path.is_file():
        print(f"error: definition not found: {definition_path}", file=sys.stderr)
        return 1

    repo_root = (args.repo_root or definition_path.parents[1]).resolve()
    try:
        target = convert(definition_path, args.output_dir.resolve(), repo_root)
    except (OSError, ValueError, yaml.YAMLError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    print(target)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
