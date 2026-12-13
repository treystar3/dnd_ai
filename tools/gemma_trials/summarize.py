# Changes
# 2026-12-12 19:16 -0800 | codex | Summarize pod measurements by real job, input and scoring denominator without retaining player text.
# 2026-12-12 19:17 -0800 | codex | Read the sealed blind panel score from its private results folder.
# 2026-12-12 19:18 -0800 | codex | Count visible-channel thought delimiters in the fixed game's completions using the same expression as the reader bench.
# 2026-12-12 19:27 -0800 | codex | Separate stray thought delimiters and show paired adapter meaning gains and losses by original case ID.
# 2026-12-12 20:12 -0800 | codex | Compare only matching frozen request hashes when counting streamed and whole narration text parity.
# 2026-12-12 20:45 -0800 | codex | Count the observed two-best legal token gap separately from a fully supported margin for the sampled read.
# 2026-12-12 21:45 -0800 | codex | Count completed reference replies in the original receipt format which recorded their content hash and finish reason.
# 2026-12-12 23:45 -0800 | codex | Match browser paint bounds by input and distinguish cancelled background calls from a failed narration transport.
# 2026-12-13 02:01 -0800 | codex | Preserve the first reader request's cached tokens and matched cold-start template receipts.
"""Derive publication counters from original pod receipts. Run on the measurement pod."""
from collections import Counter, defaultdict
import csv
import json
from pathlib import Path
import re
import statistics
import sys

ROOT = Path("/opt/meravia-trials")
RES = ROOT / "results"


def load(path):
    return json.loads(path.read_bytes())


def rows(path):
    return [json.loads(line) for line in path.read_bytes().splitlines() if line.strip()]


def median(seq):
    seq = [value for value in seq if isinstance(value, (int, float))]
    return round(statistics.median(seq), 4) if seq else None


def ratio(num, denom):
    return round(num/denom, 6) if denom else None


def counters(items):
    def has_response(row):
        if row.get("error"):
            return False
        if "status" in row:
            return row["status"] == 200
        return bool(row.get("completion_sha") and row.get("finish"))

    result = {"n": len(items), "good": sum(has_response(x) for x in items),
              "layout_changed":sum(bool(x.get("layout_changed")) for x in items),
              "median_wall_ms":median(x.get("wall_ms") for x in items)}
    def pairs(k,l):
        return [(r[k],r[l]) for r in items if isinstance(r.get(k), (float,int)) and isinstance(r.get(l),(float,int))]
    staged = pairs("cache_n","prompt_n")
    drafted = pairs("draft_n_accepted","draft_n")
    written = pairs("predicted_n","predicted_ms")
    for k,a,b in (("cache",staged,"fresh"),("accepted",drafted,"draft"),("out_tokens",written,"out_ms")):
        result[k]=round(sum(t[0] for t in a),4)
        result[b]=round(sum(t[1] for t in a),4)
        result[k+"_rows"]=len(a)
    result["reuse"]=ratio(result["cache"],result["cache"]+result["fresh"])
    result["acceptance"]=ratio(result["accepted"],result["draft"])
    result["tps"]=ratio(result["out_tokens"]*1000,result["out_ms"])
    return result


def fixed(directory):
    manifest = load(directory/"bench.json")
    data = rows(directory/"jobs.jsonl")
    import importlib.util
    spec = importlib.util.spec_from_file_location("reader_measure", ROOT/"inputs/reader_measure.py")
    reader_tool = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(reader_tool)
    tasks = defaultdict(list)
    for item in data:
        tasks[item["task"]].append(item)
    turns = {row["i"]:0.0 for row in rows(ROOT/"game/data/replay/sessions/stub_short/inputs.jsonl")
             if row["main"] and row["text"].lower()!="quit"}
    for item in data:
        if item["input"] in turns:
            turns[item["input"]] += item.get("wall_ms",0)
    return {"complete":manifest["complete"],"total":counters(data),"n_decisions":len(turns),
            "marker_replies":sum(bool(reader_tool.MARKER.search(r.get("completion") or "")) for r in data),
            "thought_marker_replies":sum(bool(reader_tool.THOUGHT_MARKER.search(r.get("completion") or "")) for r in data),
            "median_input_http_ms":median(turns.values()),"input_http_ms":turns,
            "by_task":{k:counters(v) for k,v in sorted(tasks.items())}}


