"""Exact k-mer screening of candidate dsRNA windows against FASTA references."""
from __future__ import annotations

import argparse
import csv
import sys
import time
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable, Iterator

from Bio import SeqIO

MAX_OFFTARGET_IDS_PER_WINDOW = 25
Coordinate = tuple[int, int]


@dataclass
class WindowResult:
    target_id: str
    start: int
    end: int
    length_bp: int
    safe_offtarget: bool
    score: float
    offtarget_kmers: int
    offtarget_transcripts: int
    dual_target_kmers: int
    dual_target_pct: float
    gc_pct: float
    max_homopolymer: int
    sample_offtarget_ids: str
    sequence: str


def normalize(sequence: str) -> str:
    """Normalize RNA/DNA text while retaining ambiguous alphabetic bases."""
    return ''.join(c for c in sequence.upper().replace('U', 'T') if c.isalpha())


def valid_kmer_positions(sequence: str, k: int) -> Iterator[tuple[int, str]]:
    """Yield A/C/G/T-only k-mers using a rolling ambiguity counter."""
    if k < 1:
        raise ValueError("k deve ser >= 1.")
    invalid = 0
    for index, base in enumerate(sequence):
        if base not in "ACGT":
            invalid += 1
        expired = index - k
        if expired >= 0 and sequence[expired] not in "ACGT":
            invalid -= 1
        start = index - k + 1
        if start >= 0 and invalid == 0:
            yield start, sequence[start:index + 1]


def valid_kmers(sequence: str, k: int) -> Iterable[str]:
    for _, mer in valid_kmer_positions(sequence, k):
        yield mer


def reverse_complement(sequence: str) -> str:
    return sequence.translate(str.maketrans('ACGT', 'TGCA'))[::-1]


def fasta_paths(path: Path | None) -> list[Path]:
    if path is None:
        return []
    paths = sorted(p for p in path.iterdir() if p.is_file()) if path.is_dir() else [path]
    return [p for p in paths if p.suffix.lower() in {'.fa', '.fasta', '.fna', '.fas'}]


def fasta_records(paths: list[Path]) -> Iterator[tuple[str, str]]:
    """Yield uniquely named records, keeping only one reference record in memory."""
    for path in paths:
        for record in SeqIO.parse(str(path), 'fasta'):
            yield f'{path.stem}|{record.id}', normalize(str(record.seq))


def read_sequences(paths: list[Path]) -> list[tuple[str, str]]:
    """Load target records; reference FASTAs should use fasta_records() streaming."""
    return list(fasta_records(paths))


def max_run(sequence: str) -> int:
    """Return the longest A/C/G/T homopolymer; ambiguous bases break a run."""
    best = run = 0
    last = None
    for base in sequence:
        if base not in 'ACGT':
            run = 0
            last = None
        elif base == last:
            run += 1
            best = max(best, run)
        else:
            run = 1
            last = base
            best = max(best, 1)
    return best


def score_window(
    sequence: str,
    off_kmers: int,
    off_transcripts: int,
    dual: int,
    total_valid: int,
) -> tuple[float, float]:
    if total_valid == 0:
        return 0.0, 0.0

    valid = [base for base in sequence if base in "ACGT"]
    gc = (sum(base in "GC" for base in valid) / len(valid) * 100) if valid else 0.0
    gc_penalty = min(15.0, max(0.0, 40.0 - gc, gc - 60.0) * 0.75)
    if off_kmers:
        gc_penalty *= 0.5

    run_len = max_run(sequence)
    homopolymer_penalty = min(10.0, (run_len - 5) * 3.0) if run_len >= 6 else 0.0
    ambiguous_penalty = min(10.0, sum(base not in "ACGT" for base in sequence) * 2.0)

    if off_kmers:
        score = 45.0 - min(45.0, off_kmers * 2.0 + off_transcripts * 3.0) - gc_penalty
    else:
        dual_bonus = min(10.0, dual / total_valid * 10.0)
        score = 90.0 - gc_penalty - homopolymer_penalty - ambiguous_penalty + dual_bonus
    return round(max(0.0, min(100.0, score)), 2), round(gc, 2)


