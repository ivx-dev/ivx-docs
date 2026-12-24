# IVX UX Architecture

**Status:** Working draft — conceptual architecture  
**Revision:** 0.3-draft  
**Review scope:** Accepted platform, generator and agentic Experience concepts; state architecture under review; detailed interfaces remain open.  
**Date:** 2026-12-21, reconciled 2026-12-22

> **Standing of this draft.** It is the conceptual parent of the [System UI prototype](IVX_System_UI_Engineering_Prototype_v0.1.md) and the [Experience Foundation](../IVX-EXP/IVX_Experience_Foundation_v0.1.md). Where it differs from HMI, EXP, API, AUD, SEC or PLT, those specifications prevail. The 22 December reconciliation corrected the command path of UC-01, the surface model and Nina's standing, and marked unified agency (§5.2) as a proposed direction: which native controls keep working while the Metis Director is down is an open owner decision (§5.2).

## 1. Purpose

Define a unified, modular platform for presenting and processing IVX functionality. Users install the applications and services they need, without unnecessary launcher icons or screen clutter. Native AGL infrastructure is retained.

### 1.1 Context and motivation

IVX is an extensible automotive infotainment platform, not a fixed collection of screens. Different installations may require different combinations of radio, navigation, telephony, vehicle visualization and agent functionality. The platform must allow these capabilities to be introduced or removed without redesigning the cockpit or exposing internal service topology to the user.

AGL supplies the operating environment and native integration infrastructure. IVX adds a consistent application experience and a feature abstraction layer above heterogeneous services. The same application-facing contract should remain usable when the underlying provider changes, subject to compatible semantics and capabilities. This also supports development with simulated providers and deployment with production providers.

This document concerns the logical UX and feature architecture. It does not replace existing IVX system, experience, interface, security, lifecycle or update specifications. Reviewers should distinguish accepted architecture from proposed elaborations and unresolved implementation choices.

## 2. Accepted UX architecture

```mermaid
flowchart TD
    subgraph APP[User-installed frontend application plugins]
        direction LR
        Radio[Radio]
        Nav[Navigation]
        Phone[Phone]
        Nina[Nina]
    end
    Framework["IVX Application Framework<br/>QML components · Application registry · Navigation · Theme"]
    Experience["IVX Experience (L8)<br/>Activity · Attention · Contextual controls"]
    Core["IVX IVI Core<br/>Feature APIs · Plugin discovery · State"]
    subgraph BACK[Backend adapter plugins]
        direction LR
        AGL[AGL]
        KUKSA[KUKSA]
        Theia[Theia]
        NinaBackend[Nina]
    end
    subgraph LOGIC[Functional logic / service plugins]
        direction LR
        RadioLogic[Radio logic]
        VehicleLogic[Vehicle logic]
        PhoneLogic[Phone logic]
        AgentLogic[Agent logic]
    end
    subgraph PLATFORM[AGL platform infrastructure]
        Compositor[AGL compositor / Wayland]
        Launch[applaunchd / Shell protocol]
        Audio[PipeWire / WirePlumber]
        Native[Native AGL services]
        Broker[KUKSA Databroker]
        Runtime[Theia runtime / UCM]
    end
    Hardware[Linux / BSP / Hardware]
    APP <--> Framework
    Framework <--> Experience
    Framework <--> Core
    Experience <--> Core
    Core <--> BACK
    BACK <--> LOGIC
    LOGIC <--> PLATFORM
    PLATFORM <--> Hardware
    Framework -. System UI surface .-> Compositor
    Framework -. Application launch .-> Launch
    Experience -. Presentation policy .-> Framework
    AGL <--> Native
    KUKSA <--> Broker
    Theia <--> Runtime
    NinaBackend <--> AgentLogic
    classDef app fill:#dce8f7,stroke:#9aafc7,color:#142337
    classDef orchestration fill:#ddece2,stroke:#9bb8a4,color:#142c20
    class Radio,Nav,Phone,Nina app
    class Experience,Core orchestration
```

