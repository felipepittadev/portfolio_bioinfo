import hashlib
import json
import platform
from datetime import datetime, timezone
from pathlib import Path


def fasta_stats(path: Path) -> dict:
  h = hashlib.sha256()
  with path.open("rb") as fb:
      while chunk := fb.read(1024 * 1024):
          h.update(chunk)

  n_records = total_nt = n_ambig = 0
  with path.open("r", encoding="utf-8", errors="replace") as f:
    for line in f:
      s = line.strip()
      if not s:
        continue
      if s.startswith(">"):
        n_records += 1
      else:
        up = s.upper()
        n_len = len(up)
        total_nt += n_len
        n_ambig += n_len - (
            up.count("A") + up.count("C") + up.count("G") + up.count("T")
        )

  size_bytes = path.stat().st_size
  return {
      "file": path.as_posix(),
      "size_bytes": size_bytes,
      "size_mib": round(size_bytes / (1024 * 1024), 2),
      "sha256": h.hexdigest(),
      "n_records": n_records,
      "total_nt": total_nt,
      "ambiguous_chars": n_ambig,
  }


def main():
  groups = {
      "targets": sorted(Path("data/targets").glob("*.f*a")),
      "offtarget": sorted(Path("data/offtarget").glob("*.f*a")),
      "secondary": sorted(Path("data/secondary").glob("*.f*a")),
  }
  manifest = {
      "generated_utc": datetime.now(timezone.utc).isoformat(),
      "python": platform.python_version(),
      "os": platform.platform(),
      "cpu": platform.processor(),
      "datasets": {k: [fasta_stats(p) for p in v] for k, v in groups.items()},
  }
  out = Path("reports/data_manifest.json")
  out.parent.mkdir(parents=True, exist_ok=True)
  out.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
  print(f"Manifesto salvo em {out}")


if __name__ == "__main__":
  main()