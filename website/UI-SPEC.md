# UI spec: study-013, soft-template coverage on Spider

## Audience and job

A reader in NLP or information science, David Mimno first, who wants to know in under a minute what the paper measured, what we reproduced, and what changed when each distinct gold SQL counts once. The job of the page: show the finding with its denominator, let the reader pick one of the five head templates and see its count both ways, and take away an export a script can check.

## Direction

- Product: an independent check of how many SQL templates cover a text-to-SQL benchmark, and whether repeated questions over the same SQL inflate the head.
- Character: exact, dry, a little bookish.
- World: a library card catalogue. Each soft template is a typed index card whose literal values were punched out; each count is a tally on the card.
- Moment: the coverage chart, two step lines over the same 1,009 templates.
- Signature: punched slots. In every template, `variable`, `string` and `num` are drawn as hollow keyed slots in the monospace line, never as plain words.

## Type pairing

IBM Plex Serif for headings and text (weights 400 and 500), IBM Plex Mono for SQL templates, counts and the chart labels. Tabular figures on every number. Self-hosted through Fontsource, no network fetch.

## Palette with contrast

Card stock page `#f6f3ec`, raised card `#fffdf8`, ink `#1d1f24` (14.88:1 on the page), muted ink `#545862` (6.43:1), hairline `#d9d3c5`. Accent vermilion `#f04a1d`, the red pencil of a cataloguer, used only for the per-distinct-SQL series and the selected card edge (3.62:1 on the card, UI and large-text only). Accent text `#b3330f` where small accent text is needed (6.08:1). Per-question series `#4b5a73` (6.86:1). Dark scheme: page `#16181d`, card `#1f2228`, ink `#ece8df`, muted `#a9adb6`, accent `#f26a42` (5.25:1 on the card). Every pair is in palette.json.

## Spacing

4px grid: 4, 8, 12, 16, 24, 32, 48. Card padding 20. Section gap 48. Content column max 72rem; reading measure 68ch.

## Layout archetype

Catalogue drawer: a two-column first screen with the question, the finding and the control on the left and one saved card (the rank 1 template, both counts) on the right. Below it the drawer: a list of five cards on the left, the open card's evidence in the middle, a compare picker and export; then the one chart; then closed disclosures for the paper, the reproduction, our extension, checks, limits, evidence and sources.

## Signature visualisation

Coverage steps: templates needed (x, log scale over 1 to 1,009) against coverage level (10 to 100%), one step line per counting. A user-started replay walks the six levels and marks the pair of points at each.

## Control states

Card buttons in a radiogroup: rest (hairline), hover (surface step), focus (3px ink ring), selected (4px accent left edge plus `aria-checked`). Compare select, export button, replay play and pause. Disabled pause while not playing.

## Motion

Only the replay: six steps at 900 ms, user started, pausable, stops at the end and on a hidden tab. Under reduced motion the play button is hidden and all six levels show at once.

## Copy tone

Plain statements with denominators. No exclamation, no hype. Each heading names its own setting (Spider train, per question or per distinct SQL, or the development slice).

## References used

1. Library of Congress catalogue cards: the typed card with a ruled edge informed the template card and its left rule.
2. Edward Tufte, The Visual Display of Quantitative Information: the step line with direct labels and no legend box.
3. Unslop signs list (Damir Sokolovsky, CC BY 4.0): one accent used on one series and one edge, weights 400 and 500, sentence-case labels.
4. The paper's own Table 4 layout: coverage levels as rows, the reason the chart steps through the same six levels.
