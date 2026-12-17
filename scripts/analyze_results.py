import csv
import json
import re
import statistics
from collections import defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

# Coordenadas CDS oficiais RefSeq (1-based inclusivo), consultadas em 17/12/2026; cópia em reports/refseq_cds_features.json
GENE_META = {
    "XM_035576360.2": ("actin-5C (controle)", 362, 1492),
    "XM_035574848.2": ("beta-tubulin (controle)", 168, 1499),
    "XM_050696839.1": ("chitin synthase B (chs-2-like)", 181, 4755),
    "XM_035597059.2": ("endochitinase", 111, 1778),
    "XM_035598428.2": ("hemolin", 116, 1372),
    "XM_035581014.2": ("SWEET1", 181, 870),
}
GENE_ORDER = list(GENE_META.keys())


def parse_accession(target_id: str) -> str:
  return target_id.split("|")[-1].strip()


def region_label(start: int, end: int, cds_1based: tuple[int, int]) -> str:
  cds0, cds1 = cds_1based[0] - 1, cds_1based[1]  # 0-based half-open
  if end <= cds0:
    return "5' UTR"
  if start >= cds1:
    return "3' UTR"
  if start >= cds0 and end <= cds1:
    return "CDS"
  return "CDS/UTR"


def load_rows(csv_path: Path) -> list[dict]:
  rows = []
  with csv_path.open("r", encoding="utf-8", newline="") as f:
    for r in csv.DictReader(f):
      r["_acc"] = parse_accession(r["target_id"])
      r["_start"] = int(r["start"])
      r["_end"] = int(r["end"])
      r["_len"] = int(r["length_bp"])
      r["_off_kmers"] = int(r["offtarget_kmers"])
      r["_off_tx"] = int(r["offtarget_transcripts"])
      r["_safe_flag"] = r["safe_offtarget"].strip().lower() == "true"
      r["_dual_kmers"] = int(r["dual_target_kmers"])
      r["_dual_pct"] = float(r["dual_target_pct"])
      r["_gc"] = float(r["gc_pct"])
      r["_score"] = float(r["score"])
      r["_hp"] = int(r["max_homopolymer"])
      rows.append(r)
  return rows


