# IVX-HMI-LIVE v0.1: a plugin installed, updated or removed while the car runs

Status: specification, 27 December 2026, for ivx-image to implement. Belongs with IVX-PLT-SUP v0.1 (our services in the
supervision tree), whose §7 it replaces.

## 1. What the owner said

> "Qt cannot unload and reload it in place - use Qt plugins. Why it cannot unload and reload?"

> "make spec for imager for plugin dynamic loading and unloading. to a iVX imager to implement."

## 2. Why the System UI restarts today

An update of one plugin restarts the System UI (meta-ivx-emu `b258d98`), because IVI Core reads the plugin folders once,
in `system-ui/main.cpp` (`discoverPlugins`), and has no operation that takes one plugin away or reads it again. Qt is not
the reason:

- Each plugin has a QML engine of its own, and its view items, model and engine are released in `Registry::Entry::release()`
  (ivi-core/Registry.cpp), which ends by unloading the library.
- A plugin's view is a library that Theia's `NodeLibrary` opens with `dlopen(RTLD_NOW | RTLD_LOCAL)` and closes with
  `theia_node_unload` and then `dlclose` (Theia platform/runtime/library/NodeLibrary.cc).
- Its QML is in the library's resources (`qt_add_resources` in plugins/plugin.cmake). The view library registers no
  C++ types with QML. A plugin may bring another library that does, and that has to stay loaded (Navigation's
  libNavigationItems.so: two C++ types and MapLibre's threads, linked `-z nodelete`); see §4.5.

What is missing is the operation, and two things that keep an old and a new version apart (§4).

## 3. The operations

IVI Core gets three operations on its node (`ivi_core.art`, beside its other control operations), and a command for the
installer, `ivx-plugins add|replace|remove NAME`, which calls them and exits 0 on success, 1 with the reason.

| Operation | What IVI Core does |
|---|---|
| `add NAME` | Reads `<root>/NAME/plugin.yaml` from the plugin roots, as discovery does at start, judges it the same way, and shows it: its launcher in the bar, its menu, its cards. A plugin it already has is refused. |
| `replace NAME` | Releases the plugin (§5), reads its manifest again and loads it. If the plugin was open, its new version is opened at the same view path if the new menu has it, else at its first page. |
| `remove NAME` | Releases the plugin and takes it out of the bar, the menus (its `menu_of` grafts too) and Nina's words for screens. If it was open, Home is shown. |

The bar's model changes by single rows for `add` and `remove`, never by a reset. A refused plugin is on the Plugins card
with its reason. Each is answered once the plugin is shown (or gone), or refused with the reason. A refused `add` or `replace` leaves the
plugin as `discoverPlugins` would have left it: refused, with the reason on the Plugins card. Nothing else on screen is
created anew: the other plugins' items, the bar and Nina's panel stay the same objects.

## 4. Keeping two versions apart

1. **Each version at its own path.** The view lies at `<root>/NAME/view/<machine>/VERSION/`, inside the plugin's own
   folder as ivi-core/Plugin.cpp requires, for both roots. A library that `dlclose` leaves mapped (a GCC unique symbol, a
   thread still in it) cannot then hand its old code to the new version. The package manager takes the former version's
   files away in the same transaction; a mapped library stays usable until it is unloaded.
2. **Each version's QML at its own address.** plugins/plugin.cmake puts the version into the resource prefix,
   `/qt/qml/PREFIX/VERSION/`. Qt's ahead-of-time compiled QML is registered by URL for the whole process when a library is
   loaded, so the same URL from two versions is the old one's until the old library is really gone. IVI Core loads a
   plugin's pages by their address; a plugin that imports its own QML module by name is refused.
3. **QPluginLoader** (the features' path in Registry.cpp) sets its load hints explicitly to none before `setFileName`,
   so that its `unload()` unloads: Qt does not take its default PreventUnload back once the loader has a file name.

4. **The interface number** changes once, with these paths: every plugin is built and released again for it.
5. **A library that stays.** A plugin whose view folder holds a library linked `-z nodelete` says `view: {restart: true}`
   in plugin.yaml; plugins/plugin.cmake refuses the build when one has DF_1_NODELETE and the manifest does not say so. IVI
   Core answers `replace` and `remove` of such a plugin with a refusal that names it, and ivx-bundle then restarts the
   System UI for that plugin alone. A version in the library's name is not used: each update would leave a copy mapped.

## 5. Release, in order

What `Registry::Entry::release()` does now, made the start of `replace` and `remove`:

1. The plugin's items go out of the scene (the card, the panel, the pane, the aside, a moving item); the bar shows the
   plugin's launcher dimmed while it is replaced.
2. Its components and its engine are deleted, after `QQmlEngine::collectGarbage()`, on the Qt thread, with the event loop
   run once between so that no deferred deletion is left in its code.
3. Its model is revoked (`HostModel::revoke`), so a late call from the view goes nowhere.
4. Its node library is unloaded (`theia_node_unload`, `dlclose`); its handler thread has ended before.
5. A test-only check (below) reads `/proc/self/maps` for the old library's path.

## 6. The installer (ivx-bundle)

For one plugin, in place of restarting the System UI:

1. Lay the plugin's packages.
2. `theia-tree reload --check ivx-NAME` for its process group (IVX-PLT-SUP §5). A refusal or 1 fails the install.
3. `ivx-plugins replace NAME` (or `add NAME` for a new plugin). A failure fails the install.
4. The audio service restarts only when the plugin's sound section changed, as now.

Removal: `ivx-plugins remove NAME`, then the files away, then `theia-tree reload`. A System UI without `ivx-plugins` (one from before) is restarted
as before. On the way back only, a System UI that does not take the former version either is restarted, so that the car
ends as it was. Both are the old mechanism kept for failure, not a second way. The way back from a failed install is the
former package laid again and the same two calls. A bundle of the whole system keeps its restart of everything.

The command is one operation of IVI Core's node, `CarPluginLive {what, name}`; its answer comes within 10 s. A new plugin
is added before its process starts, so that IVI Core knows it when the process attaches.

## 7. Tests (ivx-hmi, unit tests under Bazel)

- LIVE-01: a test plugin, version 1, shown in its full view; version 2 laid at a new path; `replace`; version 2's text is
  shown, version 1's library is not in `/proc/self/maps`, and the bar, another plugin's card and Nina's panel are the same
  `QObject` as before (their addresses compared).
- LIVE-02: `replace` a plugin while its view path is open: the same path is open after; a path the new menu lacks opens the
  first page.
- LIVE-03: `add` a plugin laid after start: its launcher and its `menu_of` graft appear; `add` again is refused.
- LIVE-04: `remove` the open plugin: Home is shown, its launcher and graft are gone, Nina's words no longer find its pages,
  its library is not mapped.
- LIVE-05: a version 2 whose manifest is refused: the plugin is shown refused with the reason, nothing else changes.
- LIVE-06: a hundred `replace` in a row: the System UI's resident memory after the last is within 5% of after the first.
- LIVE-07: a feature loaded through QPluginLoader is not mapped after its release.
- The mutation script (ivi-core/mutate.py) gets one mutation per operation, each killed by these tests.

On the test Pi, after it lands: an update of Android Auto restarts its group alone; the System UI and Nina keep their pids.

## 8. Who does what

ivx-image implements: IVI Core's operations and release (ivx-hmi ivi-core, system-ui), the versioned paths and prefix
(plugins/plugin.cmake, the packages' recipes), `ivx-plugins`, and ivx-bundle's step. IVI Core stays layout only: these are
the plugins' lifecycle in the System UI, and no service logic goes in. revisor reviews against this page.
