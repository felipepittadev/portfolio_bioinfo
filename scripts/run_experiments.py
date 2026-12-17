from __future__ import annotations

import csv
import json
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TARGETS = ROOT / "data/targets"
OFFTARGET = ROOT / "data/offtarget/apis_mellifera_GCF_003254395.2_rna.fna"
SECONDARY = ROOT / "data/secondary/helicoverpa_armigera_GCF_030705265.1_rna.fna"
REPORTS = ROOT / "reports"
BASELINE = REPORTS / "reference_screen_2026-12-17.csv"


def summarize(path: Path) -> dict:
    with path.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    flagged = sum(int(row["offtarget_kmers"]) > 0 for row in rows)
    return {"windows": len(rows), "flagged": flagged, "zero_hit": len(rows) - flagged,
            "flagged_pct": round(100 * flagged / len(rows), 2) if rows else 0.0}


def run_cli(k: int) -> float:
    output = REPORTS / f"sweep_k{k}.csv"
    command = [sys.executable, "-m", "src.analyzer", "--target", str(TARGETS),
               "--offtarget", str(OFFTARGET), "--secondary", str(SECONDARY),
               "--window", "250", "--step", "25", "-k", str(k), "--out", str(output),
               "--progress-every", "5000"]
    print(f"\n[{datetime.now().astimezone().isoformat(timespec='seconds')}] Iniciando k={k}; saída: {output}", flush=True)
    started = time.perf_counter()
    subprocess.run(command, cwd=ROOT, check=True)
    elapsed = time.perf_counter() - started
    result = {"k": k, "elapsed_seconds": round(elapsed, 2), **summarize(output)}
    state_path = REPORTS / "sweep_progress.json"
    state = json.loads(state_path.read_text(encoding="utf-8")) if state_path.exists() else {}
    state[f"k{k}"] = result
    state["updated_utc"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    state_path.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
    print(f"Concluído k={k}: {result}", flush=True)
    return elapsed


def main() -> None:
    REPORTS.mkdir(parents=True, exist_ok=True)
    if not BASELINE.exists():
        raise FileNotFoundError(f"CSV baseline ausente: {BASELINE}")
    baseline_stats = summarize(BASELINE)
    state_path = REPORTS / "sweep_progress.json"
    state = {"baseline_k21": baseline_stats,
             "note": "k=21 reaproveita o CSV de referência; este protocolo só faz duas varreduras completas, para k=19 e k=23.",
             "updated_utc": datetime.now(timezone.utc).isoformat(timespec="seconds")}
    state_path.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
    print(f"Baseline k=21: {baseline_stats}", flush=True)
    run_cli(19)
    run_cli(23)
    subprocess.run([sys.executable, "scripts/analyze_results.py"], cwd=ROOT, check=True)
    print("Sweep finalizado; veja reports/sweep_progress.json e docs/figures/fig4_k_sweep.png", flush=True)


if __name__ == "__main__":
    main()
