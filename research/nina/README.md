# Nina external surface against IVX-AI §4 — 19 December snapshot

> **22 December update.** See the [automotive source and build audit](automotive-split.md) for the published Qt presenter, car gRPC and Live HTTP split, ontology and distribution gaps. The HTTP/SSE-only assessment below describes the original pins.

[Engineering research](../README.md) · [Intelligence v0.1 §4](../../design/IVX-AI/IVX_Intelligence_Architecture_v0.1.md#4-nina-external-integration-contract) · [Implementation roadmap IMP-R05](../../design/IVX-IMP/IVX_Implementation_Roadmap_v0.2.md#10-decision-log-blockers-risk-treatment-and-stop-go-rules)

**Question.** What external surface does Nina expose today? How does each interface proposed in IVX-AI §4 map onto it?

**Original scope.** The study examined the web panel in nina-kiosk over fsttm-live’s HTTP/SSE API and the external services and plugins available at those revisions. It predates the native presenter decision.

**Method.** Source inspection only, with nothing deployed or connected to a service. Two test runs (see Evidence). Line references are to the revisions in the table below. Section 4 mapping verdicts:
- `ok`: the mechanism exists and fits.
- `mismatch`: the mechanism exists but differs from the proposal.
- `missing`: no mechanism exists.

## Sources

| Repository | Revision | Note |
|---|---|---|
| [nina-live](https://github.com/nina-ai-dev/nina-live) | `e94812c1670164f92ad9967cbd618c47561fe97a` | `origin/main` as fetched on 2026-12-19. Contains `ce17c0e`, the revision the car plugin builds against. |
| [nina-narratives](https://github.com/nina-ai-dev/nina-narratives) | `b4306b065ff29236a4289d91306ea331b9cf6e4e` | World contracts, SITL. |
| [nina-car-plugin](https://github.com/nina-ai-dev/nina-car-plugin) | `25c063635697bab85320c69df4eaa3a149546a49` | First car plugin. Read-only. |
| [nina-kiosk](https://github.com/nina-ai-dev/nina-kiosk) | `11444ec2db89f5bb1178585dcb1b1f80200077a3` | The web panel. |
| fsttm-live (panel server) | `v0.0.0-20261220091345-c8401bd3615e` | The module version nina-live pins. |

## Nina's external surface

| Mechanism | What it carries, direction, transport | Identity | Versioning | Where |
|---|---|---|---|---|
| Event log | SQLite, append-only. Streams: `world`, `dialog`, `agent`, `task`, `prefs`, `sys`. In-process Go API only. | none | `v` per event kind | `log/log.go:23-48`, `ARCHITECTURE.md:51-94` |
| World stream | A `command` event is written before the call, as the world's prediction. A confirming reading must arrive within 15 s. Otherwise the semantic world raises a surprise. | — | — | `ARCHITECTURE.md:74`. nina-narratives `interfaces/README.md` |
| World contracts | YAML: ports, edges, commands bound to MCP tools, receipts. nina-live loads their edges and commands. | `consumers` per command | `version:` | nina-narratives `interfaces/world/`. nina-live `cognition/cognition.go:1-75` |
| MCP client | Nina calls outside servers over streamable HTTP. | Bearer token from a file | 2025-03-26, negotiated in modules | `mcp/mcp.go:1-94`, `wasmplug/mcpclient.go:28-34` |
| WASM plugin ABI | Exports `nina_start`, `nina_tick`, `nina_tool`, `nina_ui`, `nina_recv`. Host facilities include `http`, `json`, `data_get`, `tell` (observe, event, health) and `mcp`. One call at a time. | Generation token, added by the host | none in the ABI | `wasmplug/ABI.md:34-71` |
| Plugin manifest and adapter | `plugin.yaml` tools with `input_schema` and `read`. An adapter marks each tool as a read or as a deed on a class. Unnamed tools stay hidden. | Marketplace package SHA-256 | Listing matched to her ontology digest | `app/processes.go:67-122`, `app/adapter.go:1-15` |
| Panel HTTP/SSE | `GET /api/state`, `/api/events` (SSE). `POST /api/do {action, arg}`. `/api/audio` (WebSocket). | One optional shared token. **Open by default.** | none | fsttm-live `web.go:41-68,314-488`, `token.go:32-57` |
| Health | Voice `status` pushed over SSE. Per-plugin `plugin_health`. No readiness endpoint found. | — | — | fsttm-live `internal/plugin/plugin.go:17-42` |

## The IVX-AI §4 interfaces against it

| IVX interface | What carries it today | Verdict |
|---|---|---|
| NinaHealth | SSE `status`, `/api/state`, `plugin_health` | mismatch: no readiness, degraded or offline state, no capability list, no session revision |
| NinaContext | `tell observe`, a provider's `Watch` feeding world events, a plugin's `data_get` snapshot | mismatch: no provenance or expiry fields (the car module checks expiry inside itself) |
| CapabilityCatalog | `plugin.yaml` tools and the adapter's deed/class rows | mismatch: declared at install time, not at run time. Scoped by deed and class, not by resource target. |
| ActionRequest | `nina_tool(name, args)`, MCP `tools/call`, `metishome.Device.Do` | mismatch: no request ID, deadline or expected revision |
| ActionOutcome | Rules refuse or admit a deed. `sent` plus the command event is a dispatch. A world reading confirms; a world surprise leaves it unconfirmed. Also `cancelled`, `expired` | mismatch: three outcome vocabularies; no acknowledged state; a plugin deed is `confirmed` when its tool returns OK (`core/deed.go:101-108`), not from backend-correlated state |
| PresentationRequest | `CardView` over SSE `card`: kind confirm/ways/which/remedy, question, options, roles, `until`, state (`core/cardview.go:24-38`). The kiosk still renders the older `confirm`/`choices` events. | mismatch (close): no schema version, activity ID or policy attributes |
| InteractionResult | `/api/do choice_answer {card, generation, option}`, checked against the open card, its generation and the asked role (`core/cardview.go:306-345`) | ok in shape. Caller identity is the shared panel token only. |
| TaskLifecycle | `task` stream: created, steered, stopped, done, failed, limit (`tasks/tasks.go`) | mismatch: internal events only; no expiry, suspension or resume after restart found |
| PersonaState | SSE `persona` {artwork, mood, since, moon, override} (`core/core.go:971`) | ok: expression only, separate from the microphone state |
| ConversationAudio | fsttm-live owns the device. `/api/audio` (cut, hold, floor), `hush`/`continue`. | mismatch: no capture lease, grant or revocation from an outside audio owner |

## How a car capability reaches Nina today

nina-car-plugin is the worked example. It is a Go module built for WASM:
- **Exports:** the ABI entry points.
- **Imports:** only `data_get` and `json`.
- **Manifest:** declares two read tools (`car_cabin`, `car_readings`).
- **Port:** marks both as reads, so the plugin has no deeds.
- **Input:** one bounded snapshot file. The module rejects a revision older than the last one, a clock outside `[at_ms, expires_ms)`, or invalid quality.

Its host test loads the module through Nina's real WASM host and confirms a write tool is refused. A cabin Metis domain then reasons over the evidence.

Not yet done:
- The plugin is not packaged for Nina to run the cabin domain herself.
- It is unlisted in the marketplace.
- No live vehicle feed exists.

## Gaps for IVX

These are facts only. Each is an input to a later design decision.

- **No per-caller identity.** Panel callers share one token, and the panel is open by default. Only WASM plugins get their identity from the host binding.
- **No negotiation.** The panel API and SSE event kinds have no schema or version negotiation. The kiosk and nina-live already disagree on card event kinds.
- **Untracked actions.** No request ID, idempotency key, deadline or expected revision on an action, and no outcome kept for later lookup.
- **"Confirmed" is not correlated for plugins.** Only semantic-world devices correlate against backend state; a plugin deed is confirmed by the tool's own return.
- **No outward surface.** No outward MCP server, no external subscription to the event log, no readiness endpoint, and no persisted task resume.

## Evidence

| Run | Command | Result |
|---|---|---|
| Car plugin host test, no compiler | `GOTOOLCHAIN=go1.26.0 GOFLAGS=-mod=readonly go test -count=1 ./...` at `25c0636` | PASS. Metis subtest SKIP (no `METISC`). |
| Car plugin host test with Metis | Same command, with `METISC` set to metis-lang `3681891` `src/metisc` | PASS. `TestCar/Metis` PASS. |

## Limitations

- **Not deployed.** Nothing was run against a deployment, so a running Nina may differ from `origin/main`.
- **Checkout drift.** The local nina-live checkout was on an older branch, so `origin/main` was read instead.
- **Audio not inspected.** fsttm-live audio routing, echo cancellation and wake-word internals were not inspected.
- **Metis revision differs.** The Metis subtest used a local metis-lang build, not the revision named by Nina's catalog workflow.
- **Affected designs:** IVX-AI §§4, 6, 8, 11, IVX-HMI (cards and persona surfaces in Qt) and IMP-R05.