*Logical architecture. Feature plugins render as QML inside the System UI's single Wayland surface. Only the System UI, Nina's persona window and external or projection applications own Wayland surfaces. Presentation is independent of the functional service path.*

| Architectural element | Conceptual responsibility |
|---|---|
| Frontend application plugins | Presentation and user interaction |
| IVX Application Framework | Shared application presentation, navigation, registry and theme |
| IVX Experience (L8) | Activity, attention and contextual controls |
| IVX IVI Core | Feature APIs, plugin discovery and state |
| Backend adapter plugins | Adapt feature interfaces to underlying services, including AGL, KUKSA, Theia and Nina |
| Functional logic / service plugins (LLP) | Functional processing, business logic and authoritative domain state |
| AGL platform infrastructure | Native compositor, Wayland, shell and launch infrastructure, audio and native services; platform integration with KUKSA and Theia |
| Linux / BSP / Hardware | Operating system and hardware foundation |

The diagram represents logical relationships, not mandatory process boundaries or transport routes. Theia and Nina services need not execute through native AGL functional services. Surfaces use AGL compositor infrastructure independently of the functional service path. IVX does not introduce a competing compositor.

### 2.1 Functional and presentation paths

The functional path starts with an application consuming a typed feature interface. Effectful user intents enter the unified agency path described in section 5. Once admitted, a backend adapter translates the request into the appropriate service contract. Passive state subscriptions do not require a new agency decision for each observation. The functional service performs the operation and owns the resulting domain state. The response and subsequent state changes travel back through the adapter and feature interface to the application. A transport acknowledgment is not necessarily confirmation that a requested operation succeeded.

The presentation path is separate. A feature's frontend plugin is loaded into the System UI process and its QML is attached inside the System UI's Wayland surface; it is not a Wayland client. Nina's persona window and external or projection applications are separate Wayland clients that the compositor places. The IVX application framework provides shared presentation conventions and the visible launcher; Experience supplies activity and attention policy. AGL retains actual surface composition and native launch infrastructure. The diagram does not require every service call to traverse the compositor or every backend to traverse an LLP service before reaching a native provider.

### 2.2 Responsibility and authority

Frontend applications render state and collect user intent. Backend adapters translate contracts, manage integration-specific communication and expose service availability. Functional logic owns domain-specific validation and execution; Metis owns semantic agency judgment; it may be implemented by an existing native service rather than duplicated in IVX. Experience owns cross-feature orchestration, not radio tuning or phone call execution. IVI Core exposes features and their state without becoming an alternative authority for domain state. These are conceptual boundaries for review; the detailed Experience and Core contracts remain open.

AGL, KUKSA, Theia and Nina represent integration families, not mutually exclusive wire protocols. KUKSA itself uses gRPC; native AGL services may expose gRPC or D-Bus; Theia components may use generated Artheia interfaces and TIPC. A feature may depend on more than one integration family. The transport and process model are not fixed by this diagram.

## 3. Accepted plugin reference design

An installable feature package groups the frontend, backend and functional logic required to provide a feature, together with its manifest. Plugin is a logical extension concept across the package. Frontend application plugins use the traditional compiled Qt plugin model (normally a shared library on Linux); backend and service implementation formats remain open.

### 3.1 IVX Radio

| Package element | Responsibility |
|---|---|
| `radio-app` | Compiled Qt application plugin (.so), QML and resources; managed by IVI Core |
| `radio-backend` | Feature API backend adapter |
| `radio-service` | Tuning and radio functional logic |
| `manifest` | Dependencies, permissions and compatibility |

This is the accepted reference design for feature plugins. It does not prescribe a package format, ABI, process model or deployment mechanism.

### 3.2 Meaning of a feature package

