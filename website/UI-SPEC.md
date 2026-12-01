# UI spec: study-036 site

## Audience and job
A database researcher, or Andy Pavlo's group, opening a short link. In under a minute they should see the question (why Parquet files come out smaller than ORC on some workloads), what the paper showed, what we measured and how close our default-setting sizes came to Figure 6a. Then they pick one workload file and read where its bytes go, column by column.

## Visual direction from the research object
The object is a columnar file: 20 column chunks laid end to end, each with a byte count and an encoding list. The page reads like a file-layout printout from a storage engineer's desk: a pale grey-blue sheet, hairline rules, byte counts in a monospace face with tabular figures, column names written as they appear in the schema (col8, col9). Nothing glows; depth comes from one surface step.

## Type pairing
- Palatino (Book Antiqua, Georgia fallbacks) for headings and text, weights 400 and 600 only.
- Menlo (ui-monospace fallback) for byte counts, column names, encodings and E values.
- Scale 1.25 from 16px: 13, 16, 20, 25, 32, 40. Body line height 1.6, headings 1.2. Measure capped at 68ch.

## Palette with contrast
Measured in palette.json with `prt contrast`. Light: ink #22262e on sheet #f3f5f8 (text), muted #4f5866 on sheet (text), plum accent #70548c on sheet (text and ui), rule #8a93a3 on sheet (ui), ORC tick graphite #3b4250 on sheet (ui). Dark: ink #e6e8ee on #15181e, muted #aab2c0, accent #c4a9e0, rule #6c7584. The accent is a dusty plum, not an electric violet: the registry left only this hue family 15 or more CIEDE2000 away from the 25 entries in its window, so it is muted to sit with the grey sheet. It marks one thing only: float column chunks with dictionary encoding turned off, the arm our extension changes.

## Spacing
8, 16, 24, 32, 48, 64 px steps only. Card padding 24. Section breaks 48.

## Layout archetype
Layout sheet: question, paper result, our finding and control on the left of the first screen, one saved file (ml) drawn as its column strip on the right; then the paper half and our half under headings that name their setting; then one full-width file bench (workload picker, evidence sheet, compare picker, four-step walk-through, export); then closed disclosures for methods, limits, evidence and licenses.

## Signature visualisation
Column strip: one workload file drawn as a single row of 20 cells whose widths are their byte counts, written twice (A: Parquet default, C: Parquet with float dictionaries off), with a graphite tick at the ORC file size (B) on the same byte axis. Float chunks in C carry the plum fill, so the reader sees the bar grow past the ORC tick on ml and stop just short of it on log. This is the one measured chart; the bench redraws it for the chosen workload and the compared one.

## Control states
Buttons and selects: idle hairline border, hover one surface step (only under hover and fine pointer), focus 3px accent ring, pressed surface step down, disabled 50% ink. Loading: status line with aria-busy. Error: plain sentence plus Retry. Export: a status line names the file written.

## Motion
One user-started, four-step walk-through with Play and Pause, 1.2 s per step, stops after the last step and on a hidden tab. Under reduced motion the Play button is hidden and all four steps show at once. No load animation.

## Copy tone
Plain declarative sentences with denominators. Headings name the setting they describe ("Default settings, 1,000,000 rows"). No exclamation marks, no badges, no hype.

## References used
1. Parquet file format documentation (column chunks, pages, dictionary pages): the decision to draw a file as column chunks, not as a pie or a single bar.
2. The paper's Figure 6a (grouped file-size bars per workload): kept bytes on a linear axis from zero so our sizes read against the same quantity.
3. Unslop signs list (Damir Sokolovsky, CC BY 4.0): no uppercase eyebrows, one accent used on one meaning, tabular figures, no glow.
4. /ui skill spacing and type scale: the 8px steps and 1.25 scale above.

## Data rule
Every number in the static page comes from claims.json display_values. The bench shows per-column bytes and encodings projected from results/runs/sealed-1/sizes.json (the evidence file of claims C3, C4 and C10) and per-workload E from results/runs/sealed-1/analysis.json (claims C1 and C12); build/check_projection.py compares every projected field back to those files.
