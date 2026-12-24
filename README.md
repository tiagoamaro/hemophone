![Hemophone – a heart-shaped gramophone turning sound into text](docs/banner.png)

Hemophone converts audio and numerical spectrograms to text for language models.
Written in [Blood](https://github.com/anomalyco/blood). The standalone executable
runs offline. It reports measurements and acoustic patterns. It does not
transcribe speech or identify the source of a sound.

## Quickstart for agents

Use Blood 0.0.21 and Clang 16+. The first build downloads Blood's audio package.
From the repository root, run

```sh
blood pkg fetch
blood build --release -o hemophone
./hemophone spec/fixtures/papers/pbio.3000658.g001.csv --detail summary
```

Expected output for [Weineck, García-Rosales and Hechavarría, 2020, figure 1c](https://doi.org/10.1371/journal.pbio.3000658.g001)
([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), [crop and conversion](spec/fixtures/papers/README.md))

```text
HEM 1 time=column frequency=bin level=intensity
0..48 summary frames=48 peak=4 level=241
```

The strongest pixel score was 241 in bin 4. Inspect columns 30–32 with
`--start 30 --duration 3 --detail frames`. Keep these units when reporting the result.

For a recording, start with events. Ask for individual frames only where needed.

```sh
./hemophone recording.wav --detail summary,events
./hemophone recording.wav --start 1s --duration 200ms --detail frames --format json
./hemophone recording.wav --start 1s --duration 40ms --detail spectrum --format csv
ffmpeg -v error -i recording.flac -f wav - | ./hemophone -
```

[Agent skill](skills/hemophone/SKILL.md) · [Published fixture sources](spec/fixtures/papers/README.md)

## Input and output

Pass a filename or `-` for stdin. Auto-detection recognizes RIFF WAV and
numeric CSV. Override with `--input wav` or `--input spectrogram`.
CSV requires increasing integer coordinates and one row per frame.

```csv
time_ms,100,200
0,-90,-90
20,-10,-70
40,-9,-75
```

The first row lists Hz after `time_ms`. Cells hold dBFS rounded to whole dB.
Use `column` instead for plot samples with bin indices and 0–255 intensity.
Source PNGs are visual references. Feed their derived CSVs to the CLI.

Default HEM output for the example

```text
HEM 1 time=ms frequency=Hz level=dBFS
0..20 silence
20..60 tone peak=100 level=-9
```

| Option | Meaning |
| --- | --- |
| `--format hem\|json\|csv` | Compact text by default. JSON includes units and records. |
| `--detail summary` | Frame count and strongest bin in the selection. |
| `--detail events` | Default. Merge neighbouring frames and report the strongest member. |
| `--detail frames` | Peak, level, centroid, spectral width and flatness percentage. |
| `--detail spectrum` | Add the axis and all bin values. Combine modes with commas. |
| `--resolution 20ms` | WAV frame spacing, 1–1000 ms. Larger hops can miss short events. |
| `--start 0 --duration 1s` | Select frame centres in a half-open interval. Bare counts mean milliseconds or image columns. |
| `--max-tokens N` | Conservative ASCII byte cap. No tokenizer runs. Oversized reports fail without partial output. |

A WAV is mixed to mono and analyzed with centred Hann windows, a radix-2 FFT
and a −120 dBFS floor. The FFT size doubles from 256 until it covers 40 ms
or reaches 8192 samples. The final CSV interval repeats the previous spacing.
A single numeric row uses the hop, or one column for an image.

Event names are heuristics. Peaks at or below −80 dBFS count as silence.
Flatness of at least 25% suggests noise. Two supported overtones suggest a
harmonic stack. Three moving peaks can form a sweep. A stable peak falling
12 dB can indicate resonance. An isolated 18 dB jump can indicate a transient.
Other peaks count as tones. Plot samples report ridges only.

Input is buffered until EOF. Stdin accepts up to 64 MiB. Short WAV selections
skip unrelated FFTs but still decode the file. Full spectra can consume
substantial memory. Use short selections for detailed output.

## Verification

```sh
blood test
blood check
blood lint *.blood
blood build --release -o hemophone
python3 spec/cli.py
```

Python uses only the standard library. The CLI checks include all 3,456 cells
from the [three credited figures](spec/fixtures/papers/README.md), fixture hashes,
WAV pipes, timestamps, invalid inputs and exact text output.

## Benchmark

The release binary processed ten seconds of mono PCM in **42.71 ms** in
events mode, about **234× real time** on this workload.

| Input | Detail | Median | Min–max | Output bytes |
| --- | --- | ---: | ---: | ---: |
| 48 × 24 [bat table](https://doi.org/10.1371/journal.pbio.3000658.g001) | summary | 6.90 ms | 6.31–11.44 ms | 89 |
| 10 s WAV | events | 42.71 ms | 35.37–44.99 ms | 72 |
| 10 s WAV | frames | 41.63 ms | 37.37–45.58 ms | 39,545 |
| 10 s WAV | spectrum | 42.21 ms | 39.58–47.91 ms | 2,100,226 |

Apple M4 Pro, macOS 27.3, Blood 0.0.21, Python 3.15.3. The executable
was 301,190 bytes. Run `python3 bench/run.py` after the release build.
Each row uses one warm-up and 15 fresh processes. Timing covers process
startup, stdin transfer, analysis and stdout capture. The script checks
every output against the warm-up. It generates the inputs outside the timer.

The WAV contains seeded random 16-bit samples at 48 kHz with a 20 ms hop.
Steady noise compresses to a single event. Recordings with many transitions
will produce more text. The bat table comes from Weineck, García-Rosales
and Hechavarría (2020), [figure 1c, CC BY 4.0](spec/fixtures/papers/README.md).

## License

The code is [MIT licensed](LICENSE). The [published figures and derived
tables](spec/fixtures/papers/README.md) retain their authors' CC BY 4.0 license.
The banner was generated with OpenAI ImageGen.