The feature package is the user-facing installation concept; its constituent plugins are technical components. The frontend is optional for headless capabilities. A backend or service may be shared by multiple applications, and an existing compatible provider may satisfy a dependency instead of requiring a new service. The Radio reference nevertheless establishes all four parts as the initial generator output. A generated service skeleton is not a requirement to duplicate an existing production service.

For Radio, a user selects a station in the frontend. The frontend submits a typed tuning intent via its feature API; the unified Metis agency path evaluates the request before the backend communicates with the authorized radio service. The service validates and executes the request and reports authoritative tuning state. The frontend displays that state rather than treating a local button press as successful tuning. Experience may determine whether Radio is foreground and how contextual rotary controls are bound, but does not execute tuning. This example illustrates responsibility, not a finalized API or sequence protocol.

## 4. Modular user experience

Users select the features they need. Supporting services and backend adapters do not inherently require visible launcher entries. Application availability and presentation should reflect the installed and enabled feature set, without unnecessary screen clutter. Shared dependencies may support multiple features. Nina is not a user-installed feature. She is a mandatory persona component in her own supervised window (HMI-ADR-031) and a backend integration; her cards are ordinary feature plugins. The Nina box in the §2 diagram stands for those card plugins. Minimizing her presentation does not stop her.

### 4.1 Installation and visibility

Installation, enablement, launcher visibility and operational availability are distinct concepts. A background service does not automatically create a launcher entry. A temporarily unavailable provider does not mean that its application has been uninstalled. The registry should reflect installed and enabled features and their presentation metadata; exact registration and visibility policies remain to be defined.

Shared dependencies must not be removed while another installed feature requires them. Essential platform, trust and recovery components are not ordinary removable user features. User selection is a request to the authorized deployment mechanism, not permission to load arbitrary executable code. Existing UCM ownership, signed release, compatibility and recovery constraints continue to apply. Independent feature update granularity is not yet established.

### 4.2 Nina

Nina provides the persona and conversation window, a backend integration and agent-related services. Its presentation and background capability are conceptually separable. Native applications remain usable without Nina voice or LLM availability; the local Metis agency path remains operational. Nina accesses authorized functional capabilities through its system integration rather than bypassing domain ownership or invoking arbitrary QML internals. Agent presentation and domain execution remain distinct, including existing Experience attention and capture policies.

## 5. IVX Experience (L8)

**Status: accepted conceptual direction; detailed implementation open.**

### 5.1 Existing responsibilities and agentic extension

L8 retains activity management, attention arbitration and contextual control binding. It determines the foreground experience, interruption handling and the meaning of physical controls in the current context. Existing applied-binding acknowledgment, stale gesture rejection and presentation policies remain applicable. Metis extends these responsibilities with formal reasoning; it does not replace the deterministic experience machinery.

IVX is the cockpit architecture, not a port of Nina's application. Nina contributes conversational voice UI, natural-language interpretation and LLM-assisted proposals. Metis contributes an independent inference engine, acting as a second thinking system for the LLM and remaining operational when the LLM or voice UI is offline. IVX owns its native presentation contracts; Nina's phone/web cards are not adopted as the cockpit presentation model.

### 5.2 Unified agency and ontology

**Proposed direction, not yet adopted.** All effectful experience-level requests, whether originating from a native application, contextual encoder, voice, task, routine, persona or plugin, pass through a unified semantic agency decision point. The Metis director evaluates deeds and their classes against the automotive ontology, persona, domain compositions, resource constraints and applicable policies. Composition members contribute instruments and rules, and authorized hosts/adapters deliver admitted effects to the responsible services. Provider reports return the actual outcome; admission is not evidence of execution.

The ontology describes the domain independently of specific providers. Plugins map instruments, observations and actions to that ontology and contribute the rules required by their capabilities. Proactive proposals may arise from the persona or plugins without an LLM; Metis filters and correlates them against current beliefs, activities and policies. The exact rule artifact placement and certification process remain open. Downloaded plugins must not silently alter the governing composition. Nina's marketplace and certified composition model are references, not adopted deployment mechanisms; UCM retains existing release authority.

