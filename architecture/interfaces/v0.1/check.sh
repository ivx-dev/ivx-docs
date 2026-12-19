#!/bin/sh
set -eu
cd "$(dirname "$0")"
out=$(mktemp -d)
trap 'rm -rf "$out"' EXIT
artheia parse component.art > "$out/parse.txt"
artheia check-addresses component.art
artheia gen-netgraph component.art --out "$out/graph.json"
artheia proto emit package.art --out "$out/schema" > "$out/files.txt"
protoc -I "$out/schema" --descriptor_set_out="$out/model.pb" "$out/schema/"*.proto
python3 -B check_contract.py "$out" > "$out/contract.lock"
diff -u contract.lock "$out/contract.lock"
python3 -B test_protocol.py "$out"
