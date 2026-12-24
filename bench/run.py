"""Measure whole CLI processes. Run after blood build -o hemophone."""
import io
from pathlib import Path
import random
import statistics
import subprocess
import time
import wave

ROOT = Path(__file__).resolve().parents[1]


def measure(name, source, detail):
    cmd = [ROOT / "hemophone", "-", "--detail", detail]
    reference = subprocess.check_output(cmd, input=source)
    times = []
    for _ in range(15):
        start = time.perf_counter_ns()
        result = subprocess.check_output(cmd, input=source)
        times.append((time.perf_counter_ns() - start) / 1e6)
        if result != reference:
            raise RuntimeError("Output changed between runs")
    print(f"{name} {detail}: median {statistics.median(times):.2f} ms, "
          f"range {min(times):.2f}–{max(times):.2f} ms, {len(reference)} bytes")


# CC BY 4.0, Weineck et al. (2020), figure 1c. See spec/fixtures/papers/README.md.
table = ROOT / "spec/fixtures/papers/pbio.3000658.g001.csv"
measure("48x24", table.read_bytes(), "summary")
buf = io.BytesIO()
with wave.open(buf, "wb") as wav:
    wav.setparams((1, 2, 48000, 0, "NONE", ""))
    wav.writeframes(random.Random(42).randbytes(48000 * 10 * 2))
for detail in ("events", "frames", "spectrum"):
    measure("10s PCM", buf.getvalue(), detail)
