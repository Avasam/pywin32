"""TEMPORARY: sort the COM test files by how they behave with pytest-run-parallel.

Files run one after the other, each in its own process: they share the registry, the clipboard and the gencache folder,
and a hang or a crash must not hide the results of the others.
"""

from __future__ import annotations

import re
import subprocess
import sys
import time

FOLDERS = (
    "com/win32com/test",
    "com/win32comext/axscript/test",
    "com/win32comext/shell/test",
)
PARALLEL = ("--iterations=3", "--parallel-threads=auto")
REPEATS = 5
"""Runs a file must pass to count as passing, as races are intermittent"""
FILE_TIMEOUT = 90
OTHER_IGNORES = (
    "adodbapi/test/test_adodbapi_dbapi20.py",
    "win32/test/test_clipboard.py",
    "win32/test/test_win32api.py",
    "win32/test/test_win32clipboard.py",
    "win32/test/test_win32cred.py",
    "win32/test/test_win32evtlogutil.py",
    "win32/test/test_win32timezone.py",
    "win32/test/test_win32file.py",
)
"""What the parallel step in main.yml already ignores outside of the COM folders"""


def run_pytest(*args: str, timeout: float) -> tuple[str, str]:
    """Returns the outcome and the output"""
    process = subprocess.Popen(
        [sys.executable, "-u", "-m", "pytest", *args],
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        encoding="utf-8",
        errors="replace",
    )
    try:
        output, _ = process.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        # Also ends the COM servers started by the tests, which would keep the pipe open
        subprocess.run(
            ["taskkill", "/T", "/F", "/PID", str(process.pid)], capture_output=True
        )
        try:
            output, _ = process.communicate(timeout=15)
        except subprocess.TimeoutExpired as error:
            output = (error.output or b"").decode("utf-8", "replace")
        return "HANG", output
    code = process.returncode
    if code in (0, 5):
        return "PASS" if code == 0 else "NO TESTS", output
    return ("FAIL" if code == 1 else f"CRASH {code & 0xFFFFFFFF:#x}"), output


def show(title: str, output: str) -> None:
    print(f"::group::{title}\n{output}\n::endgroup::")


_, collected = run_pytest("--collect-only", "-q", *FOLDERS, timeout=120)
files = sorted(set(re.findall(r"^(com/[^:\s]+\.py)::", collected, re.MULTILINE)))
if not files:
    sys.exit(f"Nothing was collected:\n{collected}")

results: dict[str, str] = {}
for file in files:
    start = time.monotonic()
    outcome, output = run_pytest(file, "-v", timeout=FILE_TIMEOUT)
    if outcome != "PASS":
        show(f"{file} without threads: {outcome}", output)
        results[file] = f"SERIAL {outcome}"
        continue
    for attempt in range(1, REPEATS + 1):
        outcome, output = run_pytest(
            file,
            "-v",
            "-rA",
            *PARALLEL,
            f"--override-ini=faulthandler_timeout={FILE_TIMEOUT - 30}",
            timeout=FILE_TIMEOUT,
        )
        if outcome != "PASS":
            break
    show(f"{file}: {outcome}, attempt {attempt}", output)
    results[file] = f"{outcome} (attempt {attempt}/{REPEATS})"
    print(f"{results[file]:28} {file} {time.monotonic() - start:.0f}s")

# The real step runs everything in one process, where files can affect each other
bad = [file for file, result in results.items() if not result.startswith("PASS")]
ignores = [f"--ignore={path}" for path in (*OTHER_IGNORES, *bad)]
combined = []
for attempt in range(1, 4):
    outcome, output = run_pytest(
        *ignores,
        *PARALLEL,
        "-v",
        "--override-ini=faulthandler_timeout=200",
        timeout=240,
    )
    show(f"Combined run {attempt}: {outcome}", output)
    combined.append(outcome)

print("TRIAL SUMMARY")
for file, result in results.items():
    print(f"TRIAL {result:28} {file}")
print(f"TRIAL combined, without the files that don't pass: {combined}")
