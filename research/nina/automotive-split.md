# Nina automotive integration evidence, 22 December 2026

This source audit follows the [19 December surface study](README.md) and supports [practice review X1–X7](../../architecture/IVX_Practice_Review_v0.1.md). It distinguishes published source, host build results and the implementer's local image report. It does not change the release inventory.

**Transport correction.** [Live commit 4b01d5d](https://github.com/nina-ai-dev/nina-live/commit/4b01d5da27caafd2ea62e98654f17a9778cb6772) reverted the intermediate gRPC packaging during this review. Live ships the HTTP panel. The car product owns gRPC. A compatible presenter and a server implementation in a dependency still leave the automotive agent and its endpoint to be built and verified.

## Identify the product before assigning a process

| Source inspected | What the revision supplies | Boundary still open |
|---|---|---|
| [nina-core](https://github.com/nina-ai-dev/nina-core) | Repository exists. No advertised Git refs at inspection. Common agent, world and dialogue code under Apache-2.0 is the stated plan in the car README. | No commit, licence file, dependency graph, build or versioned ontology export to pin. The existing Linux package with this name comes from **nina-live**. |
| [nina-car at 88a0a46](https://github.com/nina-ai-dev/nina-car/tree/88a0a46e76912c39010e5e00e1339d929b75837f) | Automotive product repository. Its current car output is the **presenter**. Qt sources and assets descend from [nina-kiosk](https://github.com/nina-ai-dev/nina-kiosk/tree/9604a259331ef2e23fbb3eb2e809ea7fafb8cd6b). | The README lists the cabin agent, common-core integration, VSS/KUKSA world and car ontology as future work. No agent executable, core import or car ontology bundle here. Reserve distinct installed names if a future agent also builds as `nina-car`. |
| [nina-live v0.7.1](https://github.com/nina-ai-dev/nina-live/tree/d77e82508c14ed153913e54de9f1427016ccaae4) | Historical `nina-core` package source. `go.mod` pins fsttm-live `20261215111617-6fba719e5924`. `packaging/tree.sh` builds `bin/nina` without the grpc tag. | Consistent with the reported image mismatch. The image's actual RPM, binary and configuration still need inspection. |
| [nina-live at 514072b](https://github.com/nina-ai-dev/nina-live/tree/514072b425a39f25a381a1bec8ffad1e3f99a793) | Intermediate Go service. [Packaging](https://github.com/nina-ai-dev/nina-live/blob/514072b425a39f25a381a1bec8ffad1e3f99a793/packaging/tree.sh) built with `-tags grpc`. [go.mod](https://github.com/nina-ai-dev/nina-live/blob/514072b425a39f25a381a1bec8ffad1e3f99a793/go.mod) pins fsttm-live `1bc3d5e5c683`, metis-runtime `fdf4d32abcd1` and semantic-world `b0f7f1e6678c`. | Superseded by 4b01d5d. This intermediate build is unsuitable as an automotive release pin. |
| [nina-live at 4b01d5d](https://github.com/nina-ai-dev/nina-live/blob/4b01d5da27caafd2ea62e98654f17a9778cb6772/packaging/tree.sh) | The packaging script again builds without the grpc tag. Only that script changed since 514072b. | No demonstrated import of the new shared core. Exclude desktop transport, capture and guest policy from the automotive profile. |
| [fsttm-live at 1bc3d5e](https://github.com/nina-ai-dev/fsttm-live/tree/1bc3d5e5c683c976c02a0a7a01aa17f083d1594b) | [Server](https://github.com/nina-ai-dev/fsttm-live/blob/1bc3d5e5c683c976c02a0a7a01aa17f083d1594b/internal/plugins/web/grpc.go) is build-tagged, forwards to panel handlers and supports TCP or a Unix socket. The car build generates a Qt **client** from a copy of the schema. | No evidence of a running, authenticated automotive server or of policy restricting desktop methods. |
| [nina-narratives at de013c7](https://github.com/nina-ai-dev/nina-narratives/tree/de013c728c667e80b70710f083129db9937c8cb2/ontology) | Shared terms, rules and interfaces. Live has application bindings in `app/ontology.yaml`. The [cabin field](https://github.com/nina-ai-dev/nina-narratives/blob/76a3a832acf3fd9c29eb3e00c09aeadfcc8c5600/ontology/fields/cabin.md) is a separate research revision. | No released common → car/live ontology dependency demonstrated. Record vocabulary version, imports, generated digest, tests and owner per product before composition. |
| [nina-car-plugin at 25c0636](https://github.com/nina-ai-dev/nina-car-plugin/tree/25c063635697bab85320c69df4eaa3a149546a49) | Separate read-only cabin study. Host tests use nina-live `ce17c0e62b8e` via `go.mod`. Builds a WASM module and exercises a Metis domain with synthetic evidence. | No demonstrated installation into the new product. Neither the plugin nor the cabin study grants vehicle authority. |

IVX owns the automotive profile, ontology, domain composition, integration adapters and release policy. Keep shared vocabulary upstream. Bind gateway-derived observations through KUKSA/VSS with validity, provenance and expiry. Treat semantic proposals as requests subject to L8 presentation policy and service authorization. Release manifests must identify the exact sources, processes, installed files, compatibility set and recovery set independently.

## What was verified

- Compared `nina-car/qt/proto/panel.proto` byte for byte with `fsttm-live/api/panel/v1/panel.proto` at the two linked commits. Both have SHA-256 `49064afd8fbb479641091f8fc919498a7d580f431aa42aa675bfe6ac904cbc06`. The [car workflow](https://github.com/nina-ai-dev/nina-car/blob/88a0a46e76912c39010e5e00e1339d929b75837f/.github/workflows/ci.yml) pins that server revision. This checks schema identity only. `Screen.rev` and `epoch` do not order the entire event stream against `GetState`.
- [Upstream car job](https://github.com/nina-ai-dev/nina-car/actions/runs/51023548473/job/157529336780) passed five host tests (port, screen, ivx, qml, grpcjson) and staged the installed layout. The IVX control test uses a fake panel. The job checked `/usr/bin/nina-car --ivx-control`, the Nina QML module and plugin, icons, persona assets and `/usr/share/ivx/components/nina.json` with `ivx.persona/1`. No AGL runtime, live agent or compositor was exercised. The separate desktop job failed in that run. [49e0bfe](https://github.com/nina-ai-dev/nina-car/commit/49e0bfed161990f8114c08dadb741ca63198de04) changes CI setup only. [Both jobs passed at that revision](https://github.com/nina-ai-dev/nina-car/actions/runs/51024493022).
- [CMake](https://github.com/nina-ai-dev/nina-car/blob/88a0a46e76912c39010e5e00e1339d929b75837f/qt/CMakeLists.txt) can disable gRPC when Qt modules are missing and still build a fixture client. Require positive evidence of the real port on target. The manifest defaults to `127.0.0.1:8771`. The [entry point](https://github.com/nina-ai-dev/nina-car/blob/88a0a46e76912c39010e5e00e1339d929b75837f/qt/src/car.cpp) accepts a token via environment or arguments. Verify an authenticated local endpoint, scoped credentials, peer identity and denial of unauthorized methods before admission.
- [Published meta-ivx](https://github.com/ivx-dev/meta-ivx/tree/4861c76bde0e33121c0b9eff47e513d68e42be50) has no Nina recipe. The reported local overlay, kiosk installation and image package list were unavailable for reproduction. Require pinned layers, recipe, package manifest, enabled units and a live panel exchange before replacing the old kiosk. Check that the resulting image has one persona launcher and no obsolete kiosk autostart.

To reproduce the host check, use adjacent checkouts at the linked commits with the workflow's Qt 6.12.1 modules, Ninja and protoc. Run from the car checkout with an empty build and staging directory.

```sh
set -eu
cmp qt/proto/panel.proto ../fsttm-live/api/panel/v1/panel.proto
cmake -S qt -B build-car -G Ninja -DCMAKE_BUILD_TYPE=Release \
  -DNINA_QT_CAR=ON -DFSTTM_LIVE_DIR="$PWD/../fsttm-live"
cmake --build build-car
QT_QPA_PLATFORM=offscreen ctest --test-dir build-car --output-on-failure
ctest --test-dir build-car -N | grep -w grpcjson
DESTDIR="$PWD/stage" cmake --install build-car --prefix /usr
cat stage/usr/share/ivx/components/nina.json
```

## Decision 7 remains open

These are source declarations. Determine obligations against the exact delivered files and distribution method.

- [Car NOTICE](https://github.com/nina-ai-dev/nina-car/blob/88a0a46e76912c39010e5e00e1339d929b75837f/NOTICE) declares Apache-2.0 and excludes faces and scenes. The install includes persona assets. Obtain their terms or substitute cleared assets before release.
- [Live NOTICE](https://github.com/nina-ai-dev/nina-live/blob/514072b425a39f25a381a1bec8ffad1e3f99a793/NOTICE) declares GPL v3 and identifies libsignal, MPL-derived code and other dependencies. [fsttm-live NOTICE](https://github.com/nina-ai-dev/fsttm-live/blob/1bc3d5e5c683c976c02a0a7a01aa17f083d1594b/NOTICE) declares Apache-2.0 and identifies separate model and vendor terms. Check which libraries, models and plugins are actually linked or packaged, including ONNX Runtime and sherpa-onnx if present.
- Narratives declares Apache-2.0 and retains [ontology source notices](https://github.com/nina-ai-dev/nina-narratives/blob/de013c728c667e80b70710f083129db9937c8cb2/ontology/NOTICE.md). No top-level licence was found in the pinned cabin plugin. Check rights before importing code or generated data.
- Require the common source pin and notices, build-time and shipped dependency lists, Qt module and asset inventory, binary provenance and an SBOM per release. Review source, notice and installation-information requirements where applicable. Neither a repository label nor a process boundary settles the combined distribution.
