# IVX-HMI-DAY v0.1: day and night, in Solarized light and dark

Status: design agreed by the owner, 27 December 2026 (an HTML prototype). For M6.

## 1. What the owner asked

> "car is in different lighting condition in day and at night ... it certainly shouldn't stop us to use two different
> color schemes and switch them on the sunset and sunrise ... So I propose for us to use solarized color scheme ...
> Thus we have in settings switch, which is auto light and dark for the color scheme ... Technically it means that we
> need changes in the Qt to apply styles and changes in the style sheet for the webview components."

The colour map is Solarized's own (ethanschoonover.com/solarized), with its usage roles. Orange is the accent: "we use
orange buttons and orange images for background". Nina's scene images as backgrounds were tried in both modes: "it
works splendidly ... totally compatible".

## 2. Behaviour

- Settings › Appearance: **Auto · Light · Dark**. Auto is the default.
- Auto: light from sunrise to sunset at the car's position, dark otherwise. A few minutes of hysteresis around each
  change; no switching in tunnels. The change fades in 0.6 s, at once when reduced motion is asked for.
- Light or Dark: held until the person chooses Auto again.
- The navigation map uses its day style in light and its night style in dark.
- Nina's images (her scenes, her face) keep their own colours in both modes; their panel is framed in the theme's
  line colour and fades into the theme's background under her name.

## 3. Colours

Solarized's sixteen values exactly. Roles:

| Role | Dark | Light |
|---|---|---|
| Background | base03 `#002b36` | base3 `#fdf6e3` |
| Surfaces, button fills, card lines | base02 `#073642` | base2 `#eee8d5` |
| Primary text, headings | base1 `#93a1a1` (5.6:1) | base02 `#073642` (12:1) |
| Secondary text | base0 `#839496` (4.75:1) | base01 `#586e75` (5.0:1) |
| Accent: selected tab, selected choice, Nina's dot, markers | orange `#cb4b16`, text on it base3 | the same |
| Route on the map, links | blue `#268bd2` | the same |

Light mode's primary text is one step stronger than Solarized's body tone (base00 is 4.1:1 on base3, too faint in
sunlight). Text on an orange fill is 4.27:1, so it is set at 17 px semibold or larger. Secondary text sits on the
background, not on a surface (base0 on base02 is 4.1:1).

## 3a. Notes from the owner, to experiment with (not yet decided)

The owner, the same day: "Especially I like the shading you use it on the Nina images, the lower part,
semi-transparent into background. I think we should use this effect also on the Nina's cards. just keep as notes. We
will experiment." And: "solarized give us not only background but also colors for visual elements. I was worrying a bit
that we have kind of black-white design, but now it looks much better."

- **The fade under Nina's images**: the lower part of an image goes semi-transparent into the theme's background (in
  the prototype a gradient from the background at 0 % to the background at full, reached at 62 % of a 40 px-plus
  band, with her name and state on it). To try on Nina's cards as well.
- **Accents as colours of things, not only of buttons**: Solarized's accents give the visual elements their colours,
  as the prototype's agenda events had (blue, violet, orange markers per kind). To try further: one accent per kind of
  thing (calendar events, timers, routes, people), always with a label or shape as well, never colour alone.

## 4. Where it lives

- **The day/night signal** is VSS `Vehicle.Cabin.Infotainment.HMI.DayNightMode` (DAY | NIGHT). A small provider
  computes it from the car's position (`Vehicle.CurrentLocation`) and the clock with the usual solar formula, no
  server needed. With no position fix it computes the sun for the vehicle observer's area cell (the place the weather
  plugin is given); with neither it holds the last value, and it starts as NIGHT. No network call; no position or cell in a log. It publishes to
  the Databroker.
- **The setting** is drawn in the settings card (`ivx-hmi plugins/settings/web/car.js`); Nina is its presenter, keeps
  it in the one profile, and tells the System UI. No logic and no transport are added to IVI Core.
- **Qt:** the System UI's `Theme.qml` gets two palettes behind named roles (background, surface, line, text, muted,
  accent, link). The colour literals in about 30 QML files move to those roles. The System UI follows DayNightMode when
  the setting is Auto.
- **Our web views** (settings card, our plugins' own pages): CSS variables for the same roles, set on each web view's
  root by the System UI with `color-scheme`.
- **Live's cards** (`web/live/`, byte-for-byte Nina Live, colour literals and few variables) are not edited. For M6,
  `car.js` carries an override stylesheet per mode for Live's classes, with a test in each mode, since it breaks when
  Live's markup moves. Moving Live to CSS variables upstream is the owner's decision (Nina Live's pin does not move).
- **The map:** ivx-nav-plugin switches its style on the same signal.

## 5. Licence

Solarized is MIT-licensed (its repository, altercation/solarized, LICENSE). Its colour values are used as a palette;
the attribution and the MIT notice go in the theme file's header and in NOTICE.

## 6. Tests (M6 queue row 21)

- Theme: every role resolves in both palettes; no colour literal is left in System UI QML outside `Theme.qml`.
- Contrast: each text role on its background meets the ratios in §3 (a host test computing them).
- Auto: DayNightMode from position and time for fixed cases (a winter and a summer day, a northern position at
  midsummer and midwinter, a day line crossed); hysteresis holds near sunset; no fix uses the weather server's times.
- The setting: Auto/Light/Dark from the card through Nina to the System UI; it survives a restart; Light and Dark hold
  against DayNightMode.
- Web: our pages follow the mode; Live's cards are readable in both (a picture per mode, and the contrast of their
  text measured).
- Map: day and night styles follow the mode.
