# Knurl palette

The colors behind [Knurl](https://github.com/knurl-theme): four themes, Poster, Brass, Enamel and Patina, each in light and dark.

![Poster, Brass, Enamel and Patina, each in light and dark](preview.svg)

| Theme | Button | Link (light / dark) | Paper (light / dark) |
| --- | --- | --- | --- |
| Poster | `#c14c00` | `#931a00` / `#f39784` | `#ffffff` / `#202020` |
| Brass | `#9a620a` | `#825901` / `#d0ac40` | `#ffffff` / `#202020` |
| Enamel | `#2d53ca` | `#2447c5` / `#92aff0` | `#ffffff` / `#202020` |
| Patina | `#157839` | `#006d2f` / `#71c284` | `#ffffff` / `#202020` |

## What's in it

- **Themes:** four, each in light and dark. Each has its own background grays and one main color for keywords, links, selection and buttons.
- **Code colors:** seven, shared by all four themes. A theme's main color goes on keywords, and the cursor is orange in all of them.
- **Grays:** numbered by lightness, from 16 (darkest) to 100 (white). There's a neutral set, and each theme has its own.
- **Signal colors:** red, orange, yellow, green, cyan, blue, purple and pink, for errors, warnings, diffs and notes. They're the same in every theme.
- **Highlight:** a background color for highlighted text.

## Use

- `palette.json` has every color as hex and OKLCH.
- `palette.css` has the same colors as CSS variables. Set `data-knurl="poster-light"`, or any other theme and mode, on an element to choose it.

## Change a color

Colors are worked out in [OKLCH](https://oklch.com). Edit `build.py` and run `python3 build.py`. It checks that text stays readable (WCAG AA, APCA 55 for dark links), that keywords stay apart from error red for color-blind readers, and rewrites the other files.

Push to `main` and every theme follows. The push starts the **Release** workflow in every `knurl-theme` repository with the topic `knurl-port`, which rebuilds the theme and releases a new version if its colors changed. You can also run a theme's **Release** workflow by hand.

## Make a theme for another app

Give its repository a `build.py` that reads `palette.json` and writes the theme, and a workflow that calls [`theme.yml`](.github/workflows/theme.yml) from here. Name that workflow `release.yml`, let it be started by hand (`workflow_dispatch`), and give the repository the topic `knurl-port` so palette changes reach it. The [Obsidian theme](https://github.com/knurl-theme/obsidian) is a small one to copy.

Then [make its screenshots](https://github.com/knurl-theme/knurl-theme.github.io#add-an-app), which go in its README, its social preview and on [the site](https://knurl-theme.github.io).

## License

[MIT](LICENSE)
