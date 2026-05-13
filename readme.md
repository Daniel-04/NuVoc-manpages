# NuVoc manpage generator

This script downloads the J NuVoc vocabulary pages and converts them into manpages.

## Requirements

* Python 3 (much to my shame)
* requests
* beautifulsoup4
* A working man system (man, mandb optional)

```bash
pip install requests beautifulsoup4
```

## Build

Run:

python build_manpages.py

This will:

* download NuVoc HTML pages into ./html
* generate manpages into ./man1

## Install

Run:

./install.sh

This will:

* copy manpages into ~/.local/share/man/man1
* create symlinks for primitives
* update the man database if mandb is available

## Notes

* The HTML parsing is terrible and may break if the NuVoc layout changes
* Some tables are slightly broken, like those in `Inverses.1`
* Pandoc could do a much better job of this, but the pages would not look the way I wanted them to
* Forward slash and dot primitive names just cant be aliased, use `man slash`, `man slashco`, and `man slashdot`

