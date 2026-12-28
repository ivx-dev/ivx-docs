# IVX-PLT-INV v0.1: the invariants, and where each is checked

Status: 28 December 2026. Each line below is a rule that the owner gave. Each rule gets one automatic check that fails
the build or the suite where the fault would be made. A rule without its check is drift waiting to happen. A check
that passes on a fault is no check, so each one has a planted-fault control.

## 1. The rules

| # | Rule | The owner's words | Where it is checked | Who |
|---|---|---|---|---|
| INV-1 | Our processes run under Theia's supervisor, not as systemd units. AGL's system services (PipeWire, the compositor, the Databroker, mpd) stay systemd's; nothing else does. | 22 Dec (PLT-COM); 28 Dec: "the exclusion rule is only for AGL system services"; 27 Dec: "if it's our service, we have to put it in the supervision tree also" | at packing: no `.service` file in our packages, except those in the allow list below | ivx-image |
| INV-2 | IVI Core is layout only. The settings presenter is Nina's, and actions go view → Nina → service. No TIPC service or logic is added to IVI Core. | 27 Dec | ivx-hmi suite: IVI Core's dependencies and includes against an allow list; its core_port operations against the .art | claudia |
| INV-3 | No colour literals in plugins: colours come from Theme roles, so day and night both work (IVX-HMI-DAY). | 27 Dec, the day and night design | ivx-hmi suite: plugins' QML, JS, CSS and HTML; exceptions in one allow-list file, each with a reason | claudia |

## 2. Allow lists

An allow list names what breaks a rule today, each entry with its reason and the plan that removes it. An entry is a
debt with a date, not a permission. A new entry needs the reviewer's yes in the same commit.

INV-1, ruled 28 December 2026 on the check's first run (the newest emulator and Pi builds):

- To move into the tree (PLT-SUP §8, by step):
  - step 3: `ivx-android-auto` (with its engine and bridge), `ivx-phone` (with `ivx-phone-obex`);
  - step 2: Nina's view, started by the System UI's QProcess (no unit: the check cannot see it), into Nina's group;
  - step 4: `ivx-google` (into Nina's group, on the owner's word of 28 Dec), `ivx-audiod`, and the stand-ins
    `ivx-dials-standin` and `ivx-flexgw-sim`;
  - step 6: `ivx-system-ui`;
  - step 7: `etcd`, and the zone's key server `p11-kit-theia`.
- To stay: `theia-supervisor` (it is the tree), and the one-shots the check holds to Type=oneshot. Those are
  `ivx-zone`, `ivx-zone-theia` and `ivx-zone-theia-cert` (before the supervisor), `ivx-unit`, `ivx-target`,
  `ivx-plugind-look@`, `ivx-google-again@` (it goes with Google's step), and the updater's four (`ivx-bundle-resume`,
  `ivx-update-ask`, `ivx-update-first`, `ivx-update-inventory`): the updater must work when the tree doesn't. Also
  `ivx-plugind@`, a root helper that its socket starts for one request, held to a socket with Accept=yes.

The check also reads the finished image, so that a unit a recipe writes outside any package is seen, and it fails on an
entry whose unit has gone.

INV-2, ruled 28 December 2026 on claudia's reading of ivi-core/:

- Layout, no entry: the layout model, the plugins' registry, CorePort's attach and CarPluginLive, the screen's
  show, fold and size, the projection's surface, and the dials' input to the focused plugin.
- Fixed, no entry: the unused Qt6::Network link goes.
- Exceptions, each with what removes it:
  - the voice key's road to Nina's hearing: it goes through her view, view → Nina;
  - the poll of State Management for "parked": it becomes a pushed input;
  - the poll of the supervisor for the plugins' processes: it becomes the supervisor's push, or ivx-bundle's;
  - the marketplace (ivx-plugind's socket and CorePort's market and plugin-restart and configure operations): it moves
    behind Nina's settings presenter and the service;
  - the registry's start of a feature's process (the radio backend): it is the first to go, into the supervision tree
    as the plugin's own group (INV-1).

INV-3: today's exceptions are Nina Live's cards under plugins/*/web/live/, kept byte for byte as Live has them and
recoloured on the page by live-look.js. Navigation's map style is in its own repository and not checked here.

## 3. Not here

Secrets, public-repository content and the machine's rules are kept elsewhere: the security model (IVX-SEC) and the
agents' standing rules.
