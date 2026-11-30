"""Checkpoint one A1 analysis and publish aggregate tables only."""

import csv
from datetime import date, datetime, timezone
import io
import json
import re
import subprocess
from pathlib import Path
from zoneinfo import ZoneInfo

from .cache import atomic_write, digest
from .lock import assert_amended
from .locked_inputs import load_locked_inputs
from .locked_stages import stage_headline,stage_secondary,stage_robustness,stage_placebo
from .locked_review import render_review


STAGES = {
    2: (stage_headline,("universe_coverage","headline","market_inputs")),
    3: (stage_secondary,("secondary","enforcement_event_windows","t5_filings_only")),
    4: (stage_robustness,("robustness",)),
    5: (stage_placebo,("placebo",)),
}
FLAGS = set("""scenario grouping fill_enabled m3_rule enforcement_lag_days release link_rule
    quintiles first_formation_year last_return_year minimum_plants maximum_form_a data_mode""".split())
DATES = {"months","first_month","last_month","ff5_last_modified","momentum_last_modified"}
FIT = set("""series model nw_lags status annual_alpha_pct ci_lower_pct ci_upper_pct alpha_p_value
    minimum_detectable_annual_pct beta_Mkt-RF beta_SMB beta_HML beta_RMW beta_CMA beta_Mom
    tracking_error_annual_pct max_drawdown_difference_pct_points passes_locked_margin
    excludes_locked_reference margin_annual_pct reference_annual_pct holm_p_value
    eligible_M3_formations identity_policy""".split())
COLUMNS = {
    **{name:FIT for name in ("headline","secondary","robustness")},
    "universe_coverage":set("""formation comparison_set ticker_holders r6_flagged_candidate_issuers
        held_out_by_r6 unpriced_no_ticker_or_history""".split()) | {
        f"{side}_{name}" for side in ("U","S") for name in (
            "priced_at_formation","included","formation_price_drops","series_end_exits","gap_exits")},
    "market_inputs":{"flagged_symbols","returned_symbols","unpriced_symbols"},
    "enforcement_event_windows":{"assessed_threshold","event_month_offset","events_in_stratum",
                                 "event_observations","mean_event_excess_pct"},
    "t5_filings_only":{"filing_table","coverage_reason","coverage_detail","issuers","item_1_03_issuers",
                       "altman_covered","score_fifth","config_sha256","status"},
    "placebo":set("""draws estimated_draws seed mean_alpha_pct sd_alpha_pct median_alpha_pct
         percentile_2_5_pct percentile_97_5_pct""".split()),
}


