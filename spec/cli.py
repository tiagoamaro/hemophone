"""Exercise the installed interface, including the CC BY tables in fixtures/papers/README.md."""
import csv
import hashlib
import io
import json
from pathlib import Path
import subprocess
import unittest
import wave

ROOT = Path(__file__).resolve().parents[1]
PAPERS = ROOT / "spec/fixtures/papers"


def invoke(*args, data=None, success=True):
    result = subprocess.run([ROOT / "hemophone", *args], input=data, capture_output=True, timeout=10)
    if success:
        assert result.returncode == 0, result.stderr
    else:
        assert result.returncode != 0 and not result.stdout and result.stderr, result
    return result.stdout.decode()


class Interface(unittest.TestCase):
    def test_source_integrity(self):
        for line in (PAPERS / "SHA256SUMS").read_text().splitlines():
            digest, name = line.split()
            self.assertEqual(hashlib.sha256((PAPERS / name).read_bytes()).hexdigest(), digest)

    def test_published_spectra(self):
        # Each DOI suffix maps to the authors and panel in fixtures/papers/README.md.
        for doi, column, peak, level in [
            ("pone.0146790", 45, 3, 167),
            ("pbio.3000658", 31, 4, 241),
            ("pcbi.1005995", 24, 10, 155),
        ]:
            path = PAPERS / f"{doi}.g001.csv"
            with self.subTest(doi=doi):
                self.assertEqual(invoke(path, "--detail", "summary"),
                                 "HEM 1 time=column frequency=bin level=intensity\n"
                                 f"0..48 summary frames=48 peak={peak} level={level}\n")
                got = json.loads(invoke("-", "--format", "json", "--detail", "spectrum",
                                        data=path.read_bytes()))
                rows = list(csv.reader(path.read_text().splitlines()))
                self.assertEqual(got["axis"], list(map(int, rows[0][1:])))
                self.assertEqual([r["bins"] for r in got["records"]],
                                 [list(map(int, row[1:])) for row in rows[1:]])
                self.assertEqual(got["records"][column]["level"], level)

    def test_wav_duration(self):
        buf = io.BytesIO()
        with wave.open(buf, "wb") as wav:
            wav.setparams((2, 2, 8000, 0, "NONE", ""))
            wav.writeframes(bytes(8 * 45 * 4))
        self.assertEqual(invoke("-", data=buf.getvalue()),
                         "HEM 1 time=ms frequency=Hz level=dBFS\n0..45 silence\n")

    def test_pipe_with_unknown_lengths(self):
        buf = io.BytesIO()
        with wave.open(buf, "wb") as wav:
            wav.setparams((1, 2, 8000, 0, "NONE", ""))
            wav.writeframes(bytes(8000 * 2))
        data = bytearray(buf.getvalue())
        data[4:8] = data[40:44] = b"\xff" * 4
        self.assertEqual(invoke("-", "--start", "55ms", "--duration", "50ms", data=data),
                         "HEM 1 time=ms frequency=Hz level=dBFS\n60..105 silence\n")

    def test_csv_selection(self):
        rows = invoke("-", "--start", "0.02s", "--duration", "10ms", "--format", "csv",
                      "--detail", "frames", data=b"time_ms,100,200\n0,-90,-90\n20,-10,-60\n")
        row, = csv.DictReader(rows.splitlines())
        self.assertEqual((row["start_ms"], row["end_ms"], row["peak_Hz"]), ("20", "30", "100"))

    def test_rejections(self):
        for source in [b"", b"RIFFbroken", b"time_ms,100\n0,nan", b"time_ms,100\n1,0\n0,-1"]:
            invoke("-", data=source, success=False)
        invoke("-", "--max-tokens", "4", data=b"time_ms,100\n0,-5", success=False)
        invoke("-", "--detail", "unknown", data=b"", success=False)


if __name__ == "__main__":
    unittest.main(verbosity=2)
