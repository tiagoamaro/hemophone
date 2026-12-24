---
name: hemophone
description: Inspect a local WAV or numerical spectrogram with Hemophone for acoustic timing, spectral changes and peaks.
---

Run from the checkout. Build once with `blood pkg fetch && blood build --release -o hemophone`.
Keep recordings local.

1. Run `./hemophone "$file" --detail summary,events --max-tokens 4000`.
2. Read the units in the header. If the budget fails, retry with summary alone and query shorter ranges.
3. Zoom with `./hemophone "$file" --start 1s --duration 200ms --detail frames --format json`.
4. Request `--detail spectrum` only for short ranges. Match each bin to its axis entry.
5. Report intervals, units and uncertainty. A peak can be an overtone. Event labels cannot establish a transcript, species or source identity.

For tables starting with `column`, use bare column numbers for start and duration.
Cite the [authors, figure DOI and CC BY 4.0 terms](../../spec/fixtures/papers/README.md)
when reporting results from the paper fixtures. Intensity is a pixel score.
Use the CSV alongside each PNG. The CLI cannot recover axes from plot images.
