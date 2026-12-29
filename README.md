# Kollam 2.2

Kollam is a handwritten Latin display family designed by Dilip Pitla. It began with a jewellery wordmark. Round bowls, centre dots and hollow diamond tips repeat through the alphabet. Try the light strokes on short titles and the heavier weights on invitations, packaging or posters.

[Try the font specimen](https://kollam-font.reflectivecreek512.chatgpt.site)

![Kollam in upright and italic styles](documentation/specimen.png)

## Using Kollam

Install either the two variable TTFs or the eight static TTFs. If you have an older Kollam installed, close your design apps and remove the older copy first. The variable fonts have a continuous weight axis from 400 to 700. Both the upright and 6° italic designs include Regular, Medium, SemiBold and Bold. Each has 377 encoded characters, including spacing and combining characters. The figures have equal advance widths.

For websites, keep the two variable WOFF2 files with the included Kollam.css file and link the stylesheet from your page.

```css
h1 {
  font-family: "Kollam", serif;
  font-weight: 550;
  font-style: italic;
}
```

## Naming and release status

The family name for application menus is **Kollam**. This is the 2.2 submission candidate. The catalogue request is separate from the download page. Both variable fonts include explicit linear mappings. The named weights and outlines are unchanged from 2.1.

## Source and build

The source edition includes four quadratic UFO masters, two designspaces, the original stroke drawings as JSON, and Python build scripts. Use Python 3.12 and run from the project root.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python tools/build.py
python tools/verify.py
```

To redesign the stroke drawings, edit sources/skeleton.json, sources/kerning.json or the drawing recipes in tools. Run `python tools/masters.py` before building. This regenerates all four UFOs, replacing any manual edits in them. The normal build reads the existing UFOs without regenerating them. The variable masters use overlapping strokes. Static fonts are instantiated with overlap removal.

## Testing and contributions

The verification script compares every font against the encoded [Google Fonts Latin Core list](https://github.com/googlefonts/glyphsets/blob/main/data/results/nam/GF_Latin_Core.nam). It checks weight interpolation, shaping, spacing, diacritics, figure widths and WOFF2 mappings. See qa/REPORT.md in the source edition for current findings. For a design change, include the relevant text, language, weight and a before-and-after proof.

## Development

Dilip Pitla directed the design and supplied the lettering references. ChatGPT and Codex assisted with extending the letterforms, drawing outlines and accents, spacing, kerning, build scripts, variable font production and testing.

## Licence

Copyright 2026 The Kollam Project Authors. See AUTHORS.txt for the copyright holder. The project is available under the SIL Open Font License 1.1, with no Reserved Font Names. The licence is included in OFL.txt.
