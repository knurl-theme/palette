# Knurl palette

The colors behind [Knurl](https://github.com/knurl-theme): four sibling themes, Poster, Plywood, Enamel and Gouache, in light and dark.

![Poster, Plywood, Enamel and Gouache, each in light and dark](preview.svg)

| Sibling | Button | Link in light | Link in dark | Paper (light / dark) |
| --- | --- | --- | --- | --- |
| Poster | `#c14c00` | `#931a00` | `#e79f75` | `#f5f8fa` / `#161819` |
| Plywood | `#9a620a` | `#825901` | `#d5a95c` | `#f5f8fa` / `#171a1c` |
| Enamel | `#2d53ca` | `#2447c5` | `#92aff0` | `#f6f8fa` / `#14171b` |
| Gouache | `#057567` | `#026864` | `#69beb8` | `#f5f8f8` / `#161b1a` |

## What's in it

- **Siblings.** Each one has its own paper (slightly cool grays that lean toward its ground), its own lead pigment on keywords, links, selections and the button, and its code colors.
- **Pigments.** Seven, shared by every sibling: vermilion, avocado, rhodamine, gold, viridian, cobalt and violet. A sibling's lead colors its keywords and vermilion takes the lead's usual token. A vermilion-orange cursor marks them all.
- **Grays.** Named by lightness. The neutral set is here too; each sibling carries its own.
- **Signals.** Red, orange, yellow, green, cyan, blue, purple and pink, for errors, warnings, diffs and callouts. The same in every sibling.
- **Highlight.** A marker pen, to sit behind text.

## Use

- `palette.json` has every color as hex and OKLCH.
- `palette.css` has the same colors as CSS variables. Set `data-knurl="poster-light"`, or any other sibling and mode, on an element to choose it.

## Change a color

Colors are worked out in [OKLCH](https://oklch.com). Edit `build.py` and run `python3 build.py`. It checks that text stays readable (WCAG AA, APCA 55 for dark links), that keywords stay apart from error red for color-blind readers, and rewrites the other files.

Push to `main` and every theme follows. The push starts the **Release** workflow in every `knurl-theme` repository with the topic `knurl-port`, which rebuilds the theme and releases a new version if its colors changed. You can also run a theme's **Release** workflow by hand.

## Make a theme for another app

Give its repository a `build.py` that reads `palette.json` and writes the theme, and a workflow that calls [`theme.yml`](.github/workflows/theme.yml) from here. Name that workflow `release.yml`, let it be started by hand (`workflow_dispatch`), and give the repository the topic `knurl-port` so palette changes reach it. The [Obsidian theme](https://github.com/knurl-theme/obsidian) is a small one to copy.

Then [make its screenshots](https://github.com/knurl-theme/knurl-theme.github.io#add-an-app), which go in its README, its social preview and on [the site](https://knurl-theme.github.io).

## License

[MIT](LICENSE)
