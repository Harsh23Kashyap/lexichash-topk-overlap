# UI spec: LexicHash top-10 study site

## Audience and job

A reader who knows sequence sketching (the paper's authors, a bioinformatics student) and wants to know in under a minute what LexicHash does, whether its ordering against MinHash held in our runs, and what changed when the score averages the 10 longest matches instead of taking the longest one. Their job on the page: read the finding with its denominator, open one saved dataset, compare two scores on it and export that comparison.

## Visual direction

The research object is a pair of long reads and the length of the prefix their hashed k-mers share. The page borrows from a sequencing lab bench: off-white bench paper, dark ink, base letters set in a monospace face, and one teal line colour taken from a flow cell. The richness goes into two places only: the read-strip mark (two offset strips of base letters with a bracket over the shared prefix) and the per-dataset dot chart. Everything else is quiet text on paper.

## Type pairing

- Headings: Avenir Next (system stack, falls back to Segoe UI and Helvetica Neue), weight 500, sentence case.
- Body: Charter (falls back to Iowan Old Style, Georgia), 1.0625rem, line height 1.6.
- Base letters, figures and identifiers: Menlo (falls back to SFMono-Regular, Consolas), tabular figures.

## Palette and contrast

Light: page #f6f4ee, text #1b2224 (14.7:1), muted text #4a5457 (7.1:1), accent line #368c8c (the registered accent #44a0a0 darkened one step so it holds 3:1 on paper) used for marks and the selected outline only, accent text #1f6464 (6.2:1), hairline #d6d2c6. Dark: page #121819, text #e6ebea, muted #a9b4b3, accent #44a0a0 (5.8:1 on the dark page, used as text too). Every pair is in palette.json and checked by the QA run.

## Spacing

4px base; steps 4, 8, 12, 16, 24, 32, 48, 64. Section gap 48; inside a group 12 to 16. Content column max 72rem, prose max 40rem.

## Layout archetype

Read-strip split first screen: on the left, the question, the finding with its denominator, the control and one action; on the right, one saved dataset (seed 2001) drawn as a ladder of five scores' AUC-PRC. Below: the paper half beside our half, each under a heading that names its own setting; then one measured chart (AUC-PRC per dataset for four scores over 8 datasets); then the dataset bench (dataset list, evidence sheet, compare picker, export); then closed disclosures for methods, limits, evidence and sources.

## Signature visualisation

Two offset strips of base letters in Menlo with a teal bracket over their shared prefix, labelled as a schematic. It is the section mark and the legend for "match length". It shows no data values.

## Control states

Buttons and selects at least 44px tall, hairline border, teal 3px focus ring. The selected dataset in the list carries a teal left rule and aria-pressed true. Disabled is never used; Play hides under reduced motion.

## Motion

One user-started playback steps the bench through the 8 datasets at 1.2 s per step, stops at the last one, pauses on a hidden tab, and is hidden under reduced motion (the bench is fully usable without it). No load animations.

## Copy tone

Plain declarative sentences, numbers with denominators, claim ids next to numbers, no exclamation marks, no hype words. The words "simulated reads" appear wherever a number from our runs appears.

## References used

- The paper's Fig. 5 and Fig. 6b (Greenberg, Ravi and Shomorony, Bioinformatics 2023): decided the measure (AUC-PRC first, AUC-ROC second) and the per-dataset dot chart form.
- IGV read pileup view: decided the strip-of-bases mark and the monospace base letters.
- Unslop by Damir Sokolovsky (signs.md): decided quiet chrome, one accent, sentence-case labels and no glow.
- Edward Tufte's dot plots in The Visual Display of Quantitative Information: decided dots on a shared axis with muted gridlines instead of bars.
