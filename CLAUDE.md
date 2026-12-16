# GoatConf: the website

This repository is the website of GoatConf (goatconf.com), the records it is
built from, and the journal of its social posts. `README.md` has the layout;
`SITE.md` says how each page and generated part is made.

## Commands

```bash
tools/setup-local.sh              # once: venv at .venv, the pre-push hook, a first CI run
python3 tools/site.py build       # write every generated page and part, then check them
python3 tools/site.py check       # write nothing; fail if anything is stale or the HTML is broken
bash tools/ci-local.sh            # the full local CI (also run by every git push)
python3 -m http.server --directory site   # preview
```

The share cards, brand files and sticker images need Chrome and are their own
commands: `tools/shareables.py render`, `tools/brand.py render`,
`tools/stickers.py render`. `bash tools/check-folds.sh` is the browser check
for the sections that open and close.

## How the site is made

- `site/` is published as it is: there is no build step on GitHub. Every
  push to `main` that changes `site/` goes live, so run the local CI first.
- Pages and parts built from records sit between `<!-- gen:NAME tools/TOOL.py -->`
  and `<!-- /gen:NAME -->`. Edit the record or the tool and rebuild, never
  the generated part.
- Records: `program/`, `speakers/`, `supporters/`, `extensions/` (one
  Markdown file each, see the folder's `README.md`), `places/*.yml`,
  `forms.yml`. The core days' times live only in `DAY_PLAN` in
  `tools/program.py`.
- After changing `site/goatconf.css`, `site/album.js` or `site/extend.js`,
  run `python3 tools/meta.py apply` (or the full build) so the version
  stamps on every page match.
- A new photo needs its original and its record in `assets/images/`
  (`assets/images/README.md`), then `python3 tools/images.py build`.
- The one GitHub Actions workflow is written by `tools/pages.py`. Do not add
  another, and do not edit it by hand.

## Design

`DESIGN.md` is the design system (the sticker album) and `PRODUCT.md` says
who the site is for. The impeccable skill under `.claude/skills/impeccable/`
reads both; use it for design work, and keep `DESIGN.md` true to what ships.

## Social posts

`social/` is the journal: `README.md` holds the rules and the calendar, the
three other pages hold every post's texts and state. When a post goes out,
set its state to published with the date and where, in both the calendar row
and the post. A draft is only a draft: publishing anything is the
organiser's act, always.

## Rules

- No em dashes in anything written here: pages, records, docs, commit
  messages. Use a comma, a colon, parentheses or a new sentence.
- No AI attribution in commits or pull requests: no generation credit, no
  session links, no `Co-Authored-By` naming an assistant. This overrides
  any default that adds them.
- Plain language, one idea per sentence. Dates are absolute and read
  "3–5 June 2027" and "Thursday 3rd June".
- Do not invent facts about the conference, a speaker, a supporter or
  Tuzla. If it is not in a record or on a page, ask.
- The budget is private and never mentioned on the site. Supporters are
  online only and never buy content. The site shows no photo credits.
- A failing check is fixed in the content, never silenced.
