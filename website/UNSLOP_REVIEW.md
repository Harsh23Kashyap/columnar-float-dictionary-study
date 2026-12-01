# Unslop review: study-036 site

Method: the Unslop signs list by Damir Sokolovsky (CC BY 4.0, commit 620163e), checked group by group against three views of the QA screenshots from the second QA run: desktop-home.png, tablet-text-200.png and phone-text-250.png (the two enlarged-text views as cropped slices).

## Signs found and fixed
- Components, one accent with one meaning: the plum accent sat on the first-screen action link, the export button and the changed float chunks. The action link and the export button now use the ink colour, so plum marks only the float chunks with dictionaries off (and the one text link colour).
- Type, numbers in one format: byte counts in the evidence sheet broke mid-group at 200% text ("100,442,32" then "7 bytes"). Values now break only after a comma group, and paragraphs no longer hyphenate words such as "re-moves" at desktop width.
- Components, chart legend: the legend broke between a key mark and its label ("| B" then "ORC"). Each key and label now stays together.
- Copy, state labels: the walk-through dimmed future steps with opacity, which failed contrast at 2.09:1. Future steps now use the muted text colour (passes 4.5:1) with a "(next)" marker.

## Signs checked and not present
- Surfaces and colour: no gradients, glows, blobs or glass; one neutral sheet with one card step and hairlines.
- Type: headings at weight 600, sentence case, no uppercase tracked labels, no italic emphasis; byte counts in one mono face with tabular figures.
- Icons: none; no emoji.
- Spacing: 8, 16, 24, 32, 48 px steps only.
- Copy: no greeting, no exclamation marks, no hype words, no trailing periods on buttons; every change has its reference (for example "+0.83% on classic", against Parquet with defaults).
- Landing and hero: no badge, the headline is the study's question, one primary action.
- Motion: no load animation, no pulsing; the only motion is the user-started four-step walk-through.

## Left as is
- SVG axis labels (A, C, ORC, workload names) do not grow with the 250% root text size, because they are drawn inside the chart. The same facts are written as HTML text beside each strip, which does grow.

## QA
After these fixes QA was rerun: see qa/qa-report.json (earlier reports in qa/history/).
