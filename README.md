# Bangla Fonts

Twenty-one open typefaces in forty-six styles: twenty for Bangla, and one for English that is written the Bangla way.

[See and try them](https://tanzir71.github.io/bangla-fonts/) · [Download](https://github.com/tanzir71/bangla-fonts/releases/latest)

![The names of the typefaces, each set in its own face](docs/img/specimen.png)

| Typeface | Meaning | Styles | Inspiration | Good for |
|---|---|---|---|---|
| Janala জানালা | Window | Light, Regular, SemiBold, Bold | Janna LT and squared Kufi shop signs, with the even strokes of a grotesk. | Signs, apps, headlines and brand names. |
| Jontro যন্ত্র | Machine | Regular, SemiBold, Bold | Chakra Petch: a square sans with its corners cut off. | Game titles, tech events, dashboards and sport. |
| Bindu বিন্দু | Dot | Regular | Bitcount, and the lit boards at railway stations. | Timetables, countdowns, LED-style signs and album art. |
| Puthi পুঁথি | Manuscript | Regular | Palm-leaf and paper manuscripts, with the pointed arches of Metamorphous. | History books, folk tales, museum labels and menus. |
| Chouko চৌকো | Square | Regular | DotGothic16, and the screens of early phones and consoles. | Games, stickers, event posters and small screens. |
| Chhata ছাতা | Umbrella | Regular, SemiBold, Bold | Odia, which puts a curved roof over every letter. | Logos, covers, festival posters and short headlines. |
| Uthan উঠান | Courtyard | Regular, SemiBold, Bold | Kawi, the old script of Java, with square letters and flat floors. | Signs, interfaces, game titles and tight layouts. |
| Dheu ঢেউ | Wave | Regular | The low, wide hand of Balinese writing and the long strokes of Jawi. | Invitations, film credits, titles and certificates. |
| Nolok নোলক | Nose ring | Regular | The small ring that begins traditional Thai letters. | Packaging, children's books, cafes and brands. |
| Bera বেড়া | Fence | Regular, SemiBold, Bold | Javanese writing, where tall, equal legs are joined by arches. | Posters, book spines and one-line headlines. |
| Dolna দোলনা | Swing | Regular, SemiBold, Bold | The Bangla matra. English letters hang from one line, which breaks where Bangla breaks it. | English beside Bangla: signs, covers and bilingual logos. |
| Nirob নীরব | Silent | Light, Regular, SemiBold, Bold | Helvetica, and the wish for a Bangla face with the same calm. | Wayfinding, forms, reports and logos. |
| Doptor দপ্তর | Office | Regular, SemiBold, Bold | Fira Sans: open shapes, and ends that lean a little like handwriting. | Office documents, dashboards and app text. |
| Hisab হিসাব | Accounts | Regular, SemiBold, Bold | IBM Plex Sans Devanagari: drawn like a precise part, with solid joins. | Tables, invoices, labels and small text. |
| Britto বৃত্ত | Circle | Light, Regular, SemiBold, Bold | Futura: circles, straight lines and sharp points. | Headlines, posters and logos. |
| Minar মিনার | Tower | Medium | Tall, narrow newspaper headlines. | Long headlines, posters, tickets and narrow columns. |
| Dalan দালান | Building | Black | Names painted and cut on old buildings, where curves become corners. | Shop fronts, book covers and posters. |
| Nodi নদী | River | Regular | Rounded grotesks, and the slow bends of a river. | Apps, notices, packaging and friendly headlines. |
| Khagra খাগড়া | Reed | Regular | The flat reed pen once used for both Bangla and Arabic. | Book covers, film titles and pull quotes. |
| Kolom কলম | Pen | Regular, SemiBold, Bold | Naskh handwriting and Noto Sans Arabic: upright letters joined by curves. | Text beside Arabic, book titles, cards and quotes. |
| Shila শিলা | Stone | Regular | Old stone and copper-plate inscriptions, where letters had separate heads. | Plaques, titles, games and heritage work. |

The names in the inspiration column belong to their owners. Every letter here was drawn from scratch.

## Use on a website

```html
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/tanzir71/bangla-fonts@1.1.0/css/janala.css">
<style>
  body { font-family: "Janala", "Noto Sans Bengali", sans-serif; }
</style>
```

There is one CSS file per typeface, and `all.css` for the whole set. The Bangla faces have no English letters, so put an English font after them in the list. Dolna is made to sit beside Janala.

## Use in design apps

Download a zip from the [latest release](https://github.com/tanzir71/bangla-fonts/releases/latest), unzip it, install the `.otf` files and restart the app.

## Posters

Forty-eight black and white posters for everyday notices, set in these typefaces: to let, tutor, internet line, Quran lessons, electrician, gas cylinder, job, lost cat and more. [See them](https://tanzir71.github.io/bangla-fonts/posters/), or download `bangla-posters.zip` from the [latest release](https://github.com/tanzir71/bangla-fonts/releases/latest). The SVG files open with live text in Figma and Illustrator, once the fonts are installed. The posters are free under [CC0](https://creativecommons.org/publicdomain/zero/1.0/).

## What is covered

- Every Bangla vowel, consonant, vowel sign and numeral, the taka sign, and common punctuation
- 123 two-letter conjuncts, and their forms with ra-phala, ya-phala, reph, ba and ma
- Dolna covers basic English: capitals, small letters, numerals and punctuation

Not covered yet: Assamese letters, English letters inside the Bangla faces, accented letters in Dolna, and kerning. Rarer conjuncts show a visible hasanta.

Most conjuncts are stacked so both letters stay readable. Some, such as ক্ত and হ্ম, look different from the traditional forms.

Chouko and Bindu are sharpest when one square or dot is a whole number of pixels: multiples of 19.23 px for Chouko and 16.67 px for Bindu.

## Build from source

The fonts are drawn by code. Each letter is a short skeleton in `source/glyphs.py`, `source/cursive.py`, `source/sans.py`, `source/neighbours.py`, `source/cells.py` or `source/latin.py`, and each style is a line of settings in `source/families.py`.

```
python -m venv .venv
.venv/Scripts/activate        # on macOS or Linux: source .venv/bin/activate
pip install -r requirements.txt
python tools/build.py
python tools/check.py
```

Found a wrong shape or a missing conjunct? [Open an issue](https://github.com/tanzir71/bangla-fonts/issues) with the word you typed and the typeface.

## License

Fonts: [SIL Open Font License 1.1](OFL.txt). Free for personal and commercial work. Do not sell the font files on their own.
Scripts and website: [MIT](LICENSE-CODE.txt).

By [Tanzir Rahman](https://tanziro.com).
