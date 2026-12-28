# IVX-PLT-SUP v0.1: our services in Theia's supervision tree

Status: design, 27 December 2026, on the owner's word. For M6. It carries out PLT-COM §"Who supervises what" (the owner's
decision of 22 December 2026), which nothing built has followed since.

## 1. What the owner said

On 22 December (PLT-COM): every daemon, service and user component that IVX brings runs under Theia's supervisor; what AGL
ships as its own services stays systemd's.

On 27 December, after a real-time setting was put in a systemd unit beside the tree:

> "if it's our service, we have to put it in the supervision tree also. Learn to work with supervisor. There should be
> dynamic insertion and saving the config. cannot leave it like this because nobody control restart policy if supervisor
> doesn't run full system."

> "We should correct it instead of going around it."

> "the Nina and Node plugin default services should be inserted in supervisor tree. The processes which belong to AGL
> should stay with AGL. Something like music daemon, we don't really care."

> "Qt cannot unload and reload it in place - use Qt plugins. Why it cannot unload and reload?"

## 1a. The owner's answers of 28 December 2026

> "the exclusion rule is only for AGL system services. everything else should be on the supervisor tree, including the
> radio plugin lower card. MDP daemon, you can you can put on the system D. It knows to work on the system D, and it's
> normal place."

> "First, we treat Nina as any other plugin from this respect. So it has her lower part, which Nina itself, and
> obviously we started, and it has her view. So this is the basic Nina plugin, but it also extends with the Qt card
> (upper plugin view) into IV core."

> "If you mean if supervisor failed, so she is restarted by system D, and upon restart it's restart Nina, because Nina is
> in the static supervision tree. Then when plugin are loaded, they insert it also in supervision tree on the plugin
> branch with policy one-for-one. meaning that each plugin lower part restarted individually."

So: the image's groups (Nina's among them, `/usr/lib/theia/tree.d`) are the static tree, started again with the
supervisor. An installed plugin's group (`/var/lib/theia/tree.d`) is laid on the plugin branch: each its own group
(`on_limit: stop_group`, its children `one_for_one`), so each plugin's lower part restarts on its own and takes nobody.
In the supervisor today both kinds hang beside the base tree under the root; what that gives is this rule already.

## 2. What is in the tree, and what is not

| Process | Today | Goes to |
|---|---|---|
| Theia's clusters (com, crypto, diag, idsm, log, nm, osi, per, phm, rds, shwa, sm, tsync, ucm) | the tree (executor.json) | stays |
| The image's plugins' processes (cabin, climate, navigation, weather, videos, web radio, feeds, manual, diagnostics, stand-ins) | the tree (tree.d) | stays |
| Nina, a plugin like any other: her lower part (`nina-car-core`) and her view (`nina-car --ivx-control`, started by the System UI today) | systemd unit; QProcess | group `nina`, both its children; her Qt card is IVI Core's (§1a) |
| Android Auto's engine and bridge | systemd units | group `ivx-android-auto` (installed) |
| The phone (`ivx-phone`) | systemd unit | group `ivx-phone` (installed) |
| Google (`ivx-google`) | systemd unit | a child of Nina's group: her sign-in is read by her alone (§5) |
| The audio service (`ivx-audiod`) | systemd unit | group `ivx-audiod` |
| The stand-ins `ivx-dials-standin`, `ivx-flexgw-sim` | systemd units | groups of their own |
| The System UI (`ivx-system-ui`) | systemd unit | group `ivx-system-ui`, after the others (§5) |
| The radio plugin's lower part: web radio | the tree | stays (the registry's radio backend is the SITL scaffold, in no car's image: INV-2 e) |
| AGL's system services: the compositor, PipeWire and WirePlumber, the databroker, mpd | systemd | stay systemd's |
| The supervisor itself (`theia-supervisor.service`) | systemd | stays: the one unit of ours |

## 3. What the supervisor already has

Read in Theia `d5e81048`: `system/supervisor/package.art`, `platform/supervisor/impl/core/`, and the theia skill's
`manifest-py-syntax.md` "the files of the tree".

- **Dynamic insertion with the configuration saved** is the tree's folder. One group per file,
  `/usr/lib/theia/tree.d/NAME.json`, which only root can write. `SupervisorControlIf.Reload` reads the folder again: a new
  file starts its group, a changed one restarts it, a removed one stops it. `theia-tree reload --check NAME` is the install
  step, and `theia-tree list` lists every file and why one is refused. The file is the saved configuration: a supervisor
  that starts anew reads the same tree.