Agency is distinct from rendering, passive observation, transport, service-local validation and safety interlocks. The scope is cockpit user-experience management, not safety-critical control or unrestricted vehicle actuation. Existing read-only vehicle boundary, audio/capture authority and security constraints remain in force. Direct native interaction must not require LLM inference. Latency and failure behavior of the local agency path require qualification.

**Decided (owner, 22 December 2026).** The Metis Director is a local, deterministic linear-logic inference engine. It uses no LLM and no network, so it does not share the failure modes of Nina's LLM or Pi loop, and IVX defines no reduced product mode for "running without the Director". It is treated like any other mandatory local process. If it crashes or is restarted, L8 is unavailable for that time and the existing rule applies ([EXP §4](../IVX-EXP/IVX_Experience_Orchestration_v0.2.md#4-authoritative-state-model-and-terminology)): L7 keeps only the preapproved local native controls until a new epoch has reconciled. One consequence for packaging: the Director has to be started and supervised so that losing the LLM, the Pi loop or the network cannot take it down. Until the Director adapter exists the current implementation stands: the System UI submits native operations to the owning service directly, and the deterministic L8 reference is the only decision writer.

**Changed (owner, 24 December 2026).** The experience part is not Nina's Director. L8's rules are a linear-logic composition of their own, with an ontology of the user experience, hosted on the IVX side; no experience decision passes through Nina's Director, which judges her own deeds only, as in Nina Live. Her requests enter L8 like any plugin's and she is told the result on her port ([Foundation §6.2](../IVX-EXP/IVX_Experience_Foundation_v0.1.md#62-l8-is-a-composition-of-its-own-owners-decision-of-24-december-2026)). What the paragraph above says of the engine holds for that composition as well: local, deterministic, no model and no network, supervised as a mandatory local process. Where this section and its diagrams show one "Metis director" for every request, read: her Director for her deeds, the experience composition for the screen and the sound.

### 5.3 Logical agentic extension

```mermaid
flowchart TD
    UI[Native Qt applications and controls] --> Core[IVI Core]
    Voice[Nina voice UI and LLM] --> M[Metis director]
    Core --> L8[IVX Experience: activity, attention, bindings]
    L8 <--> M
    Persona[Persona and plugin domain rules] --> M
    M --> B[Backend instruments and adapters]
    B --> S[Authoritative domain services]
    S --> B
    B --> Core
    B --> W[Semantic World]
    W -->|Discrete and probabilistic ports| M
    W -->|Semantic World adapter| Core
    M -->|Decision and outcome| Voice
    Core --> UI
```

This is a supplementary logical view of the platform diagram in section 2. Arrows denote information and responsibility relationships, not selected transports or process boundaries. Metis and Semantic World may be deployed separately; the diagram does not require the Nina application to host either.

### 5.4 UC-01 — Direct Radio interaction

Precondition: Radio is active and the right encoder has an acknowledged tuning binding. The user rotates the encoder. L7 resolves the gesture against the binding that L8 selected and L7 applied, and submits one typed tuning request ([API §7](../IVX-API/IVX_Service_and_Interface_Contracts_v0.1.md#7-dynamic-control-protocol)). Under the proposed unified agency, Metis judges that same request without LLM involvement before dispatch; today no such gate exists. The Radio backend delivers the request to the Radio service. The service validates and tunes, then reports actual state or refusal. IVI Core updates the application projection; L8 retains control of bindings. A stale gesture must not become a command for a newly bound feature.

```mermaid
sequenceDiagram
    participant U as Encoder / L7 System UI
    participant E as L8
    participant M as Metis (proposed gate)
    participant R as Radio backend/service
    E-->>U: Binding selected, then L7 applies and acknowledges it
    U->>M: Typed tuning request under the applied binding
    M->>R: Admitted request, same caller and request ID
    R-->>M: Execution outcome
    R-->>U: Authoritative state via IVI Core
    E-->>U: Experience and binding state
```

### 5.5 UC-02 — Voice request to Radio

The user asks Nina to tune to 101.5 FM. Nina interprets the utterance and submits the same semantic operation used by native interaction. Metis evaluates it against current context and policy. Radio executes and reports the outcome; Nina communicates the confirmed result or refusal. L8 determines whether the foreground or contextual bindings change. Voice is an intent origin, not a separate execution path.

```mermaid
sequenceDiagram
    participant N as Nina
    participant M as Metis
    participant E as L8
    participant R as Radio backend/service
    participant C as IVI Core
    N->>M: Semantic request, tune 101.5 FM
    E-->>M: Current experience context
    M->>R: Admitted deed
    R-->>M: Actual outcome
    R-->>C: Authoritative radio state
    M-->>N: Confirmed result or refusal
    M-->>E: Relevant decision/outcome
```

### 5.6 UC-03 — Proactive proposal during Navigation

Navigation is foreground while Radio plays. Nina, persona or a domain rule proposes reducing entertainment volume before an upcoming maneuver. Semantic World correlates relevant observations; Metis evaluates the proposal against current activity, attention and audio policy. The authorized Audio service owns actual audio focus and gain execution. L8 preserves Navigation foreground and existing contextual bindings unless an independently valid experience transition is needed. The proposal may originate entirely offline. Existing audio focus and capture rules remain authoritative; this example does not introduce a competing audio manager.

```mermaid
sequenceDiagram
    participant W as Semantic World
    participant M as Metis
    participant E as L8
    participant A as Audio service
    W-->>M: Upcoming maneuver and contextual beliefs
    E-->>M: Activity and attention context
    Note over M: Persona/plugin proposal and policy inference
    M->>A: Admitted audio request via adapter
    M-->>E: Experience-relevant decision
    A-->>M: Applied outcome or refusal
    A-->>E: Actual audio state
    Note over E: Navigation remains foreground
```

All three sequences are illustrative, not finalized APIs. Denied requests do not execute; uncertain outcomes must not be presented as confirmed success. Correlation, freshness, timing and failure handling remain detailed-design work.

## 6. IVX IVI Core and Semantic World

**Status: native Qt plugin direction accepted; state separation and Semantic World integration recorded from the current design discussion for review.**

### 6.1 IVI Core responsibilities

IVI Core provides feature APIs, plugin discovery and loading, and application-facing state. Traditional compiled Qt application plugins (normally Linux shared libraries) contain native Qt/QML presentation and resources. The application framework supplies common presentation conventions; IVI Core manages plugin integration and feature state. This does not transfer UCM installation authority or service process supervision to IVI Core. WASM remains an option for backend bridges, not a requirement for Qt applications or native services.

### 6.2 State ownership

| State | Owner | Example |
|---|---|---|
| Functional state | Domain service | Actual tuned frequency, call state |
| UX state | IVI Core | Displayed frequency, station list, feature availability |
| Experience state | L8 | Activity, attention, applied contextual bindings |
| Semantic world state | Semantic World | Beliefs about environment, activities and context |
| Reasoning state | Metis | Facts, linear resources, rules and decisions |
| Conversational state | Nina | Dialogue and task context |

IVI Core maintains application-facing projections rather than becoming an alternative authority for functional state. Semantic World maintains beliefs rather than QML properties. L8 remains authoritative for experience state. A requested action, a reported observation and an inferred belief are distinct; a UI projection must not confuse them.

### 6.3 Semantic World: perception and belief management

The physical and digital environment includes continuous measurements, discrete events and uncertain observations. Metis operates on symbolic representations through ports rather than directly processing analog signals. The Semantic World capability from Nina is therefore an explicit logical component of IVX, bridging environmental observations and formal inference.

It correlates evidence and updates beliefs, including Bayesian updates where applicable, interprets temporal and contextual meaning, and projects the relevant representation into Metis ports. Some ports carry discrete facts, some quantized levels, and some probability values for probabilistic evaluation, including maximum a posteriori (MAP) inference where appropriate. Not every observation needs quantization or Bayesian processing. The most probable hypothesis is not necessarily the permitted or appropriate action: Metis still applies agency and policy constraints.

```mermaid
flowchart TD
    O[Environment and provider observations] --> W[Semantic World: evidence, beliefs, Bayesian updates]
    W --> D[Discrete facts]
    W --> Q[Quantized levels]
    W --> P[Probability values]
    D --> M[Metis director / evaluator]
    Q --> M
    P --> M
    W --> A[Semantic World adapter]
    A --> C[IVI Core UX state]
    O --> F[Functional state adapters]
    F --> C
    C --> U[Native Qt applications]
    M <--> E[L8 experience management]
```

### 6.4 Semantic World adapter

IVI Core receives selected semantic state through a Semantic World adapter, alongside ordinary feature state adapters. Native applications can consume relevant interpreted context without duplicating Bayesian inference or depending on Metis internals. For example, Radio may expose listening context alongside frequency, Navigation may expose interpreted journey activity alongside route and ETA, and Phone may expose communication context alongside call state. The adapter is a projection boundary, not a second belief engine.

An illustrative observation set might include vehicle speed, upcoming maneuver, cabin noise and Radio playback. Semantic World may infer high attention demand or acoustic interference and supply symbolic levels or probability values to Metis. Metis judges a proposed action; L8 manages presentation and bindings; the Audio service reports actual execution. No numerical probabilities, thresholds or port schemas are selected by this example.

### 6.5 Open state design questions

The exact reusable Semantic World implementation, Bayesian models, evidence provenance, freshness, uncertainty representation, quantization and hysteresis, probabilistic port contracts and MAP integration need source-level verification and detailed design. State synchronization, snapshot/reconnect behavior, Qt property/model projection, process placement and performance budgets are not yet selected. Existing service authority and security constraints continue to apply. The conceptual requirement for offline Metis reasoning does not establish that every observation provider or Nina capability is available offline.

## 7. IVX Feature Plugin Generator

**Status: accepted generator concept and initial output scope; implementation design deferred.**

### 7.1 Reference and rationale

The reference is [Qt IVI Generator (Qt IVI 5.15.1)](https://doc.qt.io/QtIVI/ivigenerator.html). The documented generator derives Qt/QML APIs from interface descriptions using QFace and template-based generation, with Jinja templates and build/IPC integration documented separately. This establishes the precedent for interface-driven generation rather than repeatedly hand-writing feature plumbing. The cited documentation is for an older Qt IVI release; adoption of that implementation, its IDL, tooling, licensing or build integration is not implied.

IVX extends this concept from API generation to a complete feature-plugin skeleton. The goal is to make the normal development path consistent across features: application presentation, service adaptation, functional logic and installation metadata are introduced together with explicit boundaries. Generated artifacts are starting points, not finished functional implementations.

### 7.2 Initial template output

The initial generator must provide all four elements of the accepted Radio reference package. Names below are illustrative and do not prescribe filesystem layout or binary packaging.

| Output | Initial responsibility | Developer work remaining |
|---|---|---|
| `radio-app` | QML frontend skeleton and connection to the feature-facing API | Actual screens, interaction and presentation behavior |
| `radio-backend` | Adapter skeleton implementing the feature-facing integration boundary | Provider binding, translation, error and availability handling |
| `radio-service` | Functional logic/service skeleton with an explicit service boundary | Domain behavior, validation, execution and authoritative state |
| `manifest` | Metadata skeleton for dependencies, permissions and compatibility | Actual dependency declarations, requested permissions and compatibility constraints |

The same conceptual template applies to other features by substituting the feature identity and contracts. A feature can later reuse an existing provider, omit unnecessary presentation, or share dependencies; those variants are not required for the initial template design.

### 7.3 Interface ownership and generation boundaries

IVX already uses Artheia interface contracts for distributed components. The generator should not introduce an independently maintained competing definition of the same system contract. The relationship between Artheia and Qt-facing feature definitions must be resolved during IVI Core design. A generated projection, an explicit mapping, or another controlled approach may be considered; no choice is made here.

The generator should separate reproducible generated scaffolding from developer-owned behavior so that regeneration does not silently overwrite application or domain logic. The prototype generator in ivx-hmi `tools/feature` reads the Artheia model directly, uses Python string templates and is a Bazel rule (`ivx_feature`). The production generator's inputs, template language, versioning, regeneration strategy and generated API structure remain open. The existing native Qt/C++ and Bazel architecture remains applicable; the historical Qt reference does not establish a QMake requirement for IVX.

### 7.4 Initial review criteria (proposed)

Reviewers should be able to identify all four outputs, trace a frontend request to a functional service and its resulting state, identify where permissions and dependencies are declared, and distinguish generated scaffolding from authored behavior. A skeleton must not imply that a real provider, security enforcement, runtime lifecycle or update mechanism has been implemented. Actual build, runtime and deployment acceptance criteria will be defined with the detailed design.

## 8. Deferred design decisions

Detailed application templates, generator implementation, concrete Qt Interface Framework integration, plugin ABI, process isolation, manifest schema, dependency resolution, state synchronization, installation mechanics and detailed interfaces remain open. Existing IVX lifecycle, security and update architecture is not superseded by this conceptual draft.

## 9. Decision record

- Accepted: revised platform architecture as the IVX UX architecture, retaining AGL compositor infrastructure.
- Accepted: IVX Radio installable feature package as the reference plugin design.
- Accepted: reuse the Qt IVI Generator concept for a complete IVX feature-plugin template, initially containing all four Radio reference elements.
- Accepted: retain L8 activity, attention and contextual control binding; extend with Metis unified agency and offline inference, and Nina voice UI. IVX remains the cockpit architecture; Nina cards are not adopted.
- Accepted: traditional compiled Qt frontend plugins managed by IVI Core; three Radio interaction use cases as architectural illustrations.
- Recorded for review: IVI Core UX state, separate Semantic World belief state and semantic adapter, discrete/quantized/probabilistic Metis ports.
- Next: refine state and core contracts before concretizing application templates.

## 10. Review questions and references

The next review should confirm the state projections, Semantic World integration, agency and execution boundaries, interaction with the application framework, and the generator's relationship to existing interface contracts. Detailed APIs, manifest schema, process isolation, dependency resolution, ABI and installation mechanics are intentionally not finalized.

Related IVX specifications to reconcile during review: IVX-EXP (experience orchestration), IVX-API (service contracts), IVX-PLT (platform and update ownership), IVX-SEC (security), IVX-IMP and IVX-VAL (implementation and qualification). These are cross-reference targets, not claims that this draft has already been reconciled against their latest revisions.

External reference: [Qt IVI Generator, Qt IVI 5.15.1](https://doc.qt.io/QtIVI/ivigenerator.html), consulted 2026-12-21. The reference describes API generation; the four-part feature package is an IVX design decision.

Additional upstream references for the agentic extension: [Nina Core and director gate](https://github.com/nina-ai-dev/nina-live/tree/main/core), [Metis runtime](https://github.com/metis-lang-dev/metis-runtime), [Nina ontology](https://github.com/nina-ai-dev/nina-narratives/tree/main/ontology), [Nina marketplace](https://github.com/nina-ai-dev/nina-live/blob/main/docs/design/marketplace.md), and [WASM ABI](https://github.com/nina-ai-dev/nina-live/blob/main/wasmplug/ABI.md). Earlier source review identified incomplete agency enforcement and principal/security limitations; these are integration qualification items, not capabilities assumed complete. Bayesian and MAP implementation details have not been independently verified for this revision.