def browser(directory):
    summary = load(directory/"visible-summary.json")
    data = rows(directory/"visible.jsonl")
    http = rows(directory/"live-jobs.jsonl")
    differentials={}
    for name in ("first_accepted_text","first_story","first_accepted_narration"):
        eligible=[r[name] for r in data if r.get(name)]
        differentials[name]={"n":len(eligible),"p50_lower_ms":median(r["paint_lower_ms"] for r in eligible),
                             "p50_upper_ms":median(r["paint_upper_ms"] for r in eligible)}
    private=[r for r in http if r.get("first_private_word_ms") is not None]
    errors=[r for r in http if r.get("error")]
    background_cancelled=sum(r.get("lane")=="background" and "cancelled" in str(r["error"]).lower() for r in errors)
    stopped = summary.get("stopped") or {}
    return {"complete":summary["complete"],"rows":summary["rows"],"planned":summary["planned_rows"],
            "stop":stopped.get("reason"),"stop_input":stopped.get("input"),
            "errors":len(summary["engine_errors"]),
            "next_prompt_n":sum(isinstance(r.get("next_prompt_after_ms"),(int,float)) for r in data),
            "next_prompt_ms":median(r.get("next_prompt_after_ms") for r in data),
            "paint":differentials,"match":dict(Counter((r.get("narration_match") or {}).get("status") for r in data)),
            "private_n":len(private),"private_median_ms":median(r["first_private_word_ms"] for r in private),
            "http_status":dict(Counter(r.get("status") for r in http)), "http_errors":len(errors),
            "background_cancellations":background_cancelled,"other_transport_errors":len(errors)-background_cancelled}


def paired_paint(left, right):
    arms=[{r["input"]:r for r in rows(p)} for p in (left,right)]
    output={}
    for field in ("first_accepted_text","first_accepted_narration"):
        deltas=[]
        for i in sorted(arms[0].keys() & arms[1].keys()):
            a,b=(arm[i].get(field) for arm in arms)
            if a and b:
                # Each difference lies between the earliest changed paint minus latest reference paint and the opposite bound.
                deltas.append((b["paint_lower_ms"]-a["paint_upper_ms"],b["paint_upper_ms"]-a["paint_lower_ms"]))
        output[field]={"n":len(deltas),"lower_delta_ms":median(x for x,_ in deltas),
                       "upper_delta_ms":median(y for _,y in deltas),
                       "faster":sum(y<0 for _,y in deltas),"slower":sum(x>0 for x,_ in deltas)}
    return output


def reader(path):
    s=load(path)
    data=rows(path.with_name(path.name.replace(".summary.json",".rows.jsonl")))
    result={}
    for name,rs in (("all",data),("long",[r for r in data if r["long"]])):
        stats=s["evaluated" if name=="all" else "long"]
        usable=[r for r in rs if r["finish"]=="stop" and r["valid"]]
        times=counters([{**r,"status":200} for r in rs])
        result[name]={"n":len(rs),"unique":len({r["id"] for r in rs}),"usable":len(usable),
                      "first_cached":rs[0].get("cached_tokens") if rs else None,
                      "first_fresh":rs[0].get("prompt_n") if rs else None,
                      "usable_core":sum(r["scores"]["raw"]["before"]["core"] for r in usable),
                      "scores":stats["scores"],"finish":dict(Counter(r["finish"] for r in rs)),
                      "markers":stats["marker_lines"],"marker_tokens":stats["marker_count"],
                      "thought_marker_replies":sum(r.get("thought_marker_count",0)>0 for r in rs)
                                              if all("thought_marker_count" in r or not r["marker_count"] for r in rs) else None,
                      "reasoning":stats["lines_with_reasoning"],"over_budget":stats["reasoning_cap_exceeded"],
                      "wall_p50_ms":median(r["wall_ms"] for r in rs),"wall_sum_ms":round(sum(r["wall_ms"] for r in rs),2),
                      "tps":times["tps"],"tokens":times["out_tokens"],"out_ms":times["out_ms"]}
        if "kind_probabilities" in stats:
            info=stats["kind_probabilities"]
            result[name]["confidence"]={k:v for k,v in info.items() if k not in ("first_measured_decision","raw_owner_grade_by_gap")}
            result[name]["confidence"]["bins"]=info["raw_owner_grade_by_gap"]["before"]
            import importlib.util
            spec=importlib.util.spec_from_file_location("gemma_confidence", ROOT/"inputs/reader/scorer/gemma_confidence.py")
            tool=importlib.util.module_from_spec(spec)
            spec.loader.exec_module(tool)
            result[name]["confidence"]["top_two_bins"]=tool.bin_counts([
                {"gap":r["kind_confidence"]["top_two_token_gap"],
                 "kinds_right":r["scores"]["raw"]["before"]["kinds"],
                 "meaning_right":r["scores"]["raw"]["before"]["core"]} for r in rs
            ])
    return result


def november(d):
    data=[load(path) for path in sorted((d/"raw").glob("*.json"))]
    groups=defaultdict(list)
    for r in data:
        groups[r["task"]].append(r)
    return {k:{"total":len(rs),"spoken":sum(bool(r["speech"]) for r in rs),
               "changed":sum(r["submitted_messages_sha256"]!=r["original_messages_sha256"] for r in rs),
               "facts_per_request":dict(Counter(len(r.get("facts") or []) for r in rs))}
            for k,rs in groups.items()}