- **A child that is not a Theia node** already runs: the stand-ins and the weather fetcher have no heartbeat
  (`reporting: false`).
- **Restart types per child** (permanent, transient, temporary) and `on_limit: stop_group` for a file's group: a plugin that
  fails takes nobody with it.
- **Priority:** the supervisor holds `cap_sys_nice` and gives it to each child, so a child may raise its own threads to
  real time. PipeWire's `module-rt` in Nina's process raises her sound loop by itself under the supervisor, with no
  RLIMIT. `shall_run_on` / `shall_not_run_on` pin a process to cores; a node's thread gets a policy through `THEIA_NODE_CFG`.
- **Memory:** `mem_limit_bytes` and `memory_max_bytes` per child.

## 4. What the supervisor lacks, and gets (Theia)

1. **A second folder, for what is installed.** `/usr/lib/theia/tree.d` is the image's. An installed plugin (the
   marketplace) lays its group in `/var/lib/theia/tree.d`, as IVI Core has two roots of plugins. The rules are the same:
   only root may write the folder, the file and the program, the groups start after the image's, and a name the image has
   is the image's (the installed file is refused, with the reason). `THEIA_TREE_DIR` may name several folders, separated
   by `:`, for a test.
2. **A user per child.** `"user": "nina"` runs the child as that user, with that user's groups from `/etc/group`. Refused:
   root, a user that is not there, and a user the base tree does not allow (`executor.json` root `child_users: [...]`, the
   image's list). The supervisor needs `cap_setuid,cap_setgid` for it (file capabilities, beside `cap_sys_nice`). After the
   change of user the child keeps `cap_sys_nice` only, and gets `no_new_privs`. Without `user` the child runs as the
   supervisor's user, as today.
3. **`theia-tree restart NAME`**, the CLI of the existing `RestartChild`, for udev (§6).

The supervisor's policies do not change (PLT-COM).

**Built:** Theia `62fe5ec3` on main, 27 December 2026: the installed folder, `user`, `rtprio_limit` (RLIMIT_RTPRIO of
the child, 0 to 99) and `theia-tree restart`; tests in the supervisor's suite, five mutations killed. The change of user
itself needs the capabilities, so it is seen first on the test Pi.

**Open, 28 December 2026: liveness of a child that is not a node.** A child that runs but answers nothing, such as Nina's
view frozen in its loop, is restarted by nobody. Its process is there, it does not report to the supervisor (`reporting`
false), and no one else may kill it: the System UI cannot signal another user's process, by design. The same holds for
every child of the tree that is not a node. The gap is the supervisor's: it gets a liveness check for such a child (a beat
on the child's own channel, or a peer the group names may ask `RestartChild` for it). It is not mended beside the tree:
no watchdog or kill of its own in the System UI or in the child. Until it is built, it is a known gap of PLT-SUP step 2.

## 5. Our side (IVX)

- **The image (meta-ivx):** Theia from `62fe5ec3`; `executor.json`'s root says `"child_users": ["nina"]` (and later the
  users of the other services that run as their own); the supervisor's file capabilities add `cap_setuid,cap_setgid`;
  `/var/lib/theia/tree.d` is root's, 0755; the supervisor's unit raises its own hard limit, `LimitRTPRIO=88`, which is the
  supervisor's mechanism and not a child's.
- **Nina's core:** `rtprio_limit: 83`, as measured on the test Pi (her sound loop at FIFO 83 beside WirePlumber's 83 and
  PipeWire's 88). The package carries `/usr/lib/theia/tree.d/nina.json` in place of `nina-car-core.service`:
  `user: nina`, permanent, her command line and environment as the unit had them. `/run/nina` and `/var/lib/nina` come
  from a `tmpfiles.d` line of the package, as directories of the image, not of a service. Her sound loop raises itself
  (§3). The runtime `rt.conf` on the test Pi is removed when this lands.
- **Installed plugins** (Android Auto, the phone): the package lays `/var/lib/theia/tree.d/ivx-NAME.json`, its units go.
  `ivx-bundle`, after laying a plugin's packages, calls `theia-tree reload --check ivx-NAME` and nothing else; a refusal
  or an exit 1 is a failed install, and the way back is the former package and the same call. Removing a plugin removes the
  file, then `theia-tree reload`.
