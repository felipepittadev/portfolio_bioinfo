from pathlib import Path

import pytest
from Bio.Seq import Seq
from Bio.SeqRecord import SeqRecord

from src.analyzer import (
    analyze,
    fasta_records,
    max_run,
    normalize,
    reverse_complement,
    score_window,
    valid_kmer_positions,
    write_csv,
)


def write_fasta(path: Path, records: dict[str, str]) -> Path:
    path.write_text(
        "".join(f">{record_id}\n{sequence}\n" for record_id, sequence in records.items()),
        encoding="utf-8",
    )
    return path


def test_normalize_rna_and_ambiguous_bases():
    assert normalize("acguN-? 12") == "ACGTN"


def test_valid_kmers_skip_ambiguous_positions():
    assert list(valid_kmer_positions("AAANCCCT", 3)) == [
        (0, "AAA"),
        (4, "CCC"),
        (5, "CCT"),
    ]


def test_reverse_complement():
    assert reverse_complement("AAGTC") == "GACTT"


def test_max_run_ambiguous_base_breaks_homopolymer():
    assert max_run("AAAANAAAA") == 4


def test_score_is_zero_when_window_has_no_valid_kmers():
    assert score_window("NNNN", 0, 0, 0, 0) == (0.0, 0.0)


def test_analyze_includes_terminal_window_and_detects_reverse_complement(tmp_path):
    target = write_fasta(tmp_path / "target.fasta", {"gene": "AAAACCCCGGGG"})
    off = write_fasta(tmp_path / "off.fasta", {"reverse_hit": "GGG"})
    secondary = write_fasta(tmp_path / "secondary.fasta", {"ortholog_candidate": "AAAACCCCGGGG"})

    results = analyze(target, off, secondary, window=8, step=5, kmer=3)
    by_start = {result.start: result for result in results}

    assert set(by_start) == {0, 4}
    assert by_start[4].end == 12
    assert by_start[0].target_id.endswith("|gene")
    assert by_start[0].offtarget_kmers > 0
    assert by_start[0].offtarget_transcripts == 1
    assert not by_start[0].safe_offtarget
    assert by_start[0].dual_target_kmers > 0


def test_analyze_handles_window_with_no_valid_kmers(tmp_path):
    target = write_fasta(tmp_path / "target.fasta", {"ambiguous": "NNNNNNNN"})
    off = write_fasta(tmp_path / "off.fasta", {"reference": "ACGTACGT"})

    results = analyze(target, off, window=8, step=4, kmer=3)

    assert len(results) == 1
    assert results[0].score == 0.0
    assert results[0].dual_target_pct == 0.0
    assert results[0].safe_offtarget


def test_write_csv_keeps_full_sequence_and_result_fields(tmp_path):
    target = write_fasta(tmp_path / "target.fasta", {"gene": "AAAACCCC"})
    off = write_fasta(tmp_path / "off.fasta", {"reference": "TTTT"})
    results = analyze(target, off, window=8, step=4, kmer=3)
    output = tmp_path / "nested" / "result.csv"

    write_csv(results, output)

    content = output.read_text(encoding="utf-8")
    assert "target_id" in content.splitlines()[0]
    assert "sequence" in content.splitlines()[0]
    assert "AAAACCCC" in content


@pytest.mark.parametrize(
    ("window", "step", "kmer"),
    [(0, 1, 1), (8, 0, 3), (8, 1, 0), (8, 1, 9)],
)
def test_analyze_rejects_invalid_parameter_limits(tmp_path, window, step, kmer):
    target = write_fasta(tmp_path / "target.fasta", {"gene": "ACGTACGT"})
    off = write_fasta(tmp_path / "off.fasta", {"reference": "ACGT"})

    with pytest.raises(ValueError, match="window/step"):
        analyze(target, off, window=window, step=step, kmer=kmer)


def test_analyze_rejects_empty_target_fasta(tmp_path):
    target = tmp_path / "empty_target.fasta"
    target.write_text("", encoding="utf-8")
    off = write_fasta(tmp_path / "off.fasta", {"reference": "ACGT"})

    with pytest.raises(ValueError, match="Nenhuma sequência FASTA"):
        analyze(target, off, window=4, step=1, kmer=2)


def test_analyze_rejects_empty_reference_fasta(tmp_path):
    target = write_fasta(tmp_path / "target.fasta", {"gene": "ACGT"})
    off = tmp_path / "empty_off.fasta"
    off.write_text("", encoding="utf-8")

    with pytest.raises(ValueError, match="Nenhum registro FASTA"):
        analyze(target, off, window=4, step=1, kmer=2)


def test_analyze_rejects_malformed_truncated_fasta(tmp_path):
    target = tmp_path / "truncated.fasta"
    target.write_text("ACGTACGT", encoding="utf-8")
    off = write_fasta(tmp_path / "off.fasta", {"reference": "ACGT"})

    with pytest.raises(ValueError):
        analyze(target, off, window=4, step=1, kmer=2)


def test_fasta_records_yields_incrementally(monkeypatch, tmp_path):
    calls = []

    def fake_parse(_path, _format):
        def records():
            calls.append("first")
            yield SeqRecord(Seq("ACGT"), id="one", description="one")
            calls.append("second")
            yield SeqRecord(Seq("TGCA"), id="two", description="two")

        return records()

    monkeypatch.setattr("src.analyzer.SeqIO.parse", fake_parse)
    records = fasta_records([tmp_path / "streamed.fasta"])

    assert calls == []
    assert next(records) == ("streamed|one", "ACGT")
    assert calls == ["first"]
    assert next(records) == ("streamed|two", "TGCA")
    assert calls == ["first", "second"]


def test_analysis_is_invariant_to_target_strand(tmp_path):
    from src.analyzer import reverse_complement

    forward = "ACGTTGCAACCT"
    rc = reverse_complement(forward)
    off = write_fasta(tmp_path / "off.fasta", {"ref": forward})
    secondary = write_fasta(tmp_path / "secondary.fasta", {"ref2": forward})
    fwd_target = write_fasta(tmp_path / "forward.fasta", {"target": forward})
    rc_target = write_fasta(tmp_path / "reverse.fasta", {"target": rc})

    fwd = analyze(fwd_target, off, secondary, window=len(forward), step=1, kmer=4)[0]
    rev = analyze(rc_target, off, secondary, window=len(rc), step=1, kmer=4)[0]

    assert (fwd.offtarget_kmers, fwd.offtarget_transcripts, fwd.dual_target_kmers,
            fwd.dual_target_pct, fwd.gc_pct, fwd.score) == (
            rev.offtarget_kmers, rev.offtarget_transcripts, rev.dual_target_kmers,
            rev.dual_target_pct, rev.gc_pct, rev.score)
