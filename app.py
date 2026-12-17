"""SafeRNAi Gradio interface."""
from datetime import datetime
from pathlib import Path

import gradio as gr
import pandas as pd

from src.analyzer import analyze, fasta_paths, write_csv
from src.plotting import plot_safety_profile

ROOT = Path(__file__).parent


def choices(folder: str) -> list[str]:
    return [str(path) for path in fasta_paths(ROOT / folder)]


def selected_path(dropdown_value, uploaded_file) -> Path | None:
    value = uploaded_file or dropdown_value
    return Path(value) if value else None


def run_analysis(target_choice, target_upload, off_choice, off_upload,
                 secondary_choice, secondary_upload, window, step, kmer):
    target = selected_path(target_choice, target_upload)
    offtarget = selected_path(off_choice, off_upload)
    secondary = selected_path(secondary_choice, secondary_upload)
    if target is None or offtarget is None:
        raise gr.Error('Selecione ou envie os FASTAs de alvo e não-alvo.')

    result = analyze(target, offtarget, secondary, int(window), int(step), int(kmer))
    if not result:
        raise gr.Error('Nenhuma janela válida foi encontrada.')

    output_dir = ROOT / 'outputs'
    output = output_dir / f"safernai_result_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}.csv"
    write_csv(result, output)

    free = sum(row.safe_offtarget for row in result)
    best = result[0]
    summary = (
        f'**Janelas analisadas:** {len(result)}  \n'
        f'**Livres de hits exatos:** {free} ({free / len(result) * 100:.1f}%)  \n'
        f'**Janelas com colisão:** {len(result) - free}  \n'
        f'**Melhor janela:** {best.target_id}, {best.start}–{best.end} nt '
        f'(score {best.score})'
    )
    table_rows = []
    for row in result[:5]:
        values = row.__dict__.copy()
        values['sequence_preview'] = values.pop('sequence')[:32] + ('…' if row.length_bp > 32 else '')
        table_rows.append(values)
    return summary, plot_safety_profile(result), pd.DataFrame(table_rows), str(output)


with gr.Blocks(title='SafeRNAi | Triagem de dsRNA') as demo:
    gr.Markdown(
        '# SafeRNAi\n'
        'Triagem exploratória de k-mers candidatos e risco de pareamento exato em referências não-alvo.\n\n'
        '> Um match exato sinaliza perigo potencial de sequência (hazard), não prevê eficácia, exposição '
        'ou dano. A ferramenta não substitui validação experimental e não avalia alinhamentos com mismatches.'
    )
    with gr.Row():
        with gr.Column():
            target = gr.Dropdown(choices('data/targets'), label='FASTA local do alvo', allow_custom_value=True)
            target_upload = gr.File(label='Ou envie FASTA do alvo', file_types=['.fasta', '.fa', '.fna', '.fas'], type='filepath')
        with gr.Column():
            off = gr.Dropdown(choices('data/offtarget'), label='FASTA local não-alvo', allow_custom_value=True)
            off_upload = gr.File(label='Ou envie FASTA não-alvo', file_types=['.fasta', '.fa', '.fna', '.fas'], type='filepath')
        with gr.Column():
            secondary = gr.Dropdown(choices('data/secondary'), label='Segundo alvo local (opcional)', allow_custom_value=True)
            secondary_upload = gr.File(label='Ou envie FASTA secundário (opcional)', file_types=['.fasta', '.fa', '.fna', '.fas'], type='filepath')

    with gr.Row():
        window = gr.Slider(100, 500, value=250, step=25, label='Janela (pb)')
        step = gr.Slider(10, 100, value=25, step=5, label='Passo (pb)')
        kmer = gr.Slider(19, 22, value=21, step=1, label='k-mer (nt)')
    run = gr.Button('Analisar', variant='primary')
    summary = gr.Markdown()
    chart = gr.Plot()
    table = gr.Dataframe(label='Top 5 janelas (sequência abreviada; CSV contém sequência completa)', interactive=False)
    download = gr.File(label='CSV completo')
    run.click(
        run_analysis,
        [target, target_upload, off, off_upload, secondary, secondary_upload, window, step, kmer],
        [summary, chart, table, download],
    )

if __name__ == '__main__':
    demo.launch()
