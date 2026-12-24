---
name: hemophone
description: Read spectrogram images into JSON for text-only analysis of frequency patterns over time.
---

Build once from the repository root with `blood pkg fetch && blood build --release -o hemophone`.

1. Start with `./hemophone "$plot" --detail summary` on a PNG or JPEG.
2. For a labelled panel use `--crop x,y,width,height` in original pixels from the top left. Exclude labels and legends.
3. Add `--invert` for dark traces on a pale background. Use `--normalize` only for relative contrast within a crop.
4. Omit `--detail` for the default 48 × 24 matrix. Try `--resolution 128x64` for finer detail or adjust `--columns` and `--bins` independently. Sizes stop at the cropped dimensions.
5. Use `--resolution native` on a small crop for one value per pixel. Use `--start 10 --duration 5` for columns 10 through 14 after sampling.
6. Read columns left to right and bins bottom to top. Match each bins array to axis. Report intensity in 0–255 units.

The CLI accepts images only. CSV is an output format. Never infer seconds, Hz, dB or a species from pixel brightness alone.
Cite the [authors, figure DOI and CC BY 4.0 terms](../../spec/fixtures/papers/README.md)
when reporting results from the paper fixtures.
