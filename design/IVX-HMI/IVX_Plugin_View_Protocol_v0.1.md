# IVX-HMI-VIEW v0.1: what a plugin's view tells IVI Core, and what it is told

Status: design agreed by the owner, 27 December 2026, on the HTML prototype "Top bar: a plugin's menu as a tree, with
breadcrumbs". For M6. It extends IVX-HMI-BAR v0.1 (the top bar's menus) and IVX-HMI-DAY v0.1 (Solarized day and
night), and replaces BAR §3's `views` and `default_view` with a tree.

## 1. What the owner asked

> "most important that plugins has this API as protocol. So plugins give to the Ivy core protocol for layout
> preferences and menu, and receive back color scheme."

> "The plugin should declare his [own] menu as [a tree]. So the root node is obviously the plugin, and subnodes is the tab,
> and each node, including the root node, can be inhabited with card or not. So this will cover the case when we have
> agenda card but not cabin card. And just to be complete, each card, each menu item can grow tree down, so each sub
> item could have sub items. And considering that we have limited the top bar, we need the way to collapse it. So if
> we expand, for example, agenda, we can click calendar and then back agenda. Agenda show his [own] card, and second
> click on agenda just collapse the menu. On sublevel, it's allow us to move freely over the tree. It's not zipper
> structure, it's more like tree and breadcrumbs."

> "Solarized is nice. It works everywhere and in HTML, but not in the Qt apps. So another part of protocol from ivi
> core to plugin is to ask to use the color scheme."

On the prototype: "It works for 2 levels, use it", and "collapsing menu button just to the icons, it's also very nice
find". Nina's picture: corners only, fading quickly, nothing over the middle ("this is the right amount of fading").

## 2. The protocol

One exchange, for Qt views and web views alike. IVI Core stays layout only: it checks what a plugin declares and passes
it on unchanged, and it hands each view what the System UI decided. It adds no transport, service call or logic.

**Up, once, in the manifest (`plugin.yaml`, its `view` block):**

| key | what it says | since |
|---|---|---|
| `presentations` | the kinds it can be shown as (full, card, pane) and, for a pane, `folded`, `on_full`, `priority`, `parked` | IVX-HMI |
| `one_face` | why its look does not change with the room | IVX-HMI |
| `look` | `own`: its view draws its own look (approved per plugin) | IVX-HMI |
| `launcher`, `order`, `icon`, `title` | its button in the top bar | IVX-HMI |
| `menu` | its menu tree, below | **new** |
| `menu_of` | its full page is a node in another plugin's tree, below | **new**, replaces `view_of` |

**Down, all the time, to its view (Qt: `model.*`; web: `ivx.*` and an event on each change):**

| name | what it is | since |
|---|---|---|
| `room` | `third`, `two_thirds` or `whole` | IVX-HMI |
| `folded` | its pane is folded away | IVX-HMI |
| `view` | the node its full page shows, as a path: `calendar/day`; empty for the root | BAR, now a path |
| `mode` | `day` or `night` | DAY |
| `scheme` | the colour roles for that mode, below | **new** |

## 3. The menu tree

```yaml
view:
  title: Agenda
  icon: agenda
  menu:
    card: true                       # the root, the plugin itself, has a card of its own
    items:
      - id: calendar
        name: Calendar
        items:                       # any node may have items, to three levels below the root
          - {id: day, name: Day}
          - {id: week, name: Week}
          - {id: month, name: Month}
      - {id: todo, name: To-do}
      - {id: notes, name: Notes}
```

```yaml
view:
  title: Cabin
  menu:
    card: false                      # Cabin has no card of its own: a press opens Seats, its first node with one
    items:
      - id: seats
        name: Seats
        items: [{id: driver, name: Driver}, {id: passenger, name: Passenger}, {id: rear, name: Rear}]
      - {id: doors, name: Doors}
      - id: charging
        name: Charging
        items: [{id: limit, name: Limit}, {id: schedule, name: Schedule}]
```

- A node is `{id, name, icon?, card?, items?}`. `card` is true unless said otherwise: the node has a page of its own.
  The root takes its name and icon from `title` and `icon`.
- A node without a card opens the first node below it that has one, depth first. IVI Core refuses a tree where some node
  has no card and nothing under it has one.
- Ids are unique in the whole tree, and are `[a-z][a-z0-9_-]{0,31}`; a name is at most 12 characters. At most three
  levels below the root, at most 8 items under one node; IVI Core refuses more.
- `menu_of: {plugin: agenda, under: "", id: timers, name: Timers}` puts this plugin's full page as a node of another's
  tree, under the node with the path given (empty: under the root), after that node's own items. It needs
  `launcher: false` and a full presentation, as `view_of` did. Timers is so.
- A manifest of before, with `views` and `default_view`, is read as a one-level tree: `views` are the items, the root
  has a card unless `default_view` is given, and `default_view` moves to the front of the items. It is accepted until
  every plugin in the marketplace has a `menu`, then it is refused.

