# Unslop review

Reviewed 2026-12-06 against signs.md from unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e). Screenshots opened: 3 of the 13 QA writes (desktop-home, phone-text-250, tablet-text-200).

## Direction

- Product: a study page that says whether the top-10 mean ranks read overlaps better than LexicHash's max score, with a bench to check it per dataset.
- Character: exact, quiet, bench-like.
- World: a sequencing lab bench: off-white paper, dark ink, base letters in monospace, one flow-cell teal.

## Signs checked

- Surfaces and color: no gradients, glows, blobs or glass. One accent (teal) used on the top-10 mean mark, the selected dataset rule and primary buttons. None found.
- Type: headings at weight 500, sentence case, no tracked uppercase labels, tabular figures in tables. None found.
- Icons: no emoji, no icon set; the wordmark is the text ACGT in the mono face. None found.
- Spacing: 4px steps only. None found.
- Copy: no greeting, no exclamation marks, no hype words; every number carries its denominator and claim id. None found.
- Components: one measured chart with one highlighted series and three neutral marks of different shapes. Found one: chart tick labels rendered at about 20px on desktop because the SVG scaled to the full column. Fixed by capping the chart at 48rem.
- Landing and hero: asymmetric split with the question and finding beside one saved dataset; one action. None found.
- Motion: one user-started step-through, hidden under reduced motion. None found.

## Enlarged text

The tablet 200% screenshot reads in order with no clipped text. The phone 250% screenshot is a single long column; the QA run reports no horizontal overflow and no squeezed column at that size after the compare selects were set to full width.

## QA runs

First run: 34 checks passed, 6 failed (a status line squeezed at 200% and 250%, the compare selects overflowing at 250% on a phone, and layout shift 0.92 and 0.80 failing Lighthouse). Second run after fixes: all 39 passed. Third run after the chart fix: all 39 passed, Lighthouse performance 100 and CLS 0.037 (mobile) and 0.019 (desktop). Earlier reports are in qa/history/.
