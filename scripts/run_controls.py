"""Run positive/negative controls with one streaming pass over references."""
from __future__ import annotations
import csv, json, random, subprocess, sys, time
from pathlib import Path
from Bio import SeqIO

ROOT=Path(__file__).resolve().parents[1]
TARGETS=ROOT/"data/targets"
OFF=ROOT/"data/offtarget/apis_mellifera_GCF_003254395.2_rna.fna"
SECONDARY=ROOT/"data/secondary/helicoverpa_armigera_GCF_030705265.1_rna.fna"
CONTROL_DIR=ROOT/"outputs/controls/combined_targets"
OUT=ROOT/"reports/controls_k21_combined.csv"

def main():
    CONTROL_DIR.mkdir(parents=True,exist_ok=True)
    for source in TARGETS.glob("*.fasta"):
        (CONTROL_DIR/source.name).write_bytes(source.read_bytes())
    rng=random.Random(42)
    negative="".join(rng.choices("ATCG",weights=[.3,.3,.2,.2],k=2000))
    (CONTROL_DIR/"ctrl_negative_random.fasta").write_text(f">ctrl_negative_seed42\n{negative}\n",encoding="utf-8")
    for rec in SeqIO.parse(str(OFF),"fasta"):
        seq=str(rec.seq).upper().replace("U","T")
        positive=seq[50:550]
        if len(positive)==500 and set(positive)<=set("ACGT"):
            source_id=rec.id
            break
    else:
        raise RuntimeError("No clean 500 nt positive-control slice found")
    (CONTROL_DIR/"ctrl_positive_apis.fasta").write_text(f">ctrl_positive_{source_id}\n{positive}\n",encoding="utf-8")
    command=[sys.executable,"-m","src.analyzer","--target",str(CONTROL_DIR),"--offtarget",str(OFF),"--secondary",str(SECONDARY),"--window","250","--step","25","-k","21","--out",str(OUT),"--progress-every","5000"]
    print("Single combined scan: six target/control FASTAs",flush=True)
    subprocess.run(command,cwd=ROOT,check=True)
    with OUT.open(encoding="utf-8",newline="") as fh: rows=list(csv.DictReader(fh))
    groups={"negative_random_seed42":[],"positive_apis_transcript":[]}
    for row in rows:
        name=row["target_id"].split("|")[0]
        if name=="ctrl_negative_random": groups["negative_random_seed42"].append(row)
        if name=="ctrl_positive_apis": groups["positive_apis_transcript"].append(row)
    def summary(items):
        flagged=sum(int(r["offtarget_kmers"])>0 for r in items)
        return {"windows":len(items),"flagged":flagged,"zero_hit":len(items)-flagged,"flagged_pct":round(100*flagged/len(items),2) if items else 0}
    baseline=list(csv.DictReader((ROOT/"reports/reference_screen_2026-12-17.csv").open(encoding="utf-8",newline="")))
    original=[r for r in rows if not r["target_id"].split("|")[0].startswith("ctrl_")]
    result={"method":"one k=21 pass with complete references; controls and six baseline target FASTAs together","positive_source_transcript":source_id,"negative_random_seed":42,"negative":summary(groups["negative_random_seed42"]),"positive":summary(groups["positive_apis_transcript"]),"baseline_reproduction_exact":original==baseline}
    (ROOT/"reports/controls_summary.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(result,indent=2),flush=True)

if __name__=="__main__": main()
