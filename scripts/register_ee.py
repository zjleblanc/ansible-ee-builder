#!/usr/bin/env python3
"""Create or update an AAP execution environment via the Platform Gateway API."""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request


def gateway_request(
    host: str,
    token: str,
    method: str,
    path: str,
    body: dict | None = None,
) -> dict | list | None:
    base = host.rstrip("/")
    if not base.startswith("http"):
        base = f"https://{base}"
    url = f"{base}{path}"
    data = None
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
        "Accept": "application/json",
    }
    if body is not None:
        data = json.dumps(body).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            raw = resp.read()
            if not raw:
                return None
            return json.loads(raw.decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"{method} {path} failed ({exc.code}): {detail}") from exc


def find_ee(host: str, token: str, name: str) -> dict | None:
    query = urllib.parse.urlencode({"name": name})
    payload = gateway_request(
        host, token, "GET", f"/api/controller/v2/execution_environments/?{query}"
    )
    results = (payload or {}).get("results") if isinstance(payload, dict) else None
    if not results:
        return None
    for item in results:
        if item.get("name") == name:
            return item
    return None


def find_credential_id(host: str, token: str, name: str) -> int | None:
    query = urllib.parse.urlencode({"name": name})
    payload = gateway_request(
        host, token, "GET", f"/api/controller/v2/credentials/?{query}"
    )
    results = (payload or {}).get("results") if isinstance(payload, dict) else None
    if not results:
        return None
    for item in results:
        if item.get("name") == name:
            return item.get("id")
    return None


def upsert_ee(
    host: str,
    token: str,
    name: str,
    image: str,
    description: str | None,
    pull: str | None,
    credential_name: str | None,
) -> dict:
    payload: dict = {
        "name": name,
        "image": image,
    }
    if description:
        payload["description"] = description
    if pull:
        payload["pull"] = pull

    if credential_name:
        cred_id = find_credential_id(host, token, credential_name)
        if cred_id is None:
            raise RuntimeError(
                f"credential not found on gateway: {credential_name!r}"
            )
        payload["credential"] = cred_id

    existing = find_ee(host, token, name)
    if existing:
        ee_id = existing["id"]
        result = gateway_request(
            host,
            token,
            "PATCH",
            f"/api/controller/v2/execution_environments/{ee_id}/",
            payload,
        )
        action = "updated"
    else:
        result = gateway_request(
            host,
            token,
            "POST",
            "/api/controller/v2/execution_environments/",
            payload,
        )
        action = "created"

    if not isinstance(result, dict):
        raise RuntimeError(f"unexpected response while EE was {action}")
    result["_action"] = action
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--name", required=True, help="Execution environment name")
    parser.add_argument("--image", required=True, help="Full image reference")
    parser.add_argument("--description", default=None)
    parser.add_argument("--pull", default=None)
    parser.add_argument(
        "--credential-name",
        default=None,
        help="Controller/Gateway credential name for pulling the image",
    )
    parser.add_argument(
        "--meta",
        type=argparse.FileType("r"),
        default=None,
        help="Optional meta.json from convert_ee_definition.py",
    )
    args = parser.parse_args(argv)

    host = os.environ.get("GATEWAY_HOST", "").strip()
    token = os.environ.get("GATEWAY_TOKEN", "").strip()
    if not host or not token:
        print("error: GATEWAY_HOST and GATEWAY_TOKEN are required", file=sys.stderr)
        return 1

    description = args.description
    pull = args.pull
    credential_name = args.credential_name
    if args.meta is not None:
        meta = json.load(args.meta)
        description = description or meta.get("description")
        pull = pull or meta.get("pull")
        credential_name = credential_name or meta.get("ee_reg_credential")

    try:
        result = upsert_ee(
            host=host,
            token=token,
            name=args.name,
            image=args.image,
            description=description,
            pull=pull,
            credential_name=credential_name,
        )
    except (RuntimeError, urllib.error.URLError, json.JSONDecodeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    print(
        json.dumps(
            {
                "action": result.get("_action"),
                "id": result.get("id"),
                "name": result.get("name"),
                "image": result.get("image"),
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
