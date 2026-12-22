"""Static v0.5B invariants and the single v0.5C2 navigation correction; no native execution."""
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
BI=ROOT/"powerbi"
HERE=Path(__file__).parent

def sha(blob):
    return hashlib.sha256(blob).hexdigest()

def canonical(value):
    return sha(json.dumps(value,sort_keys=True,separators=(",",":")).encode())

def check():
    model=BI/"PEI.SemanticModel/model.bim"
    expected=(HERE/"model.sha256").read_text().split()[0]
    assert sha(model.read_bytes())==expected,"Verify portable model before local configuration"
    previous=json.loads((HERE/"source_reference.json").read_text())["entries"]
    baseline=json.loads((HERE/"v05b_report_preservation.json").read_text())
    target=baseline["button_path"]
    preserved=baseline["unchanged_files"]
    actual={p.relative_to(BI).as_posix() for p in (BI/"PEI.Report").rglob("*") if p.is_file()}
    assert actual==set(preserved)|{target}
    for path,digest in preserved.items():
        assert sha((BI/path).read_bytes())==digest,path
    n=links=0
    for path,entry in previous.items():
        file=BI/path
        kind=entry["kind"]
        if kind=="file":
            assert sha(file.read_bytes())==entry["hash"],path
        if kind=="page":
            b=json.loads(file.read_bytes())
            after=b.pop("visualInteractions",[])
            exclusions=entry["exclusions"]
            assert canonical(b)==entry["hash"] and all(link in after for link in exclusions)
            links+=len(exclusions)
            if exclusions:
                new=[link for link in after if link not in exclusions]
                assert len(new)==5 and all(v["type"]=="NoFilter" for v in new)
                assert {v["target"] for v in new}=={v["target"] for v in exclusions}
        if kind=="visual":
            b=json.loads(file.read_bytes());v=b["visual"]
            assert b["name"]==entry["name"]
            assert canonical(v.get("query"))==entry["query"]
            if path==target:
                assert entry["type"]=="textbox" and v["visualType"]=="actionButton"
                action=v["visualContainerObjects"]["visualLink"][0]["properties"]
                assert action["show"]["expr"]["Literal"]["Value"]=="true"
                assert action["type"]["expr"]["Literal"]["Value"]=="'Back'"
                assert v["objects"]["text"][1]["properties"]["text"]["expr"]["Literal"]["Value"]=="'‹   Back to quality'"
            else:
                assert v["visualType"]==entry["type"],path
                if "slicer" in entry:
                    assert canonical(v["objects"])==entry["slicer"]
                if "link" in entry:
                    assert canonical(b)==entry["link"]
            n+=1
    additions=[p for p in actual if p.endswith("visual.json") and p not in previous]
    assert len(additions)==4 and n==89 and links==45
    print("PASS 89 original visual identities/query bindings (one intentional textbox-to-actionButton conversion), 45 prior interaction exclusions, 4 additions, 5 new exclusions, unchanged portable model and all other v0.5B report files; Back action static only")

if __name__=="__main__":
    check()
