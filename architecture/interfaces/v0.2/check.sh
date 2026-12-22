#!/bin/sh
# Profile v0.2: generate and compare the lock; the oracle with one regression test
# per ruling; the mutation check; D4 on a graph without the grant route; D4a on
# the Grants interface of c0f2176; and each defect the rulings fix, shown on v0.1.
set -eu
cd "$(dirname "$0")"
out=$(mktemp -d)
trap 'rm -rf "$out"' EXIT
gen() { # <directory with package.art and component.art> <output directory>
  mkdir -p "$2"
  python3 -m artheia.cli parse "$1/component.art" > "$2/parse.txt"
  python3 -m artheia.cli check-addresses "$1/component.art"
  python3 -m artheia.cli gen-netgraph "$1/component.art" --out "$2/graph.json"
  python3 -m artheia.cli proto emit "$1/package.art" --out "$2/schema" > "$2/files.txt"
  protoc -I "$2/schema" --descriptor_set_out="$2/model.pb" "$2/schema/"*.proto
}
gen . "$out/v02"
python3 -B check_contract.py "$out/v02" > "$out/v02/contract.lock"
diff -u contract.lock "$out/v02/contract.lock"
python3 -B test_protocol.py "$out/v02"
python3 -B mutate.py "$out/v02"

mkdir -p "$out/variant/src"
cp package.art "$out/variant/src/"
grep -v 'connect policy.service to radio.grant' component.art > "$out/variant/src/component.art"
if grep -q 'policy.service' "$out/variant/src/component.art"; then echo "D4 variant still routes policy.service" >&2; exit 1; fi
gen "$out/variant/src" "$out/variant"
IVX_NEGATIVE_VARIANT=D4 python3 -B test_protocol.py "$out/variant" -k test_d4_

# D4a negative: the Grants interface as c0f2176 had it, carrying BindingWithdrawn,
# which then rides two connections.
mkdir -p "$out/d4a/src"
cp component.art "$out/d4a/src/"
sed 's/    data GrantWithdrawn withdrawn/    data BindingWithdrawn withdrawn/' package.art > "$out/d4a/src/package.art"
if cmp -s package.art "$out/d4a/src/package.art"; then echo "D4a variant unchanged" >&2; exit 1; fi
gen "$out/d4a/src" "$out/d4a"
IVX_NEGATIVE_VARIANT=D4A python3 -B test_protocol.py "$out/d4a" -k test_d4a

gen ../v0.1 "$out/v01"
python3 -B check_contract.py "$out/v01" > "$out/v01/contract.lock"
diff -u ../v0.1/contract.lock "$out/v01/contract.lock"
python3 -B v01_check.py "$out/v01"
echo "IVX-API-001 v0.2: all checks passed"
