"""Plots for SafeRNAi analysis results."""
from matplotlib.figure import Figure

from .analyzer import WindowResult


def plot_safety_profile(results: list[WindowResult]) -> Figure:
    ordered = sorted(results, key=lambda row: (row.target_id, row.start, row.end))
    centers = [(row.start + row.end) / 2 for row in ordered]
    spacings = [
        centers[index + 1] - centers[index]
        for index in range(len(centers) - 1)
        if ordered[index + 1].target_id == ordered[index].target_id
        and centers[index + 1] > centers[index]
    ]
    bar_width = max(4.0, min(80.0, (min(spacings) if spacings else 25.0) * 0.8))

    fig = Figure(figsize=(11, 7), constrained_layout=True)
    score_ax, hits_ax = fig.subplots(2, 1, sharex=True)

    safe = [row for row in ordered if row.safe_offtarget]
    risk = [row for row in ordered if not row.safe_offtarget]
    target_ids = list(dict.fromkeys(row.target_id for row in ordered))
    for target_id in target_ids:
        group = [row for row in ordered if row.target_id == target_id]
        score_ax.plot(
            [(row.start + row.end) / 2 for row in group],
            [row.score for row in group],
            color='#64748b',
            linewidth=0.9,
            alpha=0.45,
            label=target_id if len(target_ids) <= 5 else None,
        )
    if safe:
        score_ax.scatter(
            [(row.start + row.end) / 2 for row in safe],
            [row.score for row in safe],
            c='#27834a',
            s=28,
            label='Livre em não-alvo',
            zorder=3,
        )
    if risk:
        score_ax.scatter(
            [(row.start + row.end) / 2 for row in risk],
            [row.score for row in risk],
            c='#c74343',
            marker='x',
            s=42,
            label='Alerta off-target',
            zorder=4,
        )
    score_ax.axhline(50, color='#777', linestyle='--', linewidth=1)
    score_ax.set_ylabel('Score (0–100)')
    score_ax.set_ylim(0, 100)
    score_ax.set_title('Perfil de triagem por posição')
    score_ax.grid(True, linestyle=':', alpha=0.45)
    score_ax.legend(loc='lower right', fontsize=8)

    hits_ax.bar(
        centers,
        [row.offtarget_kmers for row in ordered],
        color='#c74343',
        width=bar_width,
        alpha=0.8,
        label='Hits k-mers não-alvo',
    )
    hits_ax.set_ylabel('Hits exatos')
    hits_ax.set_xlabel('Posição no transcrito (nt)')
    hits_ax.grid(True, linestyle=':', alpha=0.45)

    twin = hits_ax.twinx()
    if any(row.dual_target_kmers for row in ordered):
        twin.plot(
            centers,
            [row.dual_target_kmers for row in ordered],
            color='#346da8',
            linewidth=1.8,
            label='Matches no 2º alvo',
        )
        twin.set_ylabel('Matches no 2º alvo', color='#346da8')
    else:
        twin.plot(centers, [row.gc_pct for row in ordered], color='#346da8', linewidth=1.6, label='%GC')
        twin.axhspan(40, 60, color='#77b77f', alpha=0.12, label='GC ideal 40–60%')
        twin.set_ylim(0, 100)
        twin.set_ylabel('%GC (faixa ideal 40–60%)', color='#346da8')

    left_handles, left_labels = hits_ax.get_legend_handles_labels()
    right_handles, right_labels = twin.get_legend_handles_labels()
    hits_ax.legend(left_handles + right_handles, left_labels + right_labels, loc='upper right', fontsize=8)
    return fig
