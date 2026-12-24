"""Measure whole CLI processes. Run after blood build -o hemophone."""
from pathlib import Path
import statistics
import subprocess
import time

ROOT = Path(__file__).resolve().parents[1]


def measure(name, crop, mode):
    source = (ROOT / "spec/fixtures/papers" / f"{name}.g001.png").read_bytes()
    cmd = [ROOT / "hemophone", "-", "--crop", crop, mode]
    reference = subprocess.check_output(cmd, input=source)
    times = []
    for _ in range(15):
        start = time.perf_counter_ns()
        result = subprocess.check_output(cmd, input=source)
        times.append((time.perf_counter_ns() - start) / 1e6)
        if result != reference:
            raise RuntimeError("Output changed between runs")
    print(f"{name}: median {statistics.median(times):.2f} ms, "
          f"range {min(times):.2f}–{max(times):.2f} ms, {len(reference)} bytes")


# CC BY 4.0. Figure credits and transformations in spec/fixtures/papers/README.md.
measure("pone.0146790", "70,935,475,460", "--invert")
measure("pbio.3000658", "1350,615,640,250", "--normalize")
measure("pcbi.1005995", "245,842,1060,360", "--normalize")
