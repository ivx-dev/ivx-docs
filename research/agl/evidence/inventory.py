"""Reproduce the Vimba Pi 4 package ledger from two pinned, local AGL artifacts."""

import csv
import hashlib
import json
import sys
from pathlib import Path


def checked(path, expected):
    data = Path(path).read_bytes()
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError(f"{path} does not match the reviewed AGL snapshot")
    return data


def inventory(manifest, spdx):
    graph = json.loads(spdx)["@graph"]
    nodes = {node["spdxId"]: node for node in graph if "spdxId" in node}
    packages = {}
    recipes = {}
    licenses = {}
    for node in graph:
        if node.get("software_primaryPurpose") == "install":
            key = node["name"]
            if key in packages:
                raise ValueError(f"Ambiguous package {key}")
            packages[key] = node["spdxId"]
        if node.get("relationshipType") == "generates":
            for output in node["to"]:
                recipes[output] = nodes[node["from"]]
        if node.get("relationshipType") == "hasDeclaredLicense":
            license_id, = node["to"]
            licenses[node["from"]] = nodes[license_id]["simplelicensing_licenseExpression"]

    yield ("package", "arch", "version", "recipe", "layer", "declared_license")
    for line in manifest.decode().splitlines():
        name, arch, version = line.split()
        pkg = packages[name]
        recipe = recipes[pkg]
        layer = json.loads(recipe["software_sourceInfo"])["FILE_LAYERNAME"]
        yield (name, arch, version, recipe["name"], layer, licenses[pkg])


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Usage: python3 inventory.py IMAGE.manifest IMAGE.spdx.json")
    manifest = checked(sys.argv[1], "eae2f58aa200ca0da805a78a2c7437f688f891b88025e610f85d0f4e06712a6d")
    spdx = checked(sys.argv[2], "7fb59bcc0431d08e6542c8500ad8446ce68d67d4db5a3c4cdaa4855562fce2b1")
    csv.writer(sys.stdout, lineterminator="\n").writerows(inventory(manifest, spdx))
