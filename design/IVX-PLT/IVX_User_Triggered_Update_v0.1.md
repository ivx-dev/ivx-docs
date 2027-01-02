# IVX-PLT-UPD v0.1: the update a person starts

Status: built, and reported as passed from end to end in the emulator on 27 December 2026 ([evidence](../../validation/gates-M4-M6.md#m5-g5-android-auto-and-packages)); not run as a case on a board. The first feature of M6. Owner of the design: revisor (security model, s-362c2bc7).

The owner, 27 December 2026: "I want the update for the Nina car software be user triggered. For this we have to add
in her settings check latest version and update button. It should then connect to UCM service and trigger system
update." And: "the pass, I think, should be UCM to Mender to the Mender server."

## 1. What "the latest version" is

The latest version a car can have is **the release the ground station has deployed to it**. Mender's device API
lists no artifacts: a device asks only "is there a deployment for me" (`POST /api/devices/v2/deployments/device/
deployments/next`), and the server answers with the one the ground station assigned, or nothing. The security
model wants it so as well: the ground station chooses among genuine releases, and "no second road (a direct install,
a copy by shell, a fetch from a store) leads around it" (theia wiki Security-Model, U3, U8).

So the person decides **when**, never **what**. Check asks the server whether a release waits for this car. Update
installs that release and no other.

## 2. Today, and what changes

Today the Mender client in the image (meta-ivx-emu `conf/ivx-emu-mender.inc`) asks every 60 s and installs a
deployment as soon as it finds one. Only the parked hold stops it (`Sync_Enter_10_parked`, and `ivx-bundle` refuses
while not parked). UCM is on the image but idle for bundles.

After this design:

- **The client asks the server only when the person agreed.** A new rootfs state script, `Sync_Enter_05_ivx_consent`, lets a sync through only while a fresh agreement is on the car. Mender runs the same Sync_Enter scripts before an inventory and before a poll (`state_machine.cpp` 109–122), so inventories are sent by the root helper itself (`ask inventory`, with the car's token), from a timer at boot + 5 min and every 8 h and after each update. `mender-update send-inventory` would not do: it only signals the daemon, which runs the same Sync_Enter scripts (client 5.2.1, `cli/actions.cpp` 411). The client's own polls go to once a day, since each would only be turned back.
- **Check** runs outside the daemon, as a root helper. It calls `deployments/next` with the device's token and its provides, and writes what it heard. On the server this call only assigns the deployment's artifact to the device, as the daemon's own poll would. No status moves until a device reports one (mender-server `app.go` `getDeploymentInstructions`).
- **Update** writes the agreement (the release's name, valid 30 min) and wakes the daemon (`mender-update check-update`). The daemon polls, downloads and installs through `ivx-bundle` as today, with its parked checks.
- **The downloaded artifact must be the agreed one.** A new rootfs script, `Download_Leave_50_ivx_same`, compares its name with the agreement and fails the deployment on a mismatch ("not the release the person agreed to"). That happens if the ground station changed the deployment between Check and Update.

- **A car with nobody to ask takes the station's release.** A base is built empty, and the card comes with its first bundle, so a car without the System UI (`/usr/bin/ivx-system-ui` absent) has no person who could be asked. On such a car `Sync_Enter_05_ivx_consent` and `Download_Leave_50_ivx_same` let the station's release through, and a timer wakes the client every 2 minutes (`ivx-update-first.timer`). The signature and device type checks stay, and the station still chooses the release. Parked is not asked of an empty car: while its bundle state is "current nothing", `Sync_Enter_10_parked` and `ivx-bundle` accept State Management's RUNNING for PARKED, because nothing in an empty car knows the vehicle; an empty car has no screen or function of ours that an install could disturb. From the first bundle on, parked is asked as before. A car that had a bundle and lost its System UI is not empty, so it must still be known as parked; if the vehicle's reporter is lost too, `ivx-bundle` waits 3 h and refuses (from reading the code, not tried; after M6). Once the System UI is there, only a person lets an update in. A car whose System UI was lost is repaired by the station in the same way. The cost: whoever can remove that root file needs no consent, but whoever can do that can also write `go`.

## 3. The path

```
Nina's settings page: the view (ivx-hmi plugins/settings, web/car.js: `ivx-software-card`)
  │  her transport, as Live's cards: /api/software {do: "state" | "check" | "install", release}
  │  carried as it is by the settings plugin's node (ivx manifests nina_page.art: PageCall, PageAnswer)
  ▼
Nina: the presenter (nina-car core/carcore/settingspage.go, in her process)
  │  TIPC, protobuf: theia system.services.ucm UcmImageIf
  ▼
UCM (theia UcmDaemon, port `image`; runs as theia)
  │  /run/ivx-update/ask     (written by UCM: "check", or "install <release>")
  ▼
ivx-update-ask.path → ivx-update-ask.service (root, oneshot: /usr/libexec/ivx-update/ask)
  │  check:   mender-authd's GetJwtToken (D-Bus, root only) → POST deployments/next → /run/ivx-update/offer
  │  install: the release equals the last offer → /run/ivx-update/go (root's) → mender-update check-update
  ▼
mender-updated → the Mender server → ivx-bundle (download, install, commit or back)
  │  every root piece writes /run/ivx-update/state
  ▼
UCM reads state and offer → GetImage → Nina → her page
```

**The boundaries this path keeps** (the owner, 27 December 2026: "IVI core responsible only for the window layout … The
settings is in Nina. The setting is view, but presenter is in Nina, and reaction should go from the Nina. Otherwise you
will add tipc transport to the IVI core for nothing."):

- **IVI Core is not on the path.** It places the page's window and carries the settings node's messages as it carries any card's. It gets no call of its own, no TIPC client and no rule. UX Architecture §6.1: IVI Core's role "does not transfer UCM installation authority or service process supervision to IVI Core".
- **The page is a view and Nina is its presenter** (HMI Architecture §19.2; settings "owned by Nina as presenter", the owner, 24 December 2026). The card holds no state of its own beyond what is on screen, and Nina answers and acts.
- **A web card reaches only its own plugin's node** (Security and Privacy Architecture v0.2 §7, the web card's calls). For settings that node is Nina's.
- **Nina asks and holds no privilege.** UCM, State Management and the root helper judge. A person says when, the ground station says what, and nothing Nina sends can widen either.

## 4. UCM: the interface `UcmImageIf`

In theia `system/services/ucm/package.art`, beside `UcmCtlIf`, on the same node:

```
enum ImageStep {
    IMG_UNKNOWN     = 0   // nothing heard yet since the start
    IMG_CHECKING    = 1
    IMG_UP_TO_DATE  = 2   // the server has no release for this car
    IMG_OFFERED     = 3   // a release waits: `offered`
    IMG_DOWNLOADING = 4
    IMG_INSTALLING  = 5   // do not switch off
    IMG_DONE        = 6   // `runs` is the release now
    IMG_FAILED      = 7   // `reason`; the car runs what it ran (ivx-bundle went back)
    IMG_NO_SERVER   = 8   // no network, no token, or the server refused: `reason`
}
message ImageRequest   { }
message CheckRequest   { }                   // a type of its own: a call is told by its request
message InstallRequest { string release [max_size:72] }
message ImageStatus {
    uint32 valid                      // 0: /run/ivx-update cannot be read
    string runs     [max_size:72]     // the release the car runs (Mender's artifact_name)
    string offered  [max_size:72]     // "" = none
    ImageStep step
    string reason   [max_size:256]
    uint64 checked_at                 // the last answer of the server, seconds; 0 = never
    uint64 at                         // when `step` was written
}
interface clientServer UcmImageIf {
    operation GetImage(in r: ImageRequest)  returns ImageStatus
    operation Check(in r: CheckRequest)     returns UcmReply
    operation Install(in r: InstallRequest) returns UcmReply
}
```

`node atomic UcmDaemon` gets `server image provides UcmImageIf`. Its params gain `image_dir : string = ""` ("" = no such door on this board: every call says so; the IVX image's ucm.json sets `/run/ivx-update`) and `image_needs_parked : uint32 = 1`. A step under way holds the door only while it is believed: a check for 120 s, a download or an install for 3 h without a new word. Landed: theia e01c1fa8.

Each operation is refused, with the reason in `UcmReply.reason`, in these cases:

- **Check**, while a check, download or install is under way.
- **Install**, when `release` is not the current offer, or while one is under way.
- **Install**, when the car is not parked. UCM asks State Management. Unknown counts as not parked. `ivx-bundle` remains the last judge.

UCM writes only `/run/ivx-update/ask`, and only reads the rest. It runs as it does today, not as root.

## 5. The files

`/run/ivx-update` is made by `ivx-update.conf` (tmpfiles.d): the folder is 1770 (sticky), owned by root, group
`ivx-update`, and `theia` is in the group. UCM runs as `theia`, like every child of the supervisor, so any of Theia's
services could write `ask`. The helper judges every ask, so that grants nothing more. Root writes its files in
`/run/ivx-update-own` (0700) and renames them in. Of what lies in `/run/ivx-update`, only root's own regular files are
believed, by the helper, the state scripts and UCM alike.

| File | Writer | Content |
|---|---|---|
| `ask` | UCM (by rename) | `check`, or `install <release>` |
| `offer` | the helper | `{"release": "...", "checked_at": N}`, or `{"release": "", ...}` |
| `go` | the helper, root, 0644 | `<release> <expires, seconds>`. It must be fresh when the client goes to its server; a download may outlast it. Removed by `Idle_Enter_50_ivx_over` when the client is idle again, and when it has expired |
| `state` | `/usr/libexec/ivx-update/step`, called by the helper, the state scripts and `ivx-bundle` | `{"step": "...", "runs": "...", "reason": "...", "at": N}`. The steps are written `checking`, `up_to_date`, `offered`, `downloading`, `installing`, `done`, `failed`, `no_server`; no file = unknown |

Never written into any file, log or program argument: the device's token, the artifact's download link, and the server's address.
This binds our own pieces (the helper, ivx-bundle, the state scripts, Nina, the card), and the address everywhere. Mender's
own mender-authd names the server it signs in to at level info (row 17 found 6 lines); the image starts it with
`--log-level warning` (a drop-in for mender-authd alone; "Failed to fetch new token" stays, at level error). Still, the
server's name in an image is never a private one: mender.conf holds it for anyone who reads the file. A neutral name, as
Mender's default `docker.mender.io`, with the address in `/etc/hosts`.

Two more rootfs scripts end a step that would otherwise never end: `Download_Error_50_ivx_failed` (a download broke off) and `Idle_Enter_50_ivx_over` (the client is idle again: the agreement is used up, `done` if the release now runs, else `failed` if a step was still under way).

## 6. The card

A card of the car's own, `ivx-software-card`, at the end of the settings page, in the look of Live's cards. It asks Nina through her transport (`/api/software`), as Live's own cards ask her, and shows what she answers. Live's
own cards are untouched: `web/live/` stays "not a byte changed", and car.js adds a card without touching one of
Live's. The plugins/settings README then names this one card of ours.

| step | the line | the button |
|---|---|---|
| UNKNOWN | "Software `runs`" (", checked `time`" if it ever was) | Check for update |
| UP_TO_DATE | "Software `runs` · up to date, checked `time`" | Check for update |
| (valid = 0) | UCM's reason: this car has no update a person starts | (none) |
| CHECKING | "Asking for an update…" | (off) |
| OFFERED | "`offered` is ready to install" | Update (off while not parked: "Park the car to update") |
| DOWNLOADING | "Downloading `offered`…" | (off) |
| INSTALLING | "Installing `offered`. Do not switch the car off." | (off) |
| DONE | "Updated to `runs`" | Check for update |
| FAILED | "The update did not go in: `reason`. The car runs `runs`." | Check for update |
| NO_SERVER | "The update server cannot be reached: `reason`" | Check for update |

The card asks for the state every 2 s while it is on screen and the step is under way. The install may restart IVI
Core and the page; the card then reads the state anew.

## 7. Who may press

Anyone at the centre screen, while the car is parked. The car has no principal for its owner yet (security
architecture v0.2: the account registry is "to be implemented"). Pressing grants nothing: it only lets the release
the ground station already chose go in now.

## 8. Gaps this design does not close

- **Found by row 17's first try on nuc's station (27 December).** Three faults in the base, each mended in meta-ivx-emu before
  the run went on. (1) ivx-bundle demanded static units (`is-enabled` exits 0 for them); it now demands only "enabled" ones.
  (2) mender-auth 5.2.1 gives its own local proxy (`http://127.0.0.1:PORT`) as the server; `ask` now accepts exactly that
  loopback form beside https. (3) The ground station's Mender server has no v2 `POST …/deployments/next`; `ask` falls back
  to v1 `GET` on 404 only, as Mender's own client does.

- **Artifacts are verified already**: the image's mender.conf lists the fleet's `release.pem` and `spare.pem` in `ArtifactVerifyKeys` (meta-ivx-emu `recipes-mender/mender`, test `tests/mender-verify`), and `Download_Leave_50_ivx_same` runs after the signature was found good. Device Fleet and Owner Identity v0.2's gap 1 is out of date on this point. M6 row 18 proves it on the image.
- **A Theia release brings its own config folder.** If the ucm.json of a Theia update leaves `image_dir` empty, the button does nothing after that update. Every Theia release made for IVX cars must carry `"image_dir": "/run/ivx-update"` (as the image's build sets it: meta-ivx-emu `scripts/ucm-image-dir.py`). M6 row 19.
- **A long wait to be parked.** `ivx-bundle` may wait up to 3 h for the car to be parked while it holds its lock. It writes `installing` again every 10 minutes while it waits, so UCM's 3 h belief never runs out under a live update.
- **No A/B root file system on the emulator or the Pi.** `ivx-bundle`'s RPM transaction, with its way back, is the update.
- **UCM's campaigns (`UcmCtlIf`) stay as they are**, for vehicles of several boards. This interface is one board's own image.

## 9. The work

| Part | Repository | Who |
|---|---|---|
| `UcmImageIf`: the model, its handlers, unit tests (a temporary folder for `/run/ivx-update`, State Management stood in) | perotheia/theia | revisor (landed e01c1fa8) |
| The helper (check, install, inventory), `step`, the four rootfs scripts, the path unit and its service, tmpfiles, the inventory timer, `ivx-bundle` writing `state`, the group `ivx-update`; tests in a shell, with a stand-in server and a stand-in client | meta-ivx-emu | ivx-image |
| Nina answers `/api/software` and calls `UcmImageIf`; test with a stand-in UCM | nina-car (core/carcore/settingspage.go) | claudia |
| `ivx-software-card` in web/car.js, asking Nina; test in tests/node-plugin with her stand-in node. Nothing in ivi-core | ivx-hmi (plugins/settings) | claudia |
| The image's ucm.json sets `image_dir` to `/run/ivx-update` | ivx manifests | ivx-image |
| End to end on the emulator against the ground station's Mender server | M6 row 17 | M6 |

Nothing is built into an image before revisor's word, and no test is added to CI (the owner, 27 December).
