# Knurl palette

The colors behind [Knurl](https://github.com/knurl-theme): neutral grays, four accents and the colors that go with them, in light and dark.

![Cobalt, Copper, Garnet and Malachite, each in light and dark](preview.svg)

| Accent | Button | Link in light | Link in dark |
| --- | --- | --- | --- |
| Cobalt | `#0171e3` | `#0063c9` | `#6eacff` |
| Copper | `#be5611` | `#aa4900` | `#fa8c52` |
| Garnet | `#cd2b52` | `#c4204b` | `#ff8393` |
| Malachite | `#2a8630` | `#15761f` | `#64bd65` |

## What's in it

- **Grays.** Named by lightness, for surfaces and text.
- **Accents.** Each has shades for links, buttons, selections and tints.
- **Signals.** Red, orange, yellow, green, cyan, blue, purple and pink, for errors, warnings, diffs and callouts. Orange, green and blue are the accents.
- **Code.** Each accent comes with colors for strings, numbers, types, members, functions and decorators. They stay clear of the accent, which keeps keywords to itself.
- **Highlight.** A marker pen, to sit behind text.

## Use

- `palette.json` has every color as hex and OKLCH.
- `palette.css` has the same colors as CSS variables. Set `data-knurl="cobalt-light"`, or any other accent and mode, on an element to choose its accent.

## Change a color

Colors are worked out in [OKLCH](https://oklch.com) so the accents carry the same weight. Edit `build.py` and run `python3 build.py`. It checks that text stays readable (WCAG AA) and rewrites the other files.

Push to `main` and every theme follows. The push starts the **Release** workflow in every `knurl-theme` repository with the topic `knurl-port`, which rebuilds the theme and releases a new version if its colors changed. You can also run a theme's **Release** workflow by hand.

## Make a theme for another app

Give its repository a `build.py` that reads `palette.json` and writes the theme, and a workflow that calls [`theme.yml`](.github/workflows/theme.yml) from here. Name that workflow `release.yml`, let it be started by hand (`workflow_dispatch`), and give the repository the topic `knurl-port` so palette changes reach it. The [Obsidian theme](https://github.com/knurl-theme/obsidian) is a small one to copy.

Then [make its screenshots](https://github.com/knurl-theme/knurl-theme.github.io#add-an-app), which go in its README, its social preview and on [the site](https://knurl-theme.github.io).

## License

[MIT](LICENSE)