def run():
    out={"stacks":{},"reader":{},"cap":{},"adapter_pairs":{},"fixed_parity":{},"paired_paint":{}}
    for d in sorted(RES.iterdir()):
        if d.is_file() and d.name.endswith(".summary.json") and "__" in d.name:
            out["reader"][d.name.removesuffix(".summary.json")]=reader(d)
        if d.is_file() and d.name.endswith(".probe.json"):
            out["cap"][d.name]=load(d)["cap_probe"]
        if not d.is_dir() or not (d/"launch.json").exists():
            continue
        launch=load(d/"launch.json")
        rec=out["stacks"][d.name]={k:launch.get(k) for k in ("file","slots","ctx_per_slot","ahead","adapter","embed_on_cpu",
                                            "offload_log","build","binary_sha256","template_sha256","ggml_source_rev")}
        rec["adapters"]=[{"id":a.get("id"),"scale":a.get("scale"),"file":Path(a.get("path","")).name} for a in launch["adapters"]]
        rec["resident_mib"]=int(re.findall(r"(\d+) MiB",launch["gpu"])[1])
        with (d/"vram.csv").open() as f:
            samples=[]
            for row in csv.reader(f):
                if len(row)>=3 and row[1].strip().isdigit():
                    samples.append(int(row[1]))
        rec["peak_mib"]=max(samples,default=None)
        if (d/"fixed/bench.json").is_file():
            rec["fixed"]=fixed(d/"fixed")
        if (d/"browser/visible-summary.json").is_file():
            rec["browser"]=browser(d/"browser")
        if (d/"parity/visible-parity.json").is_file():
            parity=load(d/"parity/visible-parity.json")
            rec["parity"]={k:parity[k] for k in ("passed","paired_inputs","coverage","paired_final_text_differences","not_completed","reopened_state_matches")}
        if (d/"november/manifest.json").exists():
            rec["november"]=november(d/"november")
        if (d/"cold-receipt.json").exists():
            rec["cold_reader"]=load(d/"cold-receipt.json")
    for f in (RES/"blind").glob("*/private/scores.json"):
        out["judges"]=load(f)
    for rep in (1,2):
        paints=[RES/(f"{tag}-r{rep}")/"browser/visible.jsonl" for tag in ("base-ui","stream-ui")]
        if all(p.is_file() and p.with_name("visible-summary.json").is_file() for p in paints):
            out["paired_paint"][str(rep)]=paired_paint(*paints)
        files=[RES/(f"equal-input-{mode}-r{rep}")/"narration/narration.json" for mode in ("whole","buffered-sse")]
        if not all(f.is_file() for f in files):
            continue
        samples=[{r["call"]:r for r in load(f)["rows"]} for f in files]
        if samples[0].keys()!=samples[1].keys():
            continue
        pairs=[(a,samples[1][i]) for i,a in samples[0].items()]
        if any(a["common_request_sha256"]!=b["common_request_sha256"] for a,b in pairs):
            raise RuntimeError("Streaming calibration requests differ")
        usable=[(a,b) for a,b in pairs if a.get("finish")==b.get("finish")=="stop"]
        out["fixed_parity"][str(rep)]={"requests":len(pairs),"usable":len(usable),
              "equal_text":sum(a["text_sha256"]==b["text_sha256"] for a,b in usable),
              "equal_raw":sum(a["raw_sha256"]==b["raw_sha256"] for a,b in usable),
              "different_calls":[a["call"] for a,b in usable if a["text_sha256"]!=b["text_sha256"]]}
    ctrl=RES/"zero-controls-parity/visible-parity.json"
    if ctrl.is_file():
        g=load(ctrl)
        out["baseline_zero_controls"]={k:g[k] for k in ("passed","paired_inputs","coverage","paired_final_text_differences","reopened_state_matches")}
    for tag in out["reader"]:
        for on,off in (("__main-p__","__main-off__"),("__t2-on__","__t2-off__")):
            control=tag.replace(on,off)
            if control==tag or control not in out["reader"]:
                continue
            sample=[{r["id"]:r for r in rows(RES/(name+".rows.jsonl"))} for name in (control,tag)]
            if sample[0].keys()!=sample[1].keys():
                raise RuntimeError("Adapter controls do not have identical case coverage")
            pairs=[(x,sample[1][i]) for i,x in sample[0].items()]
            out["adapter_pairs"][tag]={}
            for subset in ("all","long"):
                selected=[(bool(x["scores"]["raw"]["before"]["core"]),bool(y["scores"]["raw"]["before"]["core"])) for x,y in pairs if subset=="all" or x["long"]]
                out["adapter_pairs"][tag][subset]={"n":len(selected),"gained":selected.count((False,True)),"lost":selected.count((True,False))}
    return out


if __name__=="__main__":
    target=Path(sys.argv[1]) if len(sys.argv)>1 else RES/"aggregates.json"
    target.write_text(json.dumps(run(),indent=2)+"\n")
