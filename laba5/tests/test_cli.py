"""Интеграционные тесты CLI через subprocess (включая Вариант 9)."""

import subprocess
import sys
from pathlib import Path
import pytest

ROOT = Path(__file__).resolve().parent.parent
MAIN = ROOT / "main.py"


def run_cli(*args: str) -> subprocess.CompletedProcess:
    """Запустить main.py с аргументами и вернуть результат."""
    return subprocess.run(
        [sys.executable, str(MAIN), *args],
        capture_output=True,
        text=True,
        cwd=ROOT,
        timeout=30,
    )


class TestCLI:
    def test_runs_successfully(self):
        r = run_cli("--kind", "sine", "--n", "20", "--window", "3", "--seed", "1")
        assert r.returncode == 0, r.stderr
        assert "mean" in r.stdout
        assert "skewness_pearson" in r.stdout
        assert "SMA" in r.stdout
        assert "WMA" in r.stdout

    def test_all_kinds_work(self):
        for kind in ("random", "sine", "trend", "squared"):
            r = run_cli("--kind", kind, "--n", "15")
            assert r.returncode == 0, f"{kind}: {r.stderr}"

    def test_defaults_work(self):
        r = run_cli()
        assert r.returncode == 0, r.stderr
        assert "генератор 'squared'" in r.stdout

    def test_edge_case_window_equals_n(self):
        r = run_cli("--kind", "squared", "--n", "10", "--window", "10", "--seed", "9")
        assert r.returncode == 0, r.stderr
        assert "k == n" in r.stdout

    def test_invalid_kind_fails(self):
        r = run_cli("--kind", "foo")
        assert r.returncode != 0

    def test_invalid_n_fails_gracefully(self):
        r = run_cli("--n", "-5")
        assert r.returncode == 1
        assert "Ошибка" in r.stderr

    def test_window_bigger_than_n_fails_gracefully(self):
        r = run_cli("--kind", "squared", "--n", "5", "--window", "10")
        assert r.returncode == 1
        assert "Ошибка" in r.stderr

    def test_benchmark_flag(self):
        r = run_cli("--kind", "random", "--n", "50", "--window", "5", "--benchmark")
        assert r.returncode == 0, r.stderr
        assert "list" in r.stdout and "deque" in r.stdout


class TestCLIIO:
    """Тесты расширения --save / --load / --export."""

    def test_save_then_load(self, tmp_path: Path):
        pytest.importorskip("num_series.io_json")
        path = tmp_path / "series.json"
        r1 = run_cli("--kind", "squared", "--n", "15", "--save", str(path))
        assert r1.returncode == 0, r1.stderr
        assert path.exists()

        r2 = run_cli("--load", str(path), "--window", "3")
        assert r2.returncode == 0, r2.stderr

    def test_export_csv(self, tmp_path: Path):
        csv_path = tmp_path / "out.csv"
        r = run_cli("--kind", "squared", "--n", "15", "--window", "3", "--export", str(csv_path))
        assert r.returncode == 0, r.stderr
        assert csv_path.exists()
        assert "index,value,sma,wma,ema" in csv_path.read_text(encoding="utf-8")

    def test_load_missing_file_fails(self, tmp_path: Path):
        pytest.importorskip("num_series.io_json")
        r = run_cli("--load", str(tmp_path / "nope.json"))
        assert r.returncode == 1