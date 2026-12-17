"""Extract curated S. frugiperda mRNA records from the NCBI RefSeq rna.fna."""
from __future__ import annotations

import csv
from pathlib import Path

from Bio import SeqIO

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "downloads" / "sf" / "rna.fna"
OUTPUT = ROOT / "data" / "targets"

# RefSeq records are linked to the study's GenBank accessions through NCBI Gene.
TARGETS = {
    "sf_chitinase": ("XM_035597059.2", "MZ364351.1"),
    "sf_chitin_synthase_b": ("XM_050696839.1", "MZ364352.1"),
    "sf_sweet1": ("XM_035581014.2", "MZ364350.1"),
    "sf_hemolin": ("XM_035598428.2", "MZ364353.1"),
    "sf_beta_tubulin_control": ("XM_035574848.2", ""),
    "sf_actin5c_control": ("XM_035576360.2", ""),
}


def main() -> None:
    if not SOURCE.is_file():
        raise FileNotFoundError(
            f"RNA FASTA de S. frugiperda ausente: {SOURCE}. "
            "Execute scripts.import_ncbi_packages primeiro."
        )
    OUTPUT.mkdir(parents=True, exist_ok=True)
    by_accession = {accession: (slug, genbank) for slug, (accession, genbank) in TARGETS.items()}
    found = set()
    manifest_rows = []

    with SOURCE.open("rt", encoding="utf-8") as fasta:
        for record in SeqIO.parse(fasta, "fasta"):
            if record.id not in by_accession:
                continue
            slug, genbank = by_accession[record.id]
            destination = OUTPUT / f"{slug}_{record.id}.fasta"
            SeqIO.write(record, str(destination), "fasta")
            found.add(record.id)
            manifest_rows.append({
                "target_file": destination.name,
                "refseq_accession": record.id,
                "related_genbank_accession": genbank,
                "length_nt": len(record.seq),
                "description": record.description,
            })
            print(f"[OK] {destination.name} | {len(record.seq)} nt | {record.description}")

    missing = sorted(set(by_accession) - found)
    if missing:
        raise ValueError("Accessions ausentes em rna.fna: " + ", ".join(missing))

    manifest_path = ROOT / "downloads" / "sf" / "selected_targets.tsv"
    with manifest_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(manifest_rows[0]), delimiter="\t")
        writer.writeheader()
        writer.writerows(manifest_rows)


if __name__ == "__main__":
    main()
