# GoatConf

The website of GoatConf, a free conference in Tuzla, Bosnia and Herzegovina,
on 3 to 5 June 2027, published at [goatconf.com](https://goatconf.com), with
the records it is built from and the journal of its social posts.

Anyone can add a side event, workshop, hub or activity by pull request: add
a file under `extensions/` (see `extensions/README.md`), or use the form on
[Make it yours](https://goatconf.com/extend).

## Layout

- `site/`: the website, plain HTML and CSS, published as it is (see
  [`SITE.md`](SITE.md)).
- `program/`, `speakers/`, `supporters/`, `extensions/`: one file per
  accepted session, speaker, supporter and event people add, built into the
  site (each folder has a `README.md`).
- `places/`: `places.yml`, the places to eat and stay on the travel page,
  and `venues.yml`, the places in Tuzla a host could ask.
- `forms.yml`: the addresses of the Google Forms and the Luma event the site
  links to.
- `social/`: the journal of social posts, the calendar to June 2027 with
  every text and what was published (start at `social/README.md`).
- `tools/`: the generators that build and check the site (`site.py` runs
  them all), the share cards and brand files, and the local CI.
- `tests/`: the tests of the tools and of the site's pages.
- `assets/`: the photos' originals with their licence records
  (`assets/images/README.md`), the fonts, the brand lettering and the map
  data. `art/goat/manifest.json` lists the goat's painted masters, which are
  not in the repository.
- [`DESIGN.md`](DESIGN.md), [`PRODUCT.md`](PRODUCT.md): the design system
  and what the site is for.

## Getting started

```bash
tools/setup-local.sh          # venv at .venv, the git hook, and a first CI run
bash tools/ci-local.sh        # the full CI, any time
python3 tools/site.py build   # rebuild every generated page and part of the site
python3 -m http.server --directory site   # look at it
```

CI is local only. The one GitHub Actions workflow publishes `site/` to
GitHub Pages on every push to `main` that changes it, and checks nothing.
Every `git push` runs `tools/ci-local.sh` first and is refused if a step
fails.

Two rules hold for everything written here: no em dashes, and no AI
attribution in commits. The local CI checks both.

## Licence

The code and the writing in this repository are under the Apache License,
Version 2.0 (`LICENSE`); copies published before 28 October 2026 were under
the MIT licence. The GoatConf brand is not: the name, logo, coin and seal,
the goat mascot and every painted goat, the stickers and the share cards are
© 2026 Muhamed Isabegović, all rights reserved, and may be shared unchanged
to talk about or promote GoatConf (`NOTICE`). Neither covers what belongs to
others: the photos (their provenance and licences are in `assets/images/`,
and the food photos are not freely licensed), the speakers' photos and the
supporters' logos, the fonts (SIL Open Font License,
`site/fonts/LICENSE.md`) and the map data (© OpenStreetMap contributors).
