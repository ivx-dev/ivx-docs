# IVX-PLT-INV v0.1: the invariants, and where each is checked

Status: 28 December 2026. Each line below is a rule that the owner gave. Each rule gets one automatic check that fails
the build or the suite where the fault would be made. A rule without its check is drift waiting to happen. A check
that passes on a fault is no check, so each one has a planted-fault control.

## 1. The rules

| # | Rule | The owner's words | Where it is checked | Who |
|---|---|---|---|---|
| INV-1 | Our processes run under Theia's supervisor, not as systemd units. AGL's own services (PipeWire, the compositor, the Databroker, mpd) stay systemd's. | 22 Dec (PLT-COM); 27 Dec: "if it's our service, we have to put it in the supervision tree also" | at packing: no `.service` file in our packages, except those in the allow list below | ivx-image |
| INV-2 | IVI Core is layout only. The settings presenter is Nina's, and actions go view → Nina → service. No TIPC service or logic is added to IVI Core. | 27 Dec | ivx-hmi suite: IVI Core's dependencies and includes against an allow list; its core_port operations against the .art | claudia |
| INV-3 | No colour literals in plugins: colours come from Theme roles, so day and night both work (IVX-HMI-DAY). | 27 Dec, the day and night design | ivx-hmi suite: plugins' QML, JS, CSS and HTML; exceptions in one allow-list file, each with a reason | claudia |

## 2. Allow lists

An allow list names what breaks a rule today, each entry with its reason and the plan that removes it. An entry is a
debt with a date, not a permission. A new entry needs the reviewer's yes in the same commit.

INV-1 today (PLT-SUP §8, the later steps): `ivx-android-auto` (and its engine and bridge), `ivx-phone` (and
`ivx-phone-obex`), `ivx-google` (waits for the owner's word on its sign-in), and `ivx-audiod`. A one-shot unit with
nothing that stays running needs its own reason (for instance `ivx-target`).

## 3. Not here

Secrets, public-repository content and the machine's rules are kept elsewhere: the security model (IVX-SEC) and the
agents' standing rules.
