# IVX-PLT-REL: Releasing a plugin, v0.1

Status: in use since 30 December 2026, by the owner's decision. It replaces GitHub releases and the signed public listing.

## 1. In short

- A plugin's repository holds its source and its checks, and no package.
- A fleet builds the plugin on a machine of its own, signs it with its own release key, and keeps it in its own **depot**: a store on its
  ground station.
- A car asks the depot of its own station what it is offered. A person in the car installs it.

No car loads a plugin from a public address, and nobody outside the fleet can offer its cars anything. Maps go the same way.

The depot is [theia-depot](https://github.com/perotheia/theia-depot). Its page
[`docs/depot.md`](https://github.com/perotheia/theia-depot/blob/main/docs/depot.md) has every command, state and answer; this page says how a
plugin goes through it.

## 2. What you need

| | Where |
|---|---|
| A ground station with the depot, and your fleet on it | the ground station's [`docs/INSTALL-FLEET-HOST.md`](https://github.com/perotheia/ground-station/blob/main/docs/INSTALL-FLEET-HOST.md), "The depot" |
| Somebody who may have a file signed | a person with the role `release`; in a development fleet also its build tool |
| The compiler, C library and Qt of your cars' software | the release of [ivx-sdk](https://github.com/ivx-dev/ivx-sdk) that belongs to it, checked against its `SHA256SUMS` |
| The plugin's source | its repository, at a commit on `main` |
| `ivx-hmi` | at the commit that the plugin's `MODULE.bazel` names |

How the SDK is installed and what goes wrong with it:
[the SDK guide](https://github.com/ivx-dev/ivx-skills/blob/main/skills/ivx/sdk/GUIDE.md).

## 3. A release

The example is the web search, version 0.1.2, for the emulator. All folders are whole paths.

1. **Raise the version** in `plugin.yaml` and where the plugin's process says it. Run the repository's tests. Commit to `main`. The check on GitHub (§3.1) has to be green.
2. **Build and pack**, once for each machine that your cars have:

   ```sh
   packaging/package.sh SDK/environment-setup-corei7-64-agl-linux "$PWD" /path/to/ivx-hmi /path/to/build \
       search 0.1.2 corei7_64 x86_64 "ca-certificates" /path/to/out
   ```

   For the Raspberry Pi 4: `environment-setup-aarch64-agl-linux`, and `aarch64 aarch64`. The plugin's `README.md` has its own line. A
   plugin without `packaging/` has a Yocto recipe in its folder `yocto/`; `market/release.py plugin` in `ivx-hmi` packs the rpm that comes out of it.
   The package is not signed yet.
3. **Publish it for a test car.** In a checkout of theia-depot, with the settings that its page names:

   ```sh
   tools/asset.py publish /path/to/out/ivx-plugin-search-0.1.2.x86_64.mender \
       --source ivx-dev/ivx-plugin-search@COMMIT --trial UNIT
   ```

   This has the package signed with the fleet's release key, stores it, and offers it to the units named and to no other.
4. **Try it there**: Settings, Plugins, Updates.
5. **Release it to the fleet**, by a person:

   ```sh
   tools/asset.py state plugin search 0.1.2 x86_64 released
   ```

If it was wrong, `withdrawn` in place of `released` offers it to nobody; the cars that have it keep it. The mended plugin is a new version. What
is stored never changes.

In a development fleet the build tool can do steps 2 and 3 by itself after a build. It cannot do step 5.

### 3.1 The check on GitHub

`ivx-hmi` offers one check for every plugin that has a repository of its own: the workflow
[`plugin.yml`](https://github.com/ivx-dev/ivx-hmi/blob/main/.github/workflows/plugin.yml) ([`5a54b51`](https://github.com/ivx-dev/ivx-hmi/commit/5a54b51), 2 January 2027). A plugin calls it from a short file,
`.github/workflows/check.yml`, at one commit of `ivx-hmi`; that commit is also what the plugin is built with. On each push and pull request it does three things:

| | What fails |
|---|---|
| The plugin's tests, built together with `ivx-hmi`, and its tests without Bazel | any test. Those that cannot run there are named with the reason |
| Nina takes the plugin | her core refuses its tools, its prompt or its rules |
| `plugin.yaml` and the generated files | `ivx-hmi`'s schema and IVI Core's reader disagree, a view leaves the catalogue, or a file made anew differs |

Seven repositories call it: climate, diagnostics, google, hvac (climate's page and cabin), navigation, search and weather. All seven were green on their first run on 2 January 2027. The
phone and Android Auto do not have it yet; their tests are run by hand.

The check makes no package, signs nothing and runs on no car.

## 4. What the car checks

The depot's answer is no proof. Before the car installs a package it checks:

- the signature, by the keys in its own security zone;
- that the package is the plugin and the version that was asked for, and not older than the highest version the car ever ran;
- that it was built for this machine, this Qt and this plugin interface, and needs nothing that the car lacks;
- that it brings only files in the plugin's own places;
- that the car is parked.

A plugin that is missing in an answer stays in the car. Only a version that an operator withdrew with `--remove` is taken out, and never one that says
`removable: false`.

## 5. The package

It holds the plugin's files in its own folders and nothing else. The programs that a plugin needs run from its own folder. The units, users and device rules
that point at them come with the car's software, in a bundle. A package carries its licences and, for GPL-3.0 work, a `SOURCE` file that names the
repositories and commits.

## 6. Which plugins

Those that can be updated, each in its own repository. Nina's own plugins (agenda, settings, timers, narration, screen) come with the
car's software and are not in the depot. Google is in both: it comes with the car's software, cannot be removed, and is updated from the depot.

A plugin whose source is private is published in the same way. The same build in two fleets is published twice, once in each, with each
fleet's own key.

## 7. Open, for the owner

The engine of Android Auto is GPL-3.0. For a car sold to people GPL-3.0 asks for "installation information", while our cars take only what
the fleet's key signed (a product decision, not the lab's).
