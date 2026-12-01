# Unslop review

Checklist: references/signs.md from unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e). Screens looked at as images: qa/screenshots/desktop-home.png (first QA pass that passed), then tablet-text-200.png and phone-text-250.png after the fixes. Three screenshots opened in total.

## Mode
Light slop. The page was written against the list from the start, so the pass was polish: fix what the screenshots showed and leave the direction alone.

## Signs found and fixed
- Verdict line broke into three columns on desktop: the flex row treated the superscript as a separate item. The sentence now sits in one span beside the notch mark.
- Evidence file paths were hyphenated mid-word (pri-mary). Paths are now code elements with hyphenation off, and they break only at characters.
- Claim quotes showed N^2 with a caret, while the rest of the page shows N with a superscript 2. The quote now renders N^2 as N squared; the claim text is otherwise verbatim from claims.json.
- The play state read "paused" before anything had played. It now reads "not started" until the user presses Play.

## Signs checked and absent
- Surfaces and colour: no gradients, glows, blobs or glass. One neutral ramp tinted toward wafer grey and one accent (#5c93a7), used on the selected pin, its interval, the target notch, the selected border and focus rings.
- Type: headings at 500 and 600, no uppercase tracked labels, no italic emphasis, tabular figures for every number.
- Icons: none, and no emoji.
- Spacing: steps of 4, 8, 12, 16, 20, 24, 32, 48. Sibling cards share one padding.
- Copy: no greeting, no exclamation marks, no hype words; every ratio carries its denominator (60 instances) and its interval.
- Components: one chart with one highlight colour and muted ink for the other two pins; no badges or pills.
- Landing page: question as the headline, one action (Compare the cold start budgets), split layout instead of a centred stack.
- Motion: only the user-started three-step walk; it stops on its own, pauses on a hidden tab and is hidden under reduced motion.

## Left as is
- At 250% text on a phone the ruler drawing is small, because the SVG scales to the column. The table under it carries the same three ratios and intervals at full text size, so nothing is lost. QA found no overflow or squeezed text at 200% or 250%.

## QA after the fixes
`node qa.mjs` on the package: 40 passed, 0 failed. Earlier reports are in qa/history/.
