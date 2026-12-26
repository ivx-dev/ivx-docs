# IVX — Build separation: image, system and plugin builders

| Field | Value |
|---|---|
| Document | IVX-PLT-004 v0.1 |
| Date | 26 December 2026 |
| Status | Checkpoint plan. Decided by the owner (26 December 2026): the image builder, the system builder and the plugin builder are split, each to be deployed on its own server; everything but the image can be built in CI. **No new tests are added to CI** until the test escalation strategy is written (the owner, same day) |
| Reads with | [Image composition and OTA](IVX_Image_Composition_and_OTA_v0.1.md), [IVX-SEC](../IVX-SEC/), [IVX-HMI §19](../IVX-HMI/IVX_HMI_Architecture_v0.2.md) |

## 1. Where we are (26 December 2026)

One Yocto build on the development machine makes everything: the base images, every package of a bundle, and every plugin
package. A plugin cannot be released without a build that also makes an image.

| Repository | Visibility | CI today | Builds a package? |
|---|---|---|---|
| ivx-hmi | public | host build and tests (Bazel, x86-64, GitHub's runners): host, generated, fuzz, nina, nina-qt | no |
| ivx | public | host tests; the TIPC remote cases; an image *plan* (no bitbake build) | no |
| meta-ivx, meta-ivx-bsp | public | host checks of the layer | no |
| nina-car | public | Go build and tests | no |
| meta-ivx-emu | public | none | no |
| ivx-hvac-plugin, ivx-nav-plugin | private | none | no |
| ivx-plugins (the listing) | public | the listing's end date check (ivx-hmi `market/ends.py`, from 26 December) | — |

Nothing is built for aarch64 in CI, and no `.rpm` comes out of CI.

## 2. The three builders

| Builder | Makes | From | Runs on |
|---|---|---|---|
| **Plugin builder** | each plugin's package `ivx-plugin-NAME-VERSION` and its `ivx-NAME-system` part, for x86-64 and aarch64 | the plugin's repository (ivx-hmi's `plugins/`, ivx-hvac-plugin, ivx-nav-plugin, ...) at a commit on main, and the layer's recipe for it | CI |
| **System builder** | the packages a bundle carries: the shell (System UI, IVI Core), the audio service, Nina's car core and rules, Theia, the vehicle stand-ins, configuration | their repositories and recipes | CI |
| **Image builder** | the bases (emulator, Pi 4, later the Dragon Q6A); what only a base may carry (`ivx-bundle`, the zone, the update client, the kernel); the heavy shared packages (Qt, the web engine); **the SDK and the shared state cache of each base**, for the other two | meta-ivx, meta-ivx-bsp, meta-ivx-emu, AGL | its own server; not CI |

**Signing stays out of all three.** CI holds no key and reaches no vault. A builder's output is unsigned, with its sums.
The release door on the fleet's ground station signs: the station's build tool takes the artifacts of one run by their
sums, a person or the release agent reads the list, the vault signs. Bundles are assembled from signed packages at the same
step.

## 3. How a package built in CI equals one built by the image

**Ruling: one packaging path.** The plugin and system builders run bitbake for their recipes only (no image), against the
image builder's shared state cache, published read-only over https, and the same layer commit. A package then comes from the
same recipe and the same inputs, whichever builder makes it; there is no second way to package (no CMake plus rpmbuild beside
the recipes, which would drift).

What follows:

- Each base publishes its SDK interface: the plugin interface digest (today `16de9cad47380309`) and the cache's address.
  A plugin built against one digest fits every base that carries it.
- A plugin repository's CI builds when its main moves; the system builder's when a system repository's main moves.
- The image builder rebuilds a base only when the base's own parts change.

**Runners.** Most plugins link Qt, so a build needs the cache's toolchain and Qt, several gigabytes: more disk than GitHub's
standard runners give. The builders therefore run on self-hosted runners, one per server, when the owner switches the servers on.
Until then the plugin builder runs on the development machine as a build directory of its own that builds no image: the first
instance of this separation (26 December 2026, the packages for the public marketplace).

## 4. The checkpoint

Build separation is reached when:

1. every plugin's package, for x86-64 and aarch64, comes from a run that builds no image;
2. every system package does too;
3. the image builder makes only bases, their SDK and their cache;
4. the station signs from a builder's listed artifacts, and no key is in CI;
5. each builder runs on its own server.

Steps 1 and 2 need no new tests in CI: the builders build, and the tests that exist keep running where they run. Which test
runs at which level is the test escalation strategy's to say, written before any test is added.

## 5. Open

- Private plugin repositories (ivx-hvac-plugin, ivx-nav-plugin) build on the same self-hosted runners; their packages are
  public in the marketplace (the owner, 26 December 2026), their sources stay private.
- The cache's publication: read-only, over https, from the image builder's server; how it is reached from the CI servers is
  set when the servers are on.
- Provenance at signing: the station signs only artifacts whose sums came from a builder's run of a commit on main. A
  later step; until then a person reads the list.
