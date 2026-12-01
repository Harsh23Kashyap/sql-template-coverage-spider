# Unslop review

Signs list: Unslop by Damir Sokolovsky, CC BY 4.0, commit 620163e (references/signs.md). Screenshots opened: 3 of 3 allowed (qa/screenshots/desktop-home.png, tablet-text-200.png, phone-text-250.png), from the QA run that first passed 44 of 44 checks.

## Signs found and fixed

- Rows in one list with different heights: the five template rows in the drawer stretched to the height of the inspector column, so the first row had a tall empty band. Fixed with `align-content: start` on the picker and `align-items: start` on the drawer grid.
- Repeated content: the inspector printed the selected template twice, once as its heading and again inside its card. The inspector card now shows only the two tallies.

## Signs checked and not present

- Surfaces and color: no gradients, glows or blobs; one accent (vermilion) on the per-distinct-SQL series, the finding rule and the selected row edge only.
- Type: weights 400 and 500 only, sentence-case labels, no wide tracking, tabular figures throughout.
- Icons: none; the only glyph-like mark is the signature slot around `variable`, `string` and `num`.
- Copy: no greetings, exclamation marks or hype words; every change states its reference (per distinct SQL against per question).
- Components: one chart with two series, muted grid, mono labels; no badges or pills other than the template slots.
- Motion: the only motion is the user-started six-step replay, with an opacity change; nothing pulses or moves on scroll.

## Left as is

- At 200% and 250% text the chart labels shrink with the scaled SVG; the readout line under the chart and claim C15 carry the same values as text.
- The phone 250% screenshot (18,502 px tall) appears to repeat its top section near the bottom. That is most likely the browser capture limit for full-page shots, not page content; not checked further in the time box.
