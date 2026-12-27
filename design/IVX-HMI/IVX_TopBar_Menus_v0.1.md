# IVX-HMI-BAR v0.1: the top bar's menus that open in place

Status: design agreed by the owner, 27 December 2026 (an HTML prototype, approved on its first form). For M6.

## 1. What the owner asked

> "When user press the agenda button, it extends itself to the right like long ellipse, and 3 new buttons for the
> calendar, to-do list and notes appears. Then pressing the calendar button, user gets directly to the calendar. It's
> the same for the cabin. So when cabin is pressed, the cabin extends itself and add inside his ellipse seat, doors and
> charging. What we get from it, we remove tabs from the cabin and small button from agenda."

Before this change, a plugin's views were reached inside its page: Cabin had tabs for Seats, Doors and Charging, and
Agenda had small buttons in its card for Calendar, To-do and Notes.

## 2. Behaviour

- A launcher with views (Agenda, Cabin) is pressed: its pill widens to the right into a long ellipse, with one button
  per view inside it, after its own icon and name. The other launchers slide right to make room.
- At the same press the plugin's page opens on the view used last in this drive, or on its first view the first time.
  That view's button is lit (accent background, dark text). The open launcher shows an accent border on a faint accent
  fill, its name in a light accent.
- A view's button opens that view directly. No tabs or view buttons remain inside the page.
- Another launcher pressed (Home, Settings, any other) closes the open ellipse. Only one is open at a time, so the
  bar fits at 1280 px beside the clock and Nina's orb.
- A launcher without views behaves as today.
- Motion: the widening takes 0.28 s. With reduced motion asked for, the ellipse opens at once.
- Sizes on the 1280×400 centre screen: the pill 42 px tall, the view buttons 33 px inside it. The touch size of the view
  buttons is checked on the real screen; if it is too small, the bar grows rather than the buttons shrink.

## 3. Where it lives

- The bar is the System UI's (`ivx-hmi system-ui/qml/TopBar.qml`, its launchers from `FeatureModel`). This is not
  IVI Core, and IVI Core gains nothing (IVI Core is layout only).
- A plugin declares its views in its manifest's `ui` block: `"views": [{"id", "name", "icon"}]`, in their order.
  `FeatureModel` gains a `views` role. A plugin with none has a plain launcher.
- Pressing a view selects the plugin's full presentation with the view's id. The plugin's page receives the id and
  shows that view. This is navigation only: no Nina call and no service call is added.
- The plugins change in their own repositories:
  - Agenda, one of Nina's plugins shipped with the system, in ivx-hmi `plugins/agenda`: views calendar, todo, notes.
    The small view buttons leave its card.
  - Cabin, in ivx-cabin-plugin: views seats, doors, charging. Its tabs are removed.
- Live's page files (`web/live/`) are not changed.

## 4. Tests (M6 queue row 20)

- The bar: a launcher with views widens and shows them; one press opens the last-used view; a view's button opens its
  view; another launcher closes the ellipse; a plugin without views is unchanged; reduced motion opens without movement.
- Both plugins: their manifests carry the views; their pages open on the view given and have no tabs or view buttons
  left.
- The bar still fits 1280 px with either ellipse open, with the clock and Nina's orb shown.
