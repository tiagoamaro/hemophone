> Note: this was a thought experiment with what Blood could do quite fast, but generating huge outputs for smaller models to read isn't smart. Using specialized image models for spectrogram reading is smarter than trying to convert this to text. Still interesting that Astra 6.3 could generate this repository so quickly, given Blood being a very new programming language (probably due to its Rust similarity).

![Hemophone – a heart-shaped gramophone illustrating Hemophone](docs/banner.png)

# Hemophone

Hemophone converts **spectrogram images to JSON** for text-only language models.
It accepts images only and runs offline. It is written in Blood.

## Quickstart for agents

```sh
./hemophone spectrogram.png > spectrum.json
```

Use a PNG or JPEG containing just the plot. Time runs left to right and
frequency increases upwards. Use `--invert` for dark marks on a pale background.
For a paper with several panels, select the plot with `--crop x,y,width,height`.
Coordinates are pixels measured from the top left of the original image.

Build once with [Blood](https://github.com/anomalyco/blood) 0.0.21 and Clang 16+.
The only package dependency is Blood's `image` library.

```sh
blood pkg fetch
blood build --release -o hemophone
./hemophone spec/fixtures/papers/pone.0146790.g001.png \
  --crop 70,935,475,460 --invert --detail summary
```

This example uses [Priyadarshani et al. (2016), figure 1b](https://doi.org/10.1371/journal.pone.0146790.g001)
under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Hemophone crops,
inverts and samples the plot. The summary reports its brightest cell after inversion.

```json
{"hem":1,"time":"column","frequency":"bin","level":"intensity","axis":[],"records":[{"kind":"summary","start":0,"end":48,"frames":48,"peak":3,"level":167}]}
```

Omit `--detail summary` for the complete matrix. The default JSON contains
one record per column. Pair each value in `records[i].bins` with the bin
number at the same position in `axis`. Column 0 starts on the left. Bin 1
starts at the bottom. Intervals include `start` and exclude `end`.

## Choosing a resolution

The default grid has 48 time columns and 24 frequency bins. Increase columns
to separate short marks or bins to separate nearby horizontal lines.

```sh
./hemophone spectrogram.png --resolution 128x64
./hemophone spectrogram.png --columns 128 --bins 256
./hemophone spectrogram.png --resolution native > full.json
```

Use either `--resolution WIDTHxHEIGHT` or individual `--columns` and `--bins`.
An omitted dimension keeps its default. Sizes must be positive integers.
Hemophone crops first and caps each dimension at the available pixels.
`native` gives one intensity value per pixel of the crop. Large grids can
produce large JSON files. Start with a small crop when inspecting fine detail.

## Reading a plot

Hemophone averages pixel brightness within each grid cell.
The score ranges from 0 to 255. Use plots where brightness tracks signal
strength. A rainbow palette can map very different values to similar brightness.
The program cannot infer Hz, seconds or dB from tick labels or legends.
Exclude axes, annotations and colour bars from your crop.

| Option | Purpose |
| --- | --- |
| `--crop x,y,width,height` | Sample only a rectangle within the image. |
| `--invert` | Treat darker pixels as stronger marks. |
| `--normalize` | Stretch contrast inside the crop using the 2nd and 99th percentiles. |
| `--detail spectrum` | Include the full intensity matrix. Default for images. |
| `--detail frames` | Return peak, centroid, width and flatness per column. |
| `--detail summary` | Return the strongest bin and its level across the selection. |
| `--detail events` | Merge adjacent columns with the same peak bin into ridges. |
| `--start 10 --duration 5` | Select columns 10 through 14 after sampling. |
| `--format json` | Default for images. Also supports `hem` and `csv`. |
| `--max-tokens N` | Enforce a conservative ASCII byte limit. No model tokenizer runs. |

Use `-` to read stdin. The decoder limits images to 24 million pixels.
Stdin is buffered up to 64 MiB. Audio files and numerical tables are rejected.
CSV is an optional output format. The CSVs in the fixtures folder are test
references.

[Agent skill](skills/hemophone/SKILL.md) · [Fixture credits and transformations](spec/fixtures/papers/README.md)

## Verification

```sh
blood test
blood check
blood lint *.blood
blood build --release -o hemophone
python3 spec/cli.py
```

The CLI suite compares 3,456 cells from three published PNGs with independent
ImageMagick reference tables. Each panel must have a mean absolute error
below two intensity units. Tests also cover orientation, inversion, crop
bounds, malformed input, stdin and rejection of WAV and CSV inputs.

## Benchmark

The release binary read the full PNG from stdin, decoded it, sampled one
panel and wrote the complete JSON matrix. Timings include process startup
and output capture. Run `python3 bench/run.py` to reproduce the measurements.

| CC BY 4.0 figure | Image size | Median | Min–max | JSON bytes |
| --- | ---: | ---: | ---: | ---: |
| [Priyadarshani et al., 1b](https://doi.org/10.1371/journal.pone.0146790.g001) | 2665 × 3674 | 35.09 ms | 30.26–37.64 ms | 8,908 |
| [Weineck et al., 1c](https://doi.org/10.1371/journal.pbio.3000658.g001) | 3503 × 2288 | 21.93 ms | 19.21–23.08 ms | 8,526 |
| [Mac Aodha et al., 1c](https://doi.org/10.1371/journal.pcbi.1005995.g001) | 1414 × 2625 | 26.23 ms | 21.23–28.24 ms | 9,562 |

Apple M4 Pro, macOS 27.3, Blood 0.0.21. Each row uses one warm-up and 15
fresh processes. The script checks each result against the warm-up.

## License

The code is [MIT licensed](LICENSE). The [published figures and derived
tables](spec/fixtures/papers/README.md) retain their authors' CC BY 4.0 license.
The banner was generated with OpenAI ImageGen.