def main():
  csv_path = Path("reports/reference_screen_2026-12-17.csv")
  fig_dir = Path("docs/figures")
  fig_dir.mkdir(parents=True, exist_ok=True)

  rows = load_rows(csv_path)
  flag_mismatch = sum((r["_off_kmers"] == 0) != r["_safe_flag"] for r in rows)

  by_gene = defaultdict(list)
  for r in rows:
    by_gene[r["_acc"]].append(r)

  summary = []
  for acc in GENE_ORDER + sorted(k for k in by_gene if k not in GENE_ORDER):
    grows = sorted(by_gene[acc], key=lambda x: x["_start"])
    if not grows:
      continue
    label, c_start, c_end = GENE_META.get(acc, (acc, None, None))
    total = len(grows)
    flagged = sum(1 for r in grows if r["_off_kmers"] > 0)
    zero_hit = total - flagged
    reg_counts = defaultdict(lambda: [0, 0])  # [total, flagged]
    for r in grows:
      reg = (
          region_label(r["_start"], r["_end"], (c_start, c_end))
    if c_start is not None and c_end is not None
    else "N/A"
      )
      reg_counts[reg][0] += 1
      if r["_off_kmers"] > 0:
        reg_counts[reg][1] += 1

    top = max(grows, key=lambda r: r["_score"])
    summary.append({
        "accession": acc,
        "gene": label,
        "windows": total,
        "zero_hit_windows": zero_hit,
        "flagged_windows": flagged,
        "flagged_pct": round(100 * flagged / total, 1),
        "max_offtarget_kmers": max(r["_off_kmers"] for r in grows),
        "max_offtarget_tx": max(r["_off_tx"] for r in grows),
        "mean_dual_pct": round(
            statistics.mean(r["_dual_pct"] for r in grows), 2
        ),
        "max_dual_pct": round(max(r["_dual_pct"] for r in grows), 2),
        "mean_gc_pct": round(statistics.mean(r["_gc"] for r in grows), 1),
        "top_window": f"{top['_start']}-{top['_end']} ({top['_score']:.2f})",
        "regions": dict(reg_counts),
    })

  # Salvar JSON e tabela Markdown
  totals = {
      "total_windows": len(rows),
      "zero_hit_windows": sum(1 for r in rows if r["_off_kmers"] == 0),
      "flagged_windows": sum(1 for r in rows if r["_off_kmers"] > 0),
      "flag_vs_kmers_mismatch": flag_mismatch,
      "genes": summary,
  }
  Path("reports/summary_stats.json").write_text(
      json.dumps(totals, indent=2), encoding="utf-8"
  )

  md_lines = [
      "| Gene | Accession | Janelas | 0 hits (*A. mel.*) | ≥1 hit (*A. mel.*) |"
      " % alerta | *H. arm.* médio (%) | *H. arm.* máx (%) | GC médio (%) | Top"
      " janela (score) |",
      "| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |"
      " :---: |",
  ]
  for s in summary:
    md_lines.append(
        f"| {s['gene']} | `{s['accession']}` | {s['windows']} |"
        f" {s['zero_hit_windows']} | {s['flagged_windows']} |"
        f" {s['flagged_pct']:.1f}% | {s['mean_dual_pct']:.2f} |"
        f" {s['max_dual_pct']:.2f} | {s['mean_gc_pct']:.1f} |"
        f" `{s['top_window']}` |"
    )
  md_lines.append(
      f"| **Total** | **6 transcritos** | **{totals['total_windows']}** | "
      f"**{totals['zero_hit_windows']}** | **{totals['flagged_windows']}** | "
      f"**{100 * totals['flagged_windows'] / totals['total_windows']:.1f}%** |"
      " — | — | — | — |"
  )
  md_lines.append("\n### Quebra por região anotada no RefSeq (CDS vs. UTR)\n")
  md_lines.append("| Gene | Região | Janelas | ≥1 hit (*A. mel.*) |")
  md_lines.append("| :--- | :--- | :---: | :---: |")
  for s in summary:
    for reg, (tot_r, flg_r) in s["regions"].items():
      md_lines.append(f"| {s['gene']} | {reg} | {tot_r} | {flg_r} |")

  Path("reports/summary_table.md").write_text(
      "\n".join(md_lines) + "\n", encoding="utf-8"
  )

  # Figura 2 — Resumo empilhado por gene
  fig, ax = plt.subplots(figsize=(9.5, 4.8))
  labels = [s["gene"] for s in summary][::-1]
  pct_zero = [100 - s["flagged_pct"] for s in summary][::-1]
  pct_flag = [s["flagged_pct"] for s in summary][::-1]
  raw_meta = [
      (s["zero_hit_windows"], s["flagged_windows"], s["mean_dual_pct"])
      for s in summary
  ][::-1]

  ax.barh(
      labels, pct_zero, color="#2a9d8f", label="0 k-mers exatos em A. mellifera"
  )
  ax.barh(
      labels,
      pct_flag,
      left=pct_zero,
      color="#e76f51",
      label="≥1 k-mer exato em A. mellifera",
  )
  for i, (z, fl, dmean) in enumerate(raw_meta):
    ax.text(
        101.2,
        i,
        f"{z}/{z + fl} sem hit | H. arm. {dmean:.1f}%",
        va="center",
        fontsize=8.5,
    )

  ax.set_xlim(0, 134)
  ax.set_xlabel("% das janelas de 250 bp")
  ax.set_title(
      "Triagem exata (k=21) por transcrito alvo de S. frugiperda (n=559"
      " janelas)"
  )
  ax.legend(loc="upper center", bbox_to_anchor=(0.5, 1.13), ncol=2, frameon=True, fontsize=8.5)
  ax.spines[["top", "right"]].set_visible(False)
  fig.tight_layout()
  fig.savefig(fig_dir / "fig2_gene_summary.png", dpi=200)
  plt.close(fig)

  # Figura 3 — Perfil posicional ao longo do transcrito
  ordered_accs = [s["accession"] for s in summary]
  fig, axes = plt.subplots(
      len(ordered_accs), 1, figsize=(10, 11.5), sharey=True
  )
  if len(ordered_accs) == 1:
    axes = [axes]
  for ax, acc in zip(axes, ordered_accs):
    grows = sorted(by_gene[acc], key=lambda x: x["_start"])
    label, c_start, c_end = GENE_META.get(acc, (acc, None, None))
    mids = [(r["_start"] + r["_end"]) / 2 for r in grows]
    duals = [r["_dual_pct"] for r in grows]
    flags = [r["_off_kmers"] > 0 for r in grows]

    ax.plot(mids, duals, color="#264653", linewidth=1.2, alpha=0.85, zorder=2)
    ax.scatter(
        [m for m, f in zip(mids, flags) if not f],
        [d for d, f in zip(duals, flags) if not f],
        color="#2a9d8f",
        s=18,
        zorder=3,
        label="0 hits exatos (A. mel.)",
    )
    ax.scatter(
        [m for m, f in zip(mids, flags) if f],
        [d for d, f in zip(duals, flags) if f],
        color="#e76f51",
        marker="x",
        s=28,
        zorder=4,
        label="≥1 hit exato (A. mel.)",
    )
    if c_start and c_end:
      ax.axvline(c_start, color="#6c757d", linestyle="--", linewidth=0.9)
      ax.axvline(c_end, color="#6c757d", linestyle="--", linewidth=0.9)
      ax.axvspan(c_start, c_end, color="#e9ecef", alpha=0.55, zorder=0)

    ax.set_title(
        f"{label} ({acc}) — área sombreada: CDS anotada no RefSeq",
        loc="left",
        fontsize=9.5,
        pad=3,
    )
    ax.set_ylabel("H. arm. (%)")
    ax.set_ylim(-3, 103)
    ax.spines[["top", "right"]].set_visible(False)

  axes[-1].set_xlabel("Posição central da janela no transcrito (nt)")
  handles, leg_labels = axes[0].get_legend_handles_labels()
  fig.legend(
      handles,
      leg_labels,
      loc="lower center",
      bbox_to_anchor=(0.5, 0.005),
      ncol=2,
      frameon=True,
      fontsize=8.5,
  )
  fig.suptitle(
      "Perfil posicional de conservação em H. armigera e alertas exatos em A."
      " mellifera (k=21)",
      y=0.995,
      fontsize=11,
  )
  fig.tight_layout(rect=(0, 0.045, 1, 0.965))
  fig.savefig(fig_dir / "fig3_transcript_profiles.png", dpi=200)
  plt.close(fig)

  # Figura 4 (opcional) — Sensibilidade a k se houver reports/sweep_k*.csv
  sweeps = []
  for p in sorted(Path("reports").glob("sweep_k*.csv")):
    m = re.search(r"sweep_k(\d+)\.csv$", p.name)
    if not m:
      continue
    srows = load_rows(p)
    sweeps.append((
        int(m.group(1)),
        100 * sum(r["_off_kmers"] > 0 for r in srows) / len(srows),
        statistics.mean(r["_dual_pct"] for r in srows),
    ))
  if sweeps:
    sweeps.sort()
    ks, off_pcts, dual_means = zip(*sweeps)
    fig, ax = plt.subplots(figsize=(7, 4.2))
    ax.plot(
        ks,
        off_pcts,
        marker="o",
        color="#e76f51",
        label="% janelas com ≥1 hit (A. mellifera)",
    )
    ax.plot(
        ks,
        dual_means,
        marker="s",
        color="#264653",
        label="% médio de k-mers em H. armigera",
    )
    ax.set_xticks(ks)
    ax.set_xlabel("Tamanho do k-mer (nt)")
    ax.set_ylabel("Percentual (%)")
    ax.set_title("Sensibilidade dos resultados ao tamanho de k")
    ax.legend(frameon=True, fontsize=8.5)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(fig_dir / "fig4_k_sweep.png", dpi=200)
    plt.close(fig)

  print(f"OK | mismatch flag vs kmers={flag_mismatch}")
  print("Gerados: reports/summary_stats.json, reports/summary_table.md e docs/figures/")


if __name__ == "__main__":
  main()