# Published spectrograms

These original PNGs retain [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
The project MIT license covers our code only. Keep this attribution with copies.
Each filename contains the figure DOI suffix. Append it to https://doi.org/10.1371/journal. to resolve the source.

* [pone.0146790.g001.png](https://doi.org/10.1371/journal.pone.0146790.g001)
  © 2016 Priyadarshani N, Marsland S, Castro I, Punchihewa A.
  Birdsong Denoising Using Wavelets, PLOS ONE, figure 1.
* [pcbi.1005995.g001.png](https://doi.org/10.1371/journal.pcbi.1005995.g001)
  © 2018 Mac Aodha O, Gibb R, Barlow KE, Browning E, Firman M, Freeman R, et al.
  Bat detective—Deep learning tools for bat acoustic signal detection,
  PLOS Computational Biology, figure 1.
* [pbio.3000658.g001.png](https://doi.org/10.1371/journal.pbio.3000658.g001)
  © 2020 Weineck K, García-Rosales F, Hechavarría JC.
  Neural oscillations in the fronto-striatal network predict vocal output in bats,
  PLOS Biology, figure 1.

The matching CSVs are CC BY 4.0 adaptations by Tiago Amaro (2026).
Run `sh spec/fixtures/papers/sample.sh` with ImageMagick to repeat the crops
from panels b (birds), c (detection), and c (vocalizations). Each crop is
grayscale, inverted for birds or normalized for bats, averaged into 48 × 24
cells and flipped so bin 1 is lowest. Values are brightness scores (0–255).
Coordinates are column and bin indices. The images lack calibrated levels.
Use the committed tables for reproducible tests across ImageMagick versions.
