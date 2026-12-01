# UI spec: warm start for nanomodular placement

## Audience and job
A placement and routing researcher, or the professor's group, opens the page to learn in under a minute what we reproduced from arXiv 2510.03126v1, what we added, and whether the added warm start worked. The job: read the finding with its denominator, then pick a cold start reference budget, compare it with another, and export the comparison.

## Direction
- Product: a study page that reports one placement experiment and lets a reader compare its measured ratios.
- Character: exact, quiet, a little technical.
- World: a nanomodular die seen from above, a grid of transistor sites joined by short wires, drawn on pale wafer grey. The neutrals are tinted toward that grey with a faint blue.
- Moment: the ratio ruler, the one chart.
- Signature: the ratio ruler. One horizontal ratio axis where each cold start reference is a pin with its 95% interval, a thin parity line at 1, and a notch at the sealed 1.03 target. The same notch mark appears beside the verdict text.

## Type pairing
Charter (fallback Georgia, serif) for headings and body text, at weights 400 and 600. Avenir Next (fallback system sans) for labels and controls. Figures use tabular numerals in the text face. No uppercase labels.

## Palette with contrast
Light: page #f6f7f8, raised #ffffff, hairline #d5dade, text #1d2328 (14.8:1 on page), muted text #4f5961 (6.67:1), accent #5c93a7 used only for lines, pins, the target notch, focus rings and the selected border, never for text (3.16:1 on page, 3.39:1 on raised, ui kind). Dark: page #14181b, raised #1c2125, text #e6eaed, muted #a9b3ba, accent #7fb2c4. Every pair is declared in palette.json and checked by `prt contrast`.

## Spacing
A 4px grid: 8, 12, 16, 24, 32, 48. Reading measure capped at 68ch. Sections separated by 48, items inside a section by 12 to 16.

## Layout archetype
Die-plan first screen: the question and the finding in the left column, the ratio ruler on the right, then the application row directly below them, then disclosures for the paper, the reproduction, the extension, methods and limits, evidence, and sources and licences. At tablet width and with enlarged text the two columns stack into one.

## Signature visualisation
The ratio ruler (SVG, drawn from data.json). The x axis spans the ratio range in the data. Warm start over each cold start reference is a pin with a horizontal interval bar; the selected reference is drawn in the accent, the others in muted ink. A vertical line marks parity at 1 and a short notch marks 1.03. A text table below the chart holds the same numbers for screen readers and enlarged text.

## Control states
Reference buttons (a radio group): idle with a hairline border, hover a surface step, focus a 3px accent outline, selected an accent left border and aria-checked. The compare select is a native select. Export: a plain button, disabled never, with a status line after download. The playback button steps through the three references once and stops; Pause is shown while it plays, and the state line reads not started, playing, paused or done.

## Motion
Only the user-started walk through the three references, 900 ms per step, three steps, then it stops. Reduced motion hides the Play button and shows all pins at once. A hidden tab pauses playback.

## Copy tone
Plain sentences with denominators. Every number on the page comes from claims.json. Claims about the 4-bit run sit under headings that name the 4-bit run; the 2-bit baseline sits under its own heading.

## References used
1. Fig. 4b of arXiv 2510.03126v1 (Psi_r against SA iterations): decided that the chart is about budget, so each pin is labelled by its iteration budget in N^2 units.
2. Unslop signs list by Damir Sokolovsky (CC BY 4.0): decided one accent, no gradients, sentence case labels and one chart.
3. /ui skill colour rule: decided on a muted blue slate accent instead of electric blue or purple.
4. Forest plot convention in clinical meta-analysis: decided on pins with interval bars on one shared ratio axis with a parity line.