- **The image's own** (Google, the audio service, the stand-ins): their packages lay `/usr/lib/theia/tree.d` files.
- **The System UI** comes last. It needs the compositor's socket and the session's user, and the supervisor's own start
  must not hold back the first picture (PLT-COM's table). It moves when that wait has moved inside the tree.
- **What the audio service reads of a caller:** it binds a stream to its process's systemd unit (cgroup). Under the
  supervisor a child has the cgroup the supervisor gives it (`memory_max_bytes`: one group per child). The audio
  service reads that name instead, with the same check: a test with a supervised caller.
- **No systemd unit for a process of ours** is built from now on. A check in meta-ivx refuses a `.service` in a package
  of ours, apart from the supervisor's own and the one-shot ones the image runs at boot.

## 5b. Who a caller is

A control group proves nothing under the supervisor: its groups are delegated to its own user, and a process of that
user may move itself into a sibling's group (ivx-image, tried on a delegated tree, 27 December 2026). So a service of ours
is known by its **user**, never by its group:

- Every child of a tree file runs as a user of its own (Theia `8e53cb35`: with `child_users`, a file's child without a
  user is refused). A group's own users need no listing (Theia `3fafa99a`): `ivx-NAME`, and `ivx-NAME.PART` for a
  plugin of several (Android Auto: `ivx-android-auto`, `.engine`, `.bridge`). A file of the installed folder has only its
  group's own. `ivx_plugin_tree` writes `user`; the image's packages make their users with fixed numbers; for a plugin
  of the marketplace ivx-bundle makes them before it lays it, from the plugin's checked name, never from a word in the
  package, refuses one that exists and is not its own or the image's, and keeps it after a removal (its number goes to
  nobody else). A child of its own user cannot write the supervisor's groups, so it cannot leave its memory limit either.
- `com` waits for its key form and its certificate (`needs_path` as a list).
- The audio service's table (`/etc/ivx/services.d/NAME.yaml`) says `user: NAME`; a row with `unit:` stays for what is
  still a systemd unit. Refused: `root`, `theia`, a user in two rows.
- A socket's caller by SO_PEERCRED. A PipeWire stream by the properties the PipeWire server sets from the socket's
  credentials (`pipewire.sec.uid`, `pipewire.sec.pid`), never by what a client says of itself (`application.process.*`).

## 5a. What our units said, and what says it in the tree

ivx-image read the units that move (27 December 2026). Theia `7b073aa5` (packages 0.3.6) carries what the supervisor
lacked; the rest is said by users and file rights, not by a mount namespace: the supervisor gets no CAP_SYS_ADMIN.

