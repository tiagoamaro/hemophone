"""Exercise the installed interface, including the CC BY tables in fixtures/papers/README.md."""
import base64
import csv
import hashlib
import struct
import zlib
import json
from pathlib import Path
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]
PAPERS = ROOT / "spec/fixtures/papers"


def invoke(*args, data=None, success=True):
    result = subprocess.run([ROOT / "hemophone", *args], input=data, capture_output=True, timeout=10)
    if success:
        assert result.returncode == 0, result.stderr
    else:
        assert result.returncode == 2 and not result.stdout and result.stderr, result
    return result.stdout.decode()


class Interface(unittest.TestCase):
    def test_source_integrity(self):
        for line in (PAPERS / "SHA256SUMS").read_text().splitlines():
            digest, name = line.split()
            self.assertEqual(hashlib.sha256((PAPERS / name).read_bytes()).hexdigest(), digest)

    def test_input_must_be_an_image(self):
        invoke(PAPERS / "pone.0146790.g001.csv", success=False)
        invoke("-", data=b"time_ms,100,200\n0,-90,-90\n", success=False)
        invoke(PAPERS / "pone.0146790.g001.png", "--input", "spectrogram", success=False)

    def test_png_panels(self):
        # Independent box-filter references and credits in fixtures/papers/README.md.
        for doi, crop, mode in [
            ("pone.0146790", "70,935,475,460", "--invert"),
            ("pbio.3000658", "1350,615,640,250", "--normalize"),
            ("pcbi.1005995", "245,842,1060,360", "--normalize"),
        ]:
            path = PAPERS / f"{doi}.g001.png"
            with self.subTest(doi=doi):
                got = json.loads(invoke(path, "--crop", crop, mode))
                self.assertEqual((got["time"], got["frequency"], got["level"]),
                                 ("column", "bin", "intensity"))
                self.assertEqual(got["axis"], list(range(1, 25)))
                self.assertEqual(len(got["records"]), 48)
                rows = list(csv.reader(path.with_suffix(".csv").read_text().splitlines()))
                errors = [abs(actual - int(expected))
                          for record, row in zip(got["records"], rows[1:], strict=True)
                          for actual, expected in zip(record["bins"], row[1:], strict=True)]
                self.assertLess(sum(errors) / len(errors), 2)

    def test_jpeg(self):
        # Priyadarshani et al. (2016), CC BY 4.0, doi:10.1371/journal.pone.0146790.g001
        # Grayscale JPEG of the 2x2 white margin at (100,100). See fixtures/papers/README.md.
        jpeg = base64.b64decode(
            "/9j/4AAQSkZJRgABAQIA7ADsAAD/2wBDAAMCAgICAgMCAgIDAwMDBAYEBAQEBAgGBgUGCQgKCgkI"
            "CQkKDA8MCgsOCwkJDRENDg8QEBEQCgwSExIQEw8QEBD/wAALCAACAAIBAREA/8QAFAABAAAAAAAA"
            "AAAAAAAAAAAACf/EABQQAQAAAAAAAAAAAAAAAAAAAAD/2gAIAQEAAD8AVB//2Q==")
        result = json.loads(invoke("-", data=jpeg))
        # Independent ImageMagick decode gives 254 for all four pixels.
        self.assertEqual([r["bins"] for r in result["records"]], [[254, 254], [254, 254]])

    def test_image_stdin_and_orientation(self):
        def chunk(tag, body):
            return (struct.pack(">I", len(body)) + tag + body
                    + struct.pack(">I", zlib.crc32(tag + body)))

        image = (b"\x89PNG\r\n\x1a\n"
                 + chunk(b"IHDR", struct.pack(">IIBBBBB", 2, 2, 8, 0, 0, 0, 0))
                 + chunk(b"IDAT", zlib.compress(bytes([0, 0, 255, 0, 128, 32])))
                 + chunk(b"IEND", b""))
        result = json.loads(invoke("-", data=image))
        self.assertEqual([r["bins"] for r in result["records"]], [[128, 0], [32, 255]])
        self.assertEqual(json.loads(invoke("-", "--crop", "1,0,1,2", "--invert",
                                           data=image))["records"][0]["bins"], [223, 0])
        small = json.loads(invoke("-", "--resolution", "1x2", data=image))
        self.assertEqual(small["records"][0]["bins"], [80, 128])
        invoke("-", "--crop", "1,1,2,1", data=image, success=False)
        invoke("-", data=image[:30], success=False)
        transparent = (image[:8]
                       + chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 6, 0, 0, 0))
                       + chunk(b"IDAT", zlib.compress(bytes([0, 255, 255, 255, 0])))
                       + chunk(b"IEND", b""))
        self.assertEqual(json.loads(invoke("-", data=transparent))["records"][0]["bins"], [0])

    def test_resolution(self):
        path = PAPERS / "pone.0146790.g001.png"
        for flags, columns, bins in [
            ([], 48, 24),
            (["--resolution", "native"], 160, 80),
            (["--resolution", "128x64"], 128, 64),
            (["--columns", "96"], 96, 24),
            (["--bins", "72"], 48, 72),
            (["--columns", "128", "--bins", "40"], 128, 40),
            (["--resolution", "512x256"], 160, 80),
        ]:
            with self.subTest(flags=flags):
                result = json.loads(invoke(path, "--crop", "70,935,160,80", *flags))
                self.assertEqual(len(result["records"]), columns)
                self.assertEqual(result["axis"], list(range(1, bins + 1)))
                self.assertTrue(all(len(r["bins"]) == bins for r in result["records"]))

    def test_resolution_errors(self):
        path = PAPERS / "pone.0146790.g001.png"
        for flags in [
            ["--resolution", "48"], ["--resolution", "1x2x3"],
            ["--resolution", "0x24"], ["--columns", "0"], ["--bins", "-1"],
            ["--bins", "3", "--resolution", "native"],
            ["--resolution", "1x1", "--columns", "2"],
        ]:
            with self.subTest(flags=flags):
                invoke(path, *flags, success=False)

    def test_audio_is_out_of_scope(self):
        data = struct.pack("<4sI4s4sIHHIIHH4sIh", b"RIFF", 38, b"WAVE", b"fmt ",
                           16, 1, 1, 8000, 16000, 2, 16, b"data", 2, 0)
        invoke("-", data=data, success=False)

    def test_csv_output(self):
        path = PAPERS / "pone.0146790.g001.png"
        rows = invoke(path, "--crop", "70,935,475,460", "--invert", "--start", "45",
                      "--duration", "1", "--format", "csv", "--detail", "frames")
        row, = csv.DictReader(rows.splitlines())
        self.assertEqual(row["harmonics"], "[]")
        self.assertEqual((row["start_column"], row["end_column"], row["peak_bin"]), ("45", "46", "3"))

    def test_rejections(self):
        for source in [b"", b"RIFFbroken", b"time_ms,100\n0,nan", b"time_ms,100\n1,0\n0,-1"]:
            invoke("-", data=source, success=False)
        invoke("-", "--max-tokens", "4", data=(PAPERS / "pbio.3000658.g001.png").read_bytes(), success=False)
        invoke("-", "--detail", "unknown", data=b"", success=False)


if __name__ == "__main__":
    unittest.main(verbosity=2)
