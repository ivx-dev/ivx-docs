# IVX-HMI-BAR v0.1: the top bar's menus that open in place

Status: design agreed by the owner, 27 December 2026 (an HTML prototype, approved on its first form). For M6.

## 1. What the owner asked

> "When user press the agenda button, it extends itself to the right like long ellipse, and 3 new buttons for the
> calendar, to-do list and notes appears. Then pressing the calendar button, user gets directly to the calendar. It's
> the same for the cabin. So when cabin is pressed, the cabin extends itself and add inside his ellipse seat, doors and
> charging. What we get from it, we remove tabs from the cabin and small button from agenda."

And, the same day:

> "please put also timers in agenda. Now they have their own menu button and card, and we don't really need them. to
> say that Nina to current should open directly the card she put attention on. and menu should react accordingly."

Before this change, a plugin's views were reached inside its page: Cabin had tabs for Seats, Doors and Charging, and
Agenda had small buttons in its card for Calendar, To-do and Notes.

## 2. Behaviour

- A launcher with views (Agenda, Cabin) is pressed: its pill widens to the right into a long ellipse, with one button
  per view inside it, after its own icon and name. The other launchers slide right to make room.
- At the same press the plugin opens on its own card if it has one, else on its default view (the owner's fix, the
  same day). **Agenda** has its own card (an overview of the four), so a press on Agenda opens it, and a press on Agenda
  again, from any of its views, comes back to it: the Agenda button is itself one of the ellipse's buttons and is lit
  while its card shows, so Agenda reads as five buttons, itself and its four views. **Cabin** has no card of its own:
  a press opens Seats, its default view, and Cabin's name stands as the ellipse's title, set off by a thin line, before
  its three views. The view shown is lit (accent background, dark text); the open launcher has an accent border on a
  faint accent fill.
- A view's button opens that view directly. No tabs or view buttons remain inside the page.
- Another launcher pressed (Home, Settings, any other) closes the open ellipse. Only one is open at a time, so the
  bar fits at 1280 px beside the clock and Nina's orb.
- A launcher without views behaves as today.
- **Timers join Agenda.** Agenda's views are Calendar, To-do, Notes and Timers. Timers has no launcher and no card of
  its own any more; its page is Agenda's fourth view.
- **Nina opens what she attends to.** When Nina turns to something (a timer she sets, tomorrow's calendar, the driver's
  seat, the charge), the screen opens that view directly, not the plugin's first page. The bar reacts as for a press:
  the plugin's ellipse opens with that view lit. Another ellipse that was open closes.
- Motion: the widening takes 0.28 s. With reduced motion asked for, the ellipse opens at once.
- Sizes on the 1280×400 centre screen: the pill 42 px tall, the view buttons 33 px inside it. The touch size of the view
  buttons is checked on the real screen; if it is too small, the bar grows rather than the buttons shrink.

## 3. Where it lives

- The bar is the System UI's (`ivx-hmi system-ui/qml/TopBar.qml`, its launchers from `FeatureModel`). This is not
  IVI Core. IVI Core gains two things and nothing else (landed in ivx-hmi 8932668): its manifest check lets `views`,
  `default_view` and `view_of` through, checked and unchanged, as it does the other `ui` keys; and it carries the view a
  page shows (`ivx.view`) exactly as it carries `room`. No transport, service call or logic. That this is within "IVI
  Core is layout only" is revisor's reading, put to the owner; if he rules otherwise, the view goes to the page by its URL
  and the keys by the System UI's own read of the manifest.
- A plugin declares its views in its manifest's `ui` block: `"views": [{"id", "name", "icon"}]`, in their order, and
  `"default_view"` when it has no card of its own (Cabin: `seats`). Without `default_view` its own full page is the
  card a press opens (Agenda).
  `FeatureModel` gains a `views` role. A plugin with none has a plain launcher.
- A plugin may give its page as a view of another plugin's launcher: Timers declares `"launcher": false` and
  `"view_of": {"plugin": "agenda", "id": "timers", "name": "Timers", "icon": "timer"}`. The bar puts it after the
  host's own views. Timers keeps its own node, logic and data; only its place in the bar changes. Its compact home card
  is withdrawn (its `card` presentation removed).
- Nina's screen request (`ScreenByWord`, from her screen plugin) gains an optional view: the word she names is a plugin
  or one of its views ("timers", "the calendar", "seats"). The System UI opens the plugin's full presentation on that
  view and the bar opens its ellipse with the view lit, exactly as for a press. A view's own name finds it, so
  "timers" opens Agenda › Timers. Nina decides when to turn to something; the System UI only shows it.
- Pressing a view selects the plugin's full presentation with the view's id. The plugin's page receives the id and
  shows that view. This is navigation only: no Nina call and no service call is added.
- The plugins change in their own repositories:
  - Agenda, one of Nina's plugins shipped with the system, in ivx-hmi `plugins/agenda`: views calendar, todo, notes.
    The small view buttons leave its card.
  - Cabin, in ivx-cabin-plugin: views seats, doors, charging. Its tabs are removed.
  - Timers, one of Nina's plugins, in ivx-hmi `plugins/timers`: launcher off, `view_of` Agenda, home card withdrawn.
  - Nina's screen plugin and her rules: name the view she attends to when she turns the screen.
- Live's page files (`web/live/`) are not changed.

## 4. Tests (M6 queue row 20)

- The bar: a launcher with views widens and shows them; Agenda opens its own card, and again from any of its views;
  Cabin opens Seats; a view's button opens its view; another launcher closes the ellipse; a plugin without views is unchanged; reduced motion opens without movement.
- Both plugins: their manifests carry the views; their pages open on the view given and have no tabs or view buttons
  left.
- Timers: no launcher and no home card; reached as Agenda › Timers; its timers run and ring as before.
- Nina: "set a timer for ten minutes" opens Agenda › Timers with the ellipse open and Timers lit; "what is on
  tomorrow" opens Agenda › Calendar; "warm my seat" opens Cabin › Seats; an ellipse already open for another plugin
  closes.
- The bar still fits 1280 px with either ellipse open, with the clock and Nina's orb shown.
