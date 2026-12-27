# IVX-PLT-REL: Releasing a plugin, v0.1

Status: draft for the owner, 27 December 2026. Replaces the way `ivx-dev/ivx-plugins` has held packages until now (signed
`.mender` files committed into its `market/` folder).

## 1. The owner's direction

The owner, 27 December 2026, at the bench (spoken; quoted as transcribed, "JIT" is git):

> Releasing plugins directly in the JIT is not the brightest idea. The marketplace should have only a list and I think the
> signed key for it, and plugins should be released as binary. In GitHub release part. they will be on the proper place.
> And you can refer to the binary with the full URL. So the normal plugin release should be like bumping the tag and
> pushing to CI, and CI will compile the tag and by tag trigger the release. That's it. For this to work smoothly, we
> should give each plugin the separate directory. Only updatable plugins. [Own] Nina plugins doesn't need this anyway, we
> cannot change it. But something like Google should be in their [own] repo and release it through their CI. no test on
> the plugin CI. It's just cross compilation, but we should get somewhere the build image with Qt installed.

And the same day: "The plugin update should go through the putting plugin on the marketplace and updating it from
interface." No plugin program is laid on a car by hand.

## 2. What changes

| | until now | from this design |
|---|---|---|
| where a plugin's package lives | committed into `ivx-plugins/market/` | an asset of a GitHub Release of the plugin's own repository |
| who builds it | the image's Yocto build, by hand | the plugin repository's CI, on a tag, by cross-compilation |
| what `ivx-plugins` holds | the listing and every package | the signed listing only (and its tools) |
| how the listing names a package | a file name beside it | its full `https://` URL, its size and its SHA-256 |
| what is signed | the listing and each package, with the fleet's release key | the listing alone, with the fleet's release key, offline; a package is trusted through its SHA-256 in the signed listing |

The release key never goes into a CI: a CI that is taken over can publish a binary, but no car installs it until a new
listing that names its SHA-256 is signed.

## 3. A release

1. In the plugin's repository: bump the version (`plugin.yaml`), tag `vX.Y.Z`, push the tag.
2. Its CI, on the tag: cross-compiles for each machine the car has (today `aarch64`, the bench Pi, and `x86_64`, the
   emulator), in the build image (§5), against the interface it names (`plugins/INTERFACE` of the ivx-hmi it pins), packs
   the package (§4), and makes the GitHub Release `vX.Y.Z` with one asset per machine and a `SHA256SUMS` file. No tests
   run there (the plugin's tests run on its pushes, as now).
3. The listing: `release.py listing --number N+1` reads the new release's assets (URL, size, SHA-256, the interface and
   machine the package says it was built for), and makes the next listing. It's signed with the release key on the ground
   station's vault (IVX-SEC), and pushed to `ivx-plugins`.
4. The car: Settings → Plugins sees the new number, offers the version that fits, downloads it from its URL, checks its
   size and SHA-256 against the signed listing, and installs it through `ivx-bundle` as now.

## 4. The package

Unchanged inside: the plugin's files in its own folders only (`ivx-bundle` refuses anything else, and that rule stays). The
programs a plugin needs run from its own folder (Android Auto's bridge and engine move there in the 27 December bundle);
the units, users and device rules that point at them come with the car's software. A package carries its licences and,
for GPL-3.0 work, a `SOURCE` file naming the repositories and commits.

## 5. The build image

It does not exist yet. What exists: the image build makes a Qt SDK (`populate_sdk`) for x86_64 today (1.3 GB installer, 6.1 GB
unpacked: the whole image's libraries, more than a plugin needs); for aarch64 none has been built.

- **Small: a sysroot, not the image.** The owner, 27 Dec 2026: "We just need Qt version and libc version." So it holds the
  cross compiler of the car's version, the car's glibc and libstdc++, and Qt (headers, libraries, tools) at the car's version,
  and nothing else. A plugin that links any other library of the car (Android Auto: GStreamer, boost, protobuf, abseil)
  either builds it into itself, statically or in its own folder, or that library is added to the sysroot by name.
- **Built once per car base release, never per plugin.** ivx-image builds the SDK for both machines from the release's own
  Yocto build, puts it in one container image per machine, and names it by that base release (e.g.
  `ivx-plugin-sdk:BASE-aarch64`), so a listing can say which base a package was built for. A plugin's CI only pulls it (by
  digest) and cross-compiles its own source: minutes, not a rebuild of the image.
- **Where it lives:** GitHub's container registry under ivx-dev (`ghcr.io/ivx-dev/ivx-plugin-sdk`), which a plugin's CI
  pulls without a secret when it is public. Uploading it is publishing binaries: it waits for the owner's yes, and for the
  Yocto build's source and licence archive of what's inside (the toolchain's GPL parts ask for the source alongside).
- **Until then:** plugins are cross-compiled on the build machine with the SDK installed there, by the same script the CI
  will run, and their packages attached to the GitHub Release by hand.
- What the package step needs besides compiling (the rpm with the exact `ivx-plugin-interface` and needs, which Yocto
  writes today) is written once, in the SDK, as one script.

## 6. Which plugins

Updatable plugins only, each in its own repository with its own CI: Android Auto, phone, navigation, climate, diagnostics,
car manual, cabin, Google, feeds, weather, web radio, videos. Nina's own plugins (agenda, settings, timers, narration,
screen) come with the car's software and are not in the listing. Google is in both: in the car's software and updatable
from its own repository.

## 7. Open, for the owner

1. Plugins whose source is private (navigation, climate, diagnostics, car manual today): a car can't download a private
   repository's release asset without a token. Either a public repository that holds only their releases, or their
   packages stay published another way.
2. The build image: public (GitHub's container registry) or private. It holds Qt (LGPL-3.0) and the toolchain; no secret.
3. The engine of Android Auto is GPL-3.0; for a car sold to people GPL-3.0 asks for "installation information" while our
   cars take only what the signed listing names (a product decision, not the lab's).