| Unit | In the tree |
|---|---|
| `User=`, `SupplementaryGroups=`, `DynamicUser=` | `user`, its groups from `/etc/group`; a fixed user for each service |
| `InaccessiblePaths=` around Android Auto's key | one user each for the engine, the bridge and the plugin process; the key is the engine's user's alone, 0600 |
| `CapabilityBoundingSet=` (none) | a child with a `user` gets no capability unless `sys_nice: true` |
| `EnvironmentFile=` and `$VAR` in `ExecStart=` | `env_files` and `$NAME` / `${NAME}` of what they set |
| `Restart=always`, `RestartSec=` | the group's `max_restarts` / `max_seconds`, then `retry_after_s` |
| `RestartPreventExitStatus=78` | the supervisor does not restart exit 78 (already) |
| `ProtectSystem=strict`, `ProtectHome=`, `PrivateTmp=` | the child's own user may write only its own folders; `TMPDIR` under `/run/NAME` |
| `DevicePolicy=`, `DeviceAllow=`, `PrivateDevices=` | the device nodes' groups (udev), and the child's user in that group alone |
| `RestrictAddressFamilies=` | `address_families` (seccomp); what parses a phone's data leaves out `tipc`. A plugin's tree file (ivx-hmi `plugins/tree.cmake`) always says `unix`, `inet`, `inet6`, `tipc` (it is a Theia node); `netlink` too when its plugin.yaml declares `system.address_families: [netlink]`, for a watch of the network (`plugins/common/net/NetWatch.h`). IVI Core refuses any other family there (ivx-hmi `0c322b6`). When FM's real RTL-SDR port comes, its libusb hotplug watch is a netlink socket too, and fm_radio declares it then |
| `UMask=`, `LimitCORE=0` | `umask`, `core: false` |
| `MemoryMax=`, `MemorySwapMax=0` | `memory_max_bytes` (swap 0 with it, already) |
| `ConditionPathExists=` the device certificate, the wait for etcd (the supervisor's own unit) | they go from the supervisor's unit; a child that needs the certificate says `needs_path`; PER lives without etcd (Theia `075a402`) |
| `Requires=pipewire.service` (the audio service) | nothing: it connects to PipeWire again by itself (from 50 ms on), takes the new graph and keeps a call's mute; its clients keep their connection |
| D-Bus activation of `ivx-phone-obex` | a permanent child of the phone's group |

Google's sign-in is Nina's (the owner, 28 Dec: "This is only Nina because tooling and stuff is her"): `ivx-google` becomes
a child of Nina's group, as her user, and reads it where it lies; no other group's user reads it. A plugin's own key
goes with that plugin, as the YouTube key with the YouTube plugin ("YouTube key needed for YouTube plugin, I guess").

**How far a failure reaches** stays the owner's rule of 22 December 2026 (PLT-COM), confirmed on 28 December: a group of
the base tree over its budget ends the supervisor, and systemd starts it again with everything in it. A failing core
Theia service may so restart Nina, who is in the static tree; the installed plugins' groups are laid again; a group of a file (`on_limit: stop_group`) takes nobody. The supervisor's unit wants the
zone's key unit (`Wants=`), it does not require it: without the key only `com` cannot run.

## 6. Devices

The supervisor starts nothing when a device appears; udev does, and udev is the platform's device mechanism. The
microphone array keeps its default gain (the owner, 28 Dec); the gain is in her settings, the sound bubble, which does not
work yet and is tested on the VM first. A phone on USB: the udev rule runs `theia-tree restart` of a child of Android
Auto's group.

## 7. A plugin's view, replaced in place (IVI Core)

A plugin update restarts the System UI today, because IVI Core reads the plugin folders once, at start; Qt is not the
reason. The specification for ivx-image is IVX-HMI-LIVE v0.1
([IVX_Plugin_Live_Replace_v0.1.md](../IVX-HMI/IVX_Plugin_Live_Replace_v0.1.md)): IVI Core's `add`, `replace` and `remove`
of one plugin, each version at its own path and resource prefix, and ivx-bundle's step after the group's reload.

## 8. Order of work

1. Theia: §4 1–3, with tests in its supervisor suite. Released as Theia 0.3.6.
2. Nina into the tree (nina-car's package; ivx-image's image): her core and her view, one group. The view leaves the
   System UI's QProcess and finds the System UI's surface again by itself, as any plugin's view does.
3. Android Auto and the phone as installed groups (their packages; ivx-bundle's install step).
4. Google, the audio service and the stand-ins.
5. IVI Core's replace (§7); ivx-bundle stops restarting the System UI.
6. The System UI, after its waits moved (PLT-COM).
7. The base's two that run long: etcd, as a child of the base tree ahead of `per`; and the key server of the zone
   (p11-kit for Theia's key), as a child of its own user ahead of `com`. Under systemd they are no safer: the supervisor
   with cap_setuid can be any user already. (28 Dec 2026, on INV-1's first list.)

What stays systemd's, and why (PLT-INV INV-1's allow list): the supervisor itself; one-shots that leave nothing running
(the zone's three before the supervisor, `ivx-unit`, `ivx-target`, a view's look timer, Google's retry). The updater's four
stay too, because the updater must work when the tree doesn't. So does `ivx-plugind@`: a root helper started by its socket
for one request, which the supervisor (not root) cannot be.

## 9. Tests

- The supervisor: an installed file starts its group; a name the image has is refused in the installed folder; a file
  written by a user that is not root is refused; `user` runs the child as that user with its groups; root, an unknown user
  and one not in `child_users` are refused; the child has `cap_sys_nice` and `no_new_privs`; `theia-tree restart` restarts
  a temporary child.
- On a car: every process of ours is a child of the supervisor (`tdb ps`), none is a systemd unit; Nina's sound loop runs
  SCHED_FIFO; an Android Auto update restarts its group alone, and Nina keeps her pid.
