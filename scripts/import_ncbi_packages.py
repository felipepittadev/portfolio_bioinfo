"""Import selected RNA FASTAs and provenance from three NCBI Datasets ZIP packages."""
from __future__ import annotations

import argparse
import hashlib
import json
import zipfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
METADATA_ENTRIES = (
    ("README.md", "README.md"),
    ("md5sum.txt", "md5sum.txt"),
    ("ncbi_dataset/data/data_summary.tsv", "data_summary.tsv"),
    ("ncbi_dataset/data/assembly_data_report.jsonl", "assembly_data_report.jsonl"),
    ("ncbi_dataset/data/dataset_catalog.json", "dataset_catalog.json"),
)
PACKAGES = {
    "sf": {
        "accession": "GCF_023101765.2",
        "assembly": "AGI-APGP_CSIRO_Sfru_2.0",
        "rna_destination": Path("downloads/sf/rna.fna"),
    },
    "ha": {
        "accession": "GCF_030705265.1",
        "assembly": "ASM3070526v1",
        "rna_destination": Path("data/secondary/helicoverpa_armigera_GCF_030705265.1_rna.fna"),
    },
    "am": {
        "accession": "GCF_003254395.2",
        "assembly": "Amel_HAv3.1",
        "rna_destination": Path("data/offtarget/apis_mellifera_GCF_003254395.2_rna.fna"),
    },
}


def md5_file(path: Path) -> str:
    digest = hashlib.md5()
    with path.open("rb") as handle:
        while chunk := handle.read(1024 * 1024):
            digest.update(chunk)
    return digest.hexdigest()


def normalize_manifest_path(filename: str) -> str:
    normalized = filename.strip()
    if normalized.startswith("*"):
        normalized = normalized[1:]
    normalized = normalized.replace("\\", "/")
    while normalized.startswith("./"):
        normalized = normalized[2:]
    return normalized


def read_manifest(archive: zipfile.ZipFile) -> dict[str, str]:
    lines = archive.read("md5sum.txt").decode("utf-8").splitlines()
    manifest = {}
    for line in lines:
        if not line.strip():
            continue
        checksum, filename = line.split(maxsplit=1)
        manifest[normalize_manifest_path(filename)] = checksum.lower()
    return manifest


def md5_entry(archive: zipfile.ZipFile, entry_name: str) -> str:
    digest = hashlib.md5()
    with archive.open(entry_name) as entry:
        while chunk := entry.read(1024 * 1024):
            digest.update(chunk)
    return digest.hexdigest()


def copy_entry_verified(
    archive: zipfile.ZipFile,
    entry_name: str,
    destination: Path,
    expected_md5: str | None = None,
) -> str:
    destination.parent.mkdir(parents=True, exist_ok=True)
    # Some package files, including md5sum.txt and README.md, are not listed in
    # the manifest. Hash the ZIP entry so those files can also be re-imported safely.
    expected_md5 = expected_md5 or md5_entry(archive, entry_name)
    if destination.exists():
        actual = md5_file(destination)
        if actual == expected_md5:
            return actual
        raise FileExistsError(f"Arquivo existente não corresponde ao pacote: {destination}")

    partial = destination.with_name(destination.name + ".partial")
    digest = hashlib.md5()
    try:
        with archive.open(entry_name) as source, partial.open("wb") as output:
            while chunk := source.read(1024 * 1024):
                digest.update(chunk)
                output.write(chunk)
        actual = digest.hexdigest()
        if expected_md5 and actual != expected_md5:
            raise ValueError(f"MD5 divergente para {entry_name}: {actual} != {expected_md5}")
        partial.replace(destination)
        return actual
    except Exception:
        partial.unlink(missing_ok=True)
        raise


def import_package(label: str, archive_path: Path) -> None:
    spec = PACKAGES[label]
    if not archive_path.is_file():
        raise FileNotFoundError(f"ZIP não encontrado: {archive_path}")

    with zipfile.ZipFile(archive_path) as archive:
        manifest = read_manifest(archive)
        report_entry = "ncbi_dataset/data/assembly_data_report.jsonl"
        report = json.loads(archive.read(report_entry).decode("utf-8").splitlines()[0])
        info = report.get("assemblyInfo", {})
        report_accessions = {report.get("accession"), info.get("pairedAssembly", {}).get("accession")}
        if spec["accession"] not in report_accessions:
            raise ValueError(f"{archive_path.name} não contém {spec['accession']}")
        if info.get("assemblyName") != spec["assembly"]:
            raise ValueError(f"Assembly inesperado em {archive_path.name}: {info.get('assemblyName')}")

        rna_entry = f"ncbi_dataset/data/{spec['accession']}/rna.fna"
        expected = manifest.get(rna_entry)
        if not expected:
            raise ValueError(f"Sem MD5 no manifesto para {rna_entry}")
        rna_md5 = copy_entry_verified(
            archive, rna_entry, ROOT / spec["rna_destination"], expected
        )

        metadata_dir = ROOT / "downloads" / label
        metadata_records = {}
        for entry_name, filename in METADATA_ENTRIES:
            if entry_name not in archive.namelist():
                raise ValueError(f"Metadado ausente no pacote: {entry_name}")
            expected_metadata_md5 = manifest.get(entry_name)
            digest = copy_entry_verified(
                archive, entry_name, metadata_dir / filename, expected_metadata_md5
            )
            metadata_records[filename] = digest

        provenance = {
            "source": "NCBI Datasets, RefSeq",
            "package": archive_path.name,
            "imported_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "assembly_accession": spec["accession"],
            "assembly_name": spec["assembly"],
            "rna_entry_in_package": rna_entry,
            "rna_destination": spec["rna_destination"].as_posix(),
            "rna_md5": rna_md5,
            "metadata_md5": metadata_records,
        }
        destination = metadata_dir / "provenance.json"
        destination.write_text(json.dumps(provenance, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"[OK] {label}: {spec['accession']} -> {spec['rna_destination']} (MD5 {rna_md5})")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sf-zip", required=True, type=Path, help="S. frugiperda RefSeq package")
    parser.add_argument("--ha-zip", required=True, type=Path, help="H. armigera RefSeq package")
    parser.add_argument("--am-zip", required=True, type=Path, help="A. mellifera RefSeq package")
    args = parser.parse_args()
    for label, archive in (("sf", args.sf_zip), ("ha", args.ha_zip), ("am", args.am_zip)):
        import_package(label, archive)


if __name__ == "__main__":
    main()
