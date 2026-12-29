# Kollam 2.2  /  Release checks

29 December 2026 · Dilip Pitla · Version 2.200

Fontspector 1.9.3 ran the full googlefonts profile for both directories. The final network-enabled runs have 1,068 passes, 30 warnings, zero failures, zero fatal findings and zero errors. An initial name service timeout for the variable fonts cleared on rerunning the full profile with a 20-second timeout. The 30 warnings repeat three findings across ten files. No checks were excluded.

| Run | Pass | Warn | Fail | Fatal | Error | Skip | Info |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Variable, network enabled | 260 | 6 | 0 | 0 | 0 | 94 | 18 |
| Static, network enabled | 808 | 24 | 0 | 0 | 0 | 484 | 70 |
| Variable, offline | 258 | 6 | 0 | 0 | 0 | 96 | 18 |
| Static, offline | 800 | 24 | 0 | 0 | 0 | 492 | 70 |

## What changed

The 2.1 reports had 32 warnings. Both variable fonts now explicitly map the two intermediate weight stops and endpoints without altering interpolation. Across all ten fonts, the outlines, glyph mapping, advance widths, kerning and positioning data match version 2.1. The two variable fonts also retain their glyph and metric deltas. All 4,182 individual outline and width comparisons for the 123 flagged characters matched the previous release across eight static styles and 26 variable positions, from 400 through 700 in steps of 25.

## Remaining warnings

| Check | Count | Interpretation and next step |
| --- | ---: | --- |
| contour_count | 10 | The checker compares shapes to common contour counts. Hollow diamonds, dotted bowls and separate strokes add contours. The Regular and Bold Italic renderings were visually reviewed. See contour-proof.png and contours.csv. A blank cell means the check did not flag that character in that file. |
| googlefonts/vendor_id | 10 | The vendor field remains NONE. Dilip Pitla is credited in the font names and project files. DPTL is a proposed code only. After confirmation add openTypeOS2VendorID to credits.json, regenerate the masters, rebuild and retest. |
| googlefonts/metadata/unreachable_subsetting | 10 | Google’s default subset ranges may omit 17 code points. The full web fonts include them all. Ask the onboarding team to confirm delivery of these characters before relying on a hosted subset. |

Eleven of the 17 flagged characters are part of the required Latin Core. See subset-review.csv. Keeping those code points and declaring only the scripts this family supports avoids a loss of coverage. The 17 flagged code points are U+02D8, U+02D9, U+02DB, U+0302, U+0306, U+0307, U+030A, U+030B, U+030C, U+0326, U+0327, U+1EBC, U+1EBD, U+25C7, U+25CA, U+25CC and U+2665. Use the supplied full WOFF2 files and Kollam.css for self-hosting. The stylesheet applies no unicode-range filter.

## Additional tests

- All 377 encoded characters are mapped in every TTF and corresponding WOFF2, including all 319 entries in the supplied Google Fonts Latin Core list.
- HarfBuzz passed 510 comparisons of precomposed and decomposed sample text at eight static styles and 22 variable positions. See verification.txt.
- The pair screen tested 281 letters and digits against one another at 250 px with pair kerning, across eight static styles and 14 variable positions. None of the 1,737,142 ordered samples crossed the threshold of more than one shared pixel at over 50% coverage. See pairs.txt.
- Five interior points in each of 201 diamond terminals were checked at those same 22 settings. All 22,110 points were clear. See counters.txt.
- All ten web fonts were unpacked and rendered at 16, 24, 32, 48 and 96 px. See web.txt. Fine details can close up at small sizes. Kollam is intended for display use.

These checks sample the design. They do not cover every possible text or renderer. A native speaker review of accents is still worthwhile. The online name check does not establish trademark clearance. Google Fonts has not reviewed or accepted this release.

## Reproduce

Run from the project root with the dependencies in requirements.txt. The additional raster tests use Pillow and NumPy. Each JSON report includes all details for the chosen profile.

```sh
python tools/verify.py
python tools/counters.py
python tools/pairs.py
python tools/webcheck.py
fontspector --profile googlefonts --timeout 20 --full-lists --json qa/variable.json fonts/variable/*.ttf
fontspector --profile googlefonts --timeout 20 --full-lists --json qa/ttf.json fonts/ttf/kollam/*.ttf
```

For offline checks add --skip-network and change the output filenames to variable-offline.json and ttf-offline.json.


## Submission references

- [Google Fonts QA guidance](https://googlefonts.github.io/gf-guide/qa.html)
- [Google Fonts onboarding](https://googlefonts.github.io/gf-guide/onboarding.html)
- [OpenType vendor registration](https://learn.microsoft.com/en-us/typography/vendors/register)