def json_bytes(value):
    return (json.dumps(value,default=str,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()


def summary_bytes(name,rows,provenance):
    allowed=COLUMNS[name]|FLAGS|DATES
    keys=set().union(*(r.keys() for r in rows))
    if keys-allowed:
        raise ValueError("Private or unexpected aggregate column")
    for r in rows:
        if any(isinstance(v,str) and re.fullmatch(r"[0-9]{10}",v) for v in r.values()):
            raise ValueError("Issuer identifier in aggregate output")
        if any(isinstance(v,(list,dict,tuple,set)) for v in r.values()):
            raise ValueError("Non-scalar cell in aggregate output")
    keys |= {"data_mode","ff5_last_modified","momentum_last_modified"}
    if name in ("headline","secondary","robustness"):
        keys |= FIT - {"identity_policy","eligible_M3_formations"}
    stream=io.StringIO(newline="")
    writer=csv.DictWriter(stream,["data_mode",*sorted(keys-{"data_mode"})],lineterminator="\n",restval="NULL")
    writer.writeheader()
    for row in rows:
        stamped={**row,"data_mode":"real","ff5_last_modified":provenance["ff5_last_modified"],
                 "momentum_last_modified":provenance["momentum_last_modified"]}
        writer.writerow({key:"NULL" if value is None else value for key,value in stamped.items()})
    return stream.getvalue().encode()


def encode_private(series):
    return json_bytes({name:({k:{str(d):v for d,v in s.items()} for k,s in obj.items()}
                            if name=="headline" else {str(d):v for d,v in obj.items()})
                       for name,obj in series.items()})


def decode_private(raw):
    state=json.loads(raw)
    result={}
    if "headline" in state:
        result["headline"]={k:{date.fromisoformat(d):v for d,v in series.items()}
                            for k,series in state["headline"].items()}
    if "no_fill_U" in state:
        result["no_fill_U"]={date.fromisoformat(d):v for d,v in state["no_fill_U"].items()}
    return result


def tooling_hash(root):
    paths=sorted((root/"src/pollution_screener").rglob("*.py"))
    paths.extend((root/"requirements.txt",))
    return digest("\n".join(f"{p.relative_to(root)}:{digest(p.read_bytes())}" for p in paths).encode())


def verify_files(manifest,output,state_dir):
    for stage in manifest["complete"]:
        for name,expected in manifest["hashes"][str(stage)].items():
            if digest((output / name).read_bytes())!=expected:
                raise ValueError("Completed public stage hash mismatch")
        if digest((state_dir/f"private_{stage}.json").read_bytes())!=manifest["private_hashes"][str(stage)]:
            raise ValueError("Completed private stage hash mismatch")


def commit_stage(root,output,files,stage):
    paths=[str((output/name).relative_to(root)) for name in files]
    paths.extend([str((output/"run_manifest.json").relative_to(root)),"docs/build/review_bundle_4c.md"])
    for command in (["add","--",*paths],["commit","-m",f"A2 checkpoint {stage} of the locked analysis","--",*paths]):
        subprocess.run(["git","-C",str(root),*command],check=True,capture_output=True)


def run_checkpoints(root,database,output,*,resume=False,stop_after=5,commit=False):
    root=Path(root).resolve()
    lock,amendment,tags=assert_amended(root)
    output=Path(output).resolve()
    if output!=root/"outputs/analysis_4c":
        raise ValueError("Frozen aggregate output path is outputs/analysis_4c")
    state_dir=root/"data/build/analysis_4c_checkpoint"
    state_dir.mkdir(parents=True,exist_ok=True,mode=0o700)
    state_path=state_dir/"run.json"
    report_path=root/"docs/build/review_bundle_4c.md"
    if state_path.exists() != resume:
        raise ValueError("Use --resume only for an existing locked checkpoint")
    if not resume and any(output.glob("*")):
        raise ValueError("Refusing to overwrite an existing aggregate run")
    code=tooling_hash(root)
    if resume:
        manifest=json.loads(state_path.read_bytes())
        verify_files(manifest,output,state_dir)
        if manifest["tooling_sha256"]!=code or manifest["tags"]!=tags or manifest["stage_in_progress"] is not None:
            raise ValueError("Checkpoint provenance changed or prior stage failed")
        if len(manifest["complete"])==4:
            return
    else:
        manifest={"tags":tags,"tooling_sha256":code,"inputs":{},"complete":[],"hashes":{},"private_hashes":{},
                  "stage_in_progress":None,"started_utc":datetime.now(timezone.utc).isoformat(),
                  "started_pacific":datetime.now(ZoneInfo("America/Los_Angeles")).isoformat()}
        proof=state_dir.parent/"analysis_4c_validation.json"
        if proof.exists():
            manifest["validation"]=json.loads(proof.read_bytes())
        atomic_write(state_path,json_bytes(manifest))
        atomic_write(report_path,render_review(manifest,output,lock))
    inputs=load_locked_inputs(root,database,amendment)
    if resume and manifest["inputs"]!=inputs.provenance:
        raise ValueError("Frozen analysis inputs changed")
    manifest["inputs"]=inputs.provenance
    private=decode_private((state_dir/f"private_{manifest['complete'][-1]}.json").read_bytes()) if manifest["complete"] else {}
    for stage,(action,names) in STAGES.items():
        if stage in manifest["complete"] or stage>stop_after:
            continue
        assert_amended(root)
        if tooling_hash(root)!=code:
            raise ValueError("Result-affecting code changed during analysis")
        manifest["stage_in_progress"]=stage
        atomic_write(state_path,json_bytes(manifest))
        tables=action(inputs,lock,private)
        if set(tables)!=set(names):
            raise ValueError("Stage tables differ from preregistered list")
        hashes={}
        for name in names:
            raw=summary_bytes(name,tables[name],inputs.provenance)
            filename=name+".csv"
            atomic_write(output / filename,raw)
            hashes[filename]=digest(raw)
        stored=encode_private(private)
        atomic_write(state_dir/f"private_{stage}.json",stored)
        manifest["private_hashes"][str(stage)]=digest(stored)
        manifest["hashes"][str(stage)]=hashes
        manifest["complete"].append(stage)
        manifest["stage_in_progress"]=None
        manifest["updated_utc"]=datetime.now(timezone.utc).isoformat()
        atomic_write(state_path,json_bytes(manifest))
        public={k:v for k,v in manifest.items() if k!="private_hashes"}
        atomic_write(output/"run_manifest.json",json_bytes(public))
        atomic_write(report_path,render_review(manifest,output,lock))
        if commit:
            commit_stage(root,output,hashes,stage)
        print(f"Stage {stage} checkpoint written",flush=True)
