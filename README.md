# openSUSE Christmas sweater wallpapers

Pixel-art 4K (3840x2160) wallpapers based on the actual Christmas sweater
from Hack Week 2025: chameleons, snowmen, penguins and snowflakes around an
"openSUSE" logotype. The chameleons were traced from close-up photos of
the sweater; the sweater itself says "SUSE", the wallpapers say "openSUSE".

* `leap16/opensuse-christmas-sweater.svg` – original sweater colors
* `leap16/opensuse-christmas-lcp.svg` – openSUSE LCP color palette
* `leap16/opensuse-christmas-kudos.svg` – inspired by the [openSUSE Kudos](https://github.com/openSUSE/kudos)
  winter theme: frost-blue night, the snow-capped kudos heart with its chameleon
  tail, the red/white winter scarf of the Geeko guide and Radish Red fair-isle borders

Layout follows [openSUSE/wallpapers](https://github.com/openSUSE/wallpapers):
SVGs live in `leap*/`, GNOME metadata in `wallpapers-leap*.xml`, and
`make install DESTDIR=...` renders PNGs with `rsvg-convert`.

## Credits

`assets/kudos-heart.svg` is the heart, snow cap and chameleon tail cut out of
the [openSUSE Kudos](https://github.com/openSUSE/kudos) winter logo
(`frontend/public/logo-winter.svg`, Apache-2.0; heart based on a public
domain pixel-art heart from freesvg.org). `gen.py` embeds it as a vector
symbol in the Kudos variant.

## Regenerating

Sprites and palettes are plain text in `gen.py`:

    python3 gen.py
