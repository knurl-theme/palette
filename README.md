# Knurl palette

The colors behind [Knurl](https://github.com/knurl-theme): neutral grays and four accents, in light and dark.

![Cobalt, Copper, Garnet and Malachite, each in light and dark](preview.svg)

| Accent | Button | Link in light | Link in dark |
| --- | --- | --- | --- |
| Cobalt | `#0171e3` | `#0065ce` | `#6eacff` |
| Copper | `#be5611` | `#b44e00` | `#fa8c52` |
| Garnet | `#cd2b52` | `#cc2a51` | `#ff8393` |
| Malachite | `#2a8630` | `#207e28` | `#64bd65` |

## Use

- `palette.json` has every color as hex and OKLCH.
- `palette.css` has the same colors as CSS variables. Set `data-knurl="cobalt-light"`, or any other accent and mode, on an element to choose its accent.

## Change a color

Colors are worked out in [OKLCH](https://oklch.com) so the accents carry the same weight. Edit `build.py` and run `python3 build.py`. It checks that text stays readable (WCAG AA) and rewrites the other files.

## License

[MIT](LICENSE)