def analyze(
    target: Path,
    offtarget: Path,
    secondary: Path | None = None,
    window: int = 250,
    step: int = 25,
    kmer: int = 21,
    progress_every: int = 0,
) -> list[WindowResult]:
    if window < 1 or step < 1 or not 1 <= kmer <= window:
        raise ValueError("Use window/step >= 1 e kmer entre 1 e window.")

    targets = read_sequences(fasta_paths(target))
    if not targets:
        raise ValueError(f"Nenhuma sequência FASTA encontrada em {target}")

    # The in-memory index contains only target k-mers and their coordinates.
    target_kmers: dict[str, list[Coordinate]] = {}
    for target_idx, (_, sequence) in enumerate(targets):
        for position, mer in valid_kmer_positions(sequence, kmer):
            target_kmers.setdefault(mer, []).append((target_idx, position))

    windows: list[dict] = []
    occurrence_windows: dict[Coordinate, list[int]] = {}
    for target_idx, (target_id, sequence) in enumerate(targets):
        if not sequence:
            continue
        starts = list(range(0, max(1, len(sequence) - window + 1), step))
        terminal = max(0, len(sequence) - window)
        if terminal not in starts:
            starts.append(terminal)

        for start in starts:
            fragment = sequence[start:start + window]
            positions = [
                (target_idx, start + offset)
                for offset, _ in valid_kmer_positions(fragment, kmer)
            ]
            window_idx = len(windows)
            windows.append({
                "target_id": target_id,
                "start": start,
                "end": start + len(fragment),
                "sequence": fragment,
                "occurrences": positions,
            })
            for coordinate in positions:
                occurrence_windows.setdefault(coordinate, []).append(window_idx)

    off_paths = fasta_paths(offtarget)
    if not off_paths:
        raise ValueError(f"Nenhum FASTA não-alvo encontrado em {offtarget}")
    off_sample_ids_by_window: list[set[str]] = [set() for _ in windows]
    off_transcripts_by_window = [0 for _ in windows]
    matched_off_occurrences: set[Coordinate] = set()
    off_records_seen = 0
    off_started = time.monotonic()

    # Stream one reference record at a time, retaining only target hits and a
    # capped sample of IDs for display.
    for record_id, sequence in fasta_records(off_paths):
        off_records_seen += 1
        if progress_every and off_records_seen % progress_every == 0:
            elapsed = time.monotonic() - off_started
            print(f"[off-target] {off_records_seen:,} registros em {elapsed:.1f}s", file=sys.stderr, flush=True)
        hit_windows: set[int] = set()
        for mer in set(valid_kmers(sequence, kmer)):
            for query in {mer, reverse_complement(mer)}:
                for coordinate in target_kmers.get(query, ()):
                    matched_off_occurrences.add(coordinate)
                    hit_windows.update(occurrence_windows.get(coordinate, ()))
        for window_idx in hit_windows:
            off_transcripts_by_window[window_idx] += 1
            samples = off_sample_ids_by_window[window_idx]
            if len(samples) < MAX_OFFTARGET_IDS_PER_WINDOW:
                samples.add(record_id)
    if not off_records_seen:
        raise ValueError(f"Nenhum registro FASTA não-alvo encontrado em {offtarget}")

    matched_dual_occurrences: set[Coordinate] = set()
    if secondary is not None:
        secondary_paths = fasta_paths(secondary)
        if not secondary_paths:
            raise ValueError(f"Nenhum FASTA secundário encontrado em {secondary}")
        secondary_records_seen = 0
        secondary_started = time.monotonic()
        for _, sequence in fasta_records(secondary_paths):
            secondary_records_seen += 1
            if progress_every and secondary_records_seen % progress_every == 0:
                elapsed = time.monotonic() - secondary_started
                print(f"[secondary] {secondary_records_seen:,} registros em {elapsed:.1f}s", file=sys.stderr, flush=True)
            for mer in set(valid_kmers(sequence, kmer)):
                for query in {mer, reverse_complement(mer)}:
                    matched_dual_occurrences.update(target_kmers.get(query, ()))
        if not secondary_records_seen:
            raise ValueError(f"Nenhum registro FASTA secundário encontrado em {secondary}")

    results: list[WindowResult] = []
    for window_idx, item in enumerate(windows):
        positions = item["occurrences"]
        off_count = sum(position in matched_off_occurrences for position in positions)
        dual_count = sum(position in matched_dual_occurrences for position in positions)
        sample_ids = off_sample_ids_by_window[window_idx]
        transcript_count = off_transcripts_by_window[window_idx]
        score, gc = score_window(item["sequence"], off_count, transcript_count, dual_count, len(positions))
        results.append(WindowResult(
            target_id=item["target_id"],
            start=item["start"],
            end=item["end"],
            length_bp=len(item["sequence"]),
            safe_offtarget=off_count == 0,
            score=score,
            offtarget_kmers=off_count,
            offtarget_transcripts=transcript_count,
            dual_target_kmers=dual_count,
            dual_target_pct=round(dual_count / len(positions) * 100, 2) if positions else 0.0,
            gc_pct=gc,
            max_homopolymer=max_run(item["sequence"]),
            sample_offtarget_ids=",".join(sorted(sample_ids)),
            sequence=item["sequence"],
        ))

    return sorted(results, key=lambda row: (-row.score, -row.dual_target_kmers, row.offtarget_kmers))


def write_csv(results: list[WindowResult], output: Path) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    rows = [asdict(result) for result in results]
    with output.open('w', newline='', encoding='utf-8') as handle:
        writer = csv.DictWriter(handle, fieldnames=list(WindowResult.__dataclass_fields__))
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--target', required=True, type=Path)
    parser.add_argument('--offtarget', required=True, type=Path)
    parser.add_argument('--secondary', type=Path)
    parser.add_argument('--window', type=int, default=250)
    parser.add_argument('--step', type=int, default=25)
    parser.add_argument('-k', '--kmer', type=int, default=21)
    parser.add_argument('--out', type=Path, default=Path('outputs/safernai_result.csv'))
    parser.add_argument('--progress-every', type=int, default=0, help='Relata progresso a cada N registros de referência; 0 desativa.')
    args = parser.parse_args()
    results = analyze(args.target, args.offtarget, args.secondary, args.window, args.step, args.kmer, args.progress_every)
    write_csv(results, args.out)
    print(f'{len(results)} janelas gravadas em {args.out}')


if __name__ == '__main__':
    main()
