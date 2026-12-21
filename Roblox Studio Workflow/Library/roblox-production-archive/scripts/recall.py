"""Search packaged knowledge and check file integrity without loading archived code."""
import argparse, hashlib, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    if hasattr(sys.stdout,"reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("query", nargs="?")
    p.add_argument("--scope", default="")
    p.add_argument("--limit", type=int, default=12)
    p.add_argument("--verify", action="store_true")
    a = p.parse_args()
    manifest = json.loads((ROOT/"files.json").read_text(encoding="utf-8"))
    if a.verify:
        bad = []
        for rel,sha in manifest.items():
            path=(ROOT/rel).resolve()
            if ROOT not in path.parents or not path.is_file() or digest(path)!=sha:
                bad.append(rel)
        print("Verified",len(manifest)-len(bad),"of",len(manifest),"listed files")
        for rel in bad: print("Missing or changed:",rel)
        return int(bool(bad))
    terms = (a.query or "").casefold().split()
    if not terms or a.limit<1: p.error("Supply search words and a positive limit")
    hits=[]
    for rel in manifest:
        path=(ROOT/rel).resolve()
        if ROOT not in path.parents or not path.is_file() or path.suffix not in {".md",".py",".mjs",".js",".ps1",".ffgraph"}:continue
        if a.scope.casefold() not in rel.casefold():continue
        section=""
        for i,line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(),1):
            if line.startswith("#"):section=line[:100].strip("# ")
            s=line.strip()
            if not s:continue
            key=s.casefold()
            if not all(w in (rel+" "+s).casefold() for w in terms):continue
            rank=(0 if all(w in key for w in terms) else 1,0 if rel.endswith("Decisions.md") else 1,
                  int(path.suffix!=".md"),int("/Toolkit/" in rel),int(a.query.casefold() not in key))
            pos=max(0,key.find(terms[0])-90)
            hits.append((rank,rel,i,section,s[pos:pos+285]))
    used={}
    shown=0
    for _,rel,i,section,line in sorted(hits):
        if used.get(rel,0)>=max(3,a.limit//2) and len(set(x[1] for x in hits))>1:continue
        print(f"{rel}:{i}  {section}\n  {line}")
        used[rel]=used.get(rel,0)+1
        shown+=1
        if shown>=a.limit:break
    if not shown:print("No matching passage. Try a shorter term or omit --scope.")
    return 0

if __name__=="__main__":sys.exit(main())