## 4. The bar

As in the prototype, on the 1280×400 centre screen.

- A press on a closed launcher opens its menu at the root: the root's card shows (or its first node with a card), and
  the root's items stand in its ellipse.
- A press on an item goes there. An item with items under it is marked ▾; going to it shows its items in the ellipse,
  and the levels passed stand as breadcrumbs between the root and the items: `Agenda › Calendar | Day Week Month`.
  A breadcrumb goes back to that level. An item without items keeps its siblings in view, lit.
- A press on the root, from any deeper level, goes back to the root. A press on the root while it is at the root folds
  the menu: the ellipse closes, the page shown stays.
- While a menu is open, every other launcher shows its icon alone; their names come back when it is folded. That keeps
  any open tree inside 910 px beside the clock.
- Another launcher pressed folds the open menu. One menu is open at a time.
- Nina turning the screen to a node (`ScreenByWord` with a node's id or name: "the week", "the driver's seat") opens the
  menu along its path with the node lit, exactly as presses would.
- The ellipse widens in 0.28 s; with reduced motion asked for, at once.

## 5. The colour scheme

Every view is given the scheme and draws with it. A view draws no colour of its own, except in pictures
(icons drawn in full colour, photographs, a film, a map's tiles).

- Qt: `model.scheme` is an object of the roles below, of the mode `model.mode`; it changes with the mode. A plugin that
  uses the catalog already has it through `Look`; one with `look: own` reads `model.scheme`.
- Web: the same roles as CSS variables, `--ivx-bg` and so on, which `web/ivx.js` sets already.
- The roles, with the same names in both (CSS writes `accent-text` for `accentText`): `bg`, `surface`, `line`, `text`,
  `muted`, `accent`, `accentText`, `link`, `warn`, `shadow`, `clear`, and Solarized's eight accents `yellow`, `orange`,
  `red`, `magenta`, `violet`, `blue`, `cyan`, `green`; and `mode`. Values: IVX-HMI-DAY §3, in `ivi-core/Scheme.h` for Qt
  and `web/ivx.js` for pages, compared with each other and with the System UI's Theme and the catalog's Look by
  `tests/theme/theme_test.py`.
- The plugin interface number does not move: `model.scheme` is an addition. A plugin that reads it needs a car whose
  IVI Core gives it, from ivx-hmi's next bundle on.
- A check refuses colour literals in a plugin's QML and CSS outside a picture, in each plugin's repository (the
  catalog's lint does so for the catalog already).

## 6. Nina's panel

Her scene image as it is, at full contrast. Only its four corners fade into the ground (`bg` of the mode): from the
ground at the corner to 60 % of it at 50 px and to nothing at 130 px, measured from the corner. The middle of the image
has no fade or vignette. The name strip at the bottom keeps its fade into the ground. The frame line around the panel is
gone.

## 7. Where it lives

- IVI Core (`ivx-hmi ivi-core/Plugin.cpp`): check `menu` and `menu_of`, read `views`/`default_view` as a tree, and pass
  them on; carry `view` as a path; give `scheme` beside `mode` (`HostModel`, `Registry::setMode`).
- The System UI (`system-ui/qml/TopBar.qml`, `FeatureModel`): the tree, the breadcrumbs, the fold and the icons-only
  launchers; `ScreenByWord` by any node.
- Nina's panel (`nina-qt`): the corner fade; her own colours from the scheme (claudia's contract 4 branch carries the
  mode to her).
- The plugins, each in its own repository: Agenda (`plugins/agenda`, its calendar's day, week and month as nodes),
  Timers (`menu_of`), Cabin (ivx-cabin-plugin: seats with its three, doors, charging with its two), and the views that
  draw their own colours today, which change to the scheme by their owners: ivx-nav-plugin (6 views), ivx-hvac-plugin
  (the owner's own, 30 views), nina-qt (7 views).
- Live's page files (`web/live/`) are not changed.

## 8. Tests (M6 queue row 20, again)

- The manifest: a tree is passed on unchanged; refused are an id twice, a fourth level, nine items, a node with no
  card and none below it, `menu_of` with a launcher, `menu_of` under a path that is not there; `views` of before reads as
  the same tree as its `menu` would.
- The bar: open at the root on its card; Cabin opens Seats; an item with items shows them with the breadcrumb; a
  breadcrumb goes back; the root goes back to the root and, at the root, folds; others show icons alone while one is
  open; the open tree fits 910 px at three levels; reduced motion opens without movement.
- Nina: "the week" opens Agenda › Calendar › Week with both levels open; "warm my seat" opens Cabin › Seats › Driver.
- The scheme: each view is given the same roles as `ivx.js`, in both modes, and again on a change; a plugin's QML with a
  colour literal is refused by its repository's check.
- Nina's panel: the corners fade to the ground in both modes; the middle of her image is unchanged (a pixel compare).
