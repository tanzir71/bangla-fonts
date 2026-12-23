# Bangla Fonts

Twenty-one typefaces drawn by code, a static site, and a one-command release. If `handover/START.md` exists, read it first.

## Commands

```
python tools/build.py site         the website only; leave out `site` to build everything
python tools/check.py --quick      a few seconds; run it often
python tools/check.py              every check; must pass before a release
python tools/package.py            the release zips, in dist/
python tools/release.py 1.0.1      cut a release and verify it is live
python -m http.server -d docs      preview the site
```

## Layout

- `source/` skeletons and font builder. `glyphs.py` and `latin.py` hold the letters, `cursive.py` the pen skeletons of Kolom, `sans.py` those of the plain and ancient faces, `neighbours.py` those that learn from a neighbouring script, `cells.py` the hand-set pixels, `families.py` the settings, `engine.py`, `pen.py` and `pixel.py` the drawing code, `plates.py` the pictures on the site
- `source/draw.py` draws all fonts. `tools/` has the commands above, and `library.py` with what they share
- `fonts/`, `css/`, `docs/`, `site/start/` and `site/img/plates/` are generated and committed. Never edit them by hand
- `site/` templates, styles and script for the website
- `data/families.json` names, notes, inspiration, uses, colours and samples. The site and the CSS read from it
- `tests/shaping.json` the glyphs each test word must produce, `tests/look.html` every style on one page

## Rules

- Generated files are committed because GitHub Pages serves `docs/` and jsDelivr serves `css/` and `fonts/` straight from the tag
- Builds are byte-identical. If a rebuild changes a file you did not mean to change, stop and find out why
- After changing a letter, open `tests/look.html` and look at every family before committing. Passing checks does not mean it looks right
- A published tag never moves. Fix mistakes in the next patch version
- No GitHub Actions. Commit straight to `main`
- No italics anywhere in the site
- SemiBold is made between Regular and Bold by `between()` in `families.py`. Change those two, not SemiBold
