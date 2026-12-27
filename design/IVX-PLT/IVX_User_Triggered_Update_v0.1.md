# IVX-PLT-UPD v0.1: the update a person starts

Status: design, the first feature of M6. Owner of the design: revisor (security model, s-362c2bc7).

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

- **The client asks the server only when the person agreed.** A new rootfs state script, `Sync_Enter_05_ivx_consent`, lets a sync through only while a fresh agreement is on the car. Mender runs the same Sync_Enter scripts before an inventory and before a poll (`state_machine.cpp` 109–122), so inventories are sent by a timer of their own (`mender-update send-inventory`, at boot + 5 min and every 8 h).
- **Check** runs outside the daemon, as a root helper. It calls `deployments/next` with the device's token and its provides, and writes what it heard. On the server this call only assigns the deployment's artifact to the device, as the daemon's own poll would. No status moves until a device reports one (mender-server `app.go` `getDeploymentInstructions`).
- **Update** writes the agreement (the release's name, valid 30 min) and wakes the daemon (`mender-update check-update`). The daemon polls, downloads and installs through `ivx-bundle` as today, with its parked checks.
- **The downloaded artifact must be the agreed one.** A new rootfs script, `Download_Leave_50_ivx_same`, compares its name with the agreement and fails the deployment on a mismatch ("not the release the person agreed to"). That happens if the ground station changed the deployment between Check and Update.

## 3. The path

```
Nina's settings page (car.js, a card of the car's own)
  │  ivx.call("software", {do: "state" | "check" | "install", release})
  ▼
IVI Core (ivx-hmi ivi-core/web/WebPages.cpp: the page's call, beside settings_of)
  │  TIPC, protobuf: theia system.services.ucm UcmImageIf
  ▼
UCM (theia UcmDaemon, port `image`)
  │  /run/ivx-update/ask     (written by UCM: "check", or "install <release>")
  ▼
ivx-update-ask.path → ivx-update-ask.service (root, oneshot: /usr/libexec/ivx-update/ask)
  │  check:   mender-authd's GetJwtToken (D-Bus, root only) → POST deployments/next → /run/ivx-update/offer
  │  install: the release equals the last offer → /run/ivx-update/go (root's, 0644) → mender-update check-update
  ▼
mender-updated → the Mender server → ivx-bundle (download, install, commit or back)
  │  every root piece writes /run/ivx-update/state
  ▼
UCM reads state and offer → GetImage → IVI Core → the card
```

Nina's process is not on the path. The page is hers, but this card's calls go to IVI Core, as `settings_of` does
(security architecture v0.2 §1: security must not turn "Nina into the privileged execution or identity authority").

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

`/run/ivx-update` is made by `ivx-update.conf` (tmpfiles.d): the folder is 0770, owned by root, group `ivx-update`,
and UCM's user is in the group.

| File | Writer | Content |
|---|---|---|
| `ask` | UCM (by rename) | `check`, or `install <release>` |
| `offer` | the helper | `{"release": "...", "checked_at": N}`, or `{"release": "", ...}` |
| `go` | the helper, root, 0644 | `<release> <expires, seconds>`. Removed by `ivx-bundle` at Cleanup, and by the helper when it expires |
| `state` | the helper, the two state scripts, `ivx-bundle` | `{"step": "...", "runs": "...", "reason": "...", "at": N}` |

Never written into any file or log: the device's token, the artifact's download link, and the server's address.

## 6. The card

A card of the car's own, `ivx-software-card`, at the end of the settings page, in the look of Live's cards. Live's
own cards are untouched: `web/live/` stays "not a byte changed", and car.js adds a card without touching one of
Live's. The plugins/settings README then names this one card of ours.

| step | the line | the button |
|---|---|---|
| UNKNOWN, UP_TO_DATE | "Software `runs` · up to date, checked `time`" | Check for update |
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

- **Unchanged by this design: the image sets no key to verify an artifact with** (Device Fleet and Owner Identity v0.2, gap 1). Mender's `ArtifactVerifyKey` and the release key are M6 row 18.
- **No A/B root file system on the emulator or the Pi.** `ivx-bundle`'s RPM transaction, with its way back, is the update.
- **UCM's campaigns (`UcmCtlIf`) stay as they are**, for vehicles of several boards. This interface is one board's own image.

## 9. The work

| Part | Repository | Who |
|---|---|---|
| `UcmImageIf`: the model, its handlers, unit tests (a temporary folder for `/run/ivx-update`, State Management stood in) | perotheia/theia | revisor |
| The helper `ask`, `Sync_Enter_05_ivx_consent`, `Download_Leave_50_ivx_same`, the path unit and its service, tmpfiles, the inventory timer, `ivx-bundle` writing `state` and removing `go`, the group `ivx-update`, ucm.json; tests in a shell, with a stand-in server and a stand-in `mender-update` | meta-ivx-emu (and ivx-image's recipes) | ivx-image |
| IVI Core's `software` call to UCM; `ivx-software-card` in car.js; its test in tests/node-plugin with a stand-in UCM | ivx-hmi | claudia |
| End to end on the emulator against the ground station's Mender server | M6 row 17 | M6 |

Nothing is built into an image before revisor's word, and no test is added to CI (the owner, 27 December).
