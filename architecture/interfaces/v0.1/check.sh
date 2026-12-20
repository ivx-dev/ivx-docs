#!/bin/sh
set -eu
cd "$(dirname "$0")"
out=$(mktemp -d)
trap 'rm -rf "$out"' EXIT
python3 -m artheia.cli parse component.art > "$out/parse.txt"
python3 -m artheia.cli check-addresses component.art
python3 -m artheia.cli gen-netgraph component.art --out "$out/graph.json"
python3 -m artheia.cli proto emit package.art --out "$out/schema" > "$out/files.txt"
protoc -I "$out/schema" --descriptor_set_out="$out/model.pb" "$out/schema/"*.proto
python3 -B check_contract.py "$out" > "$out/contract.lock"
diff -u contract.lock "$out/contract.lock"
python3 -B test_protocol.py "$out"
