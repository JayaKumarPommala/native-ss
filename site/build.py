"""Build the research dashboard from committed benchmark evidence, standard library only."""
import argparse
from html import escape
from html.parser import HTMLParser
import json
from pathlib import Path
import shutil
import statistics
from accuracy import build_accuracy
ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/"site"
BRANCH="https://github.com/JayaKumarPommala/native-ss/tree/feature/native-ss-engine-optimization"

def load(path):return json.loads((ROOT/path).read_text())
def sec(n):return n/1e9
def fmt(n):return f"{n:,.2f}"
def bar(label,value,maximum,unit,cls):
    return f'<div class="bar-row"><span>{escape(label)}</span><div class="track" aria-hidden="true"><div class="bar {cls}" style="width:{100*value/maximum:.3f}%"></div></div><span class="value">{fmt(value)} {unit}</span></div>'
def table(head,rows):
    return '<table><thead><tr>'+''.join(f'<th scope="col">{escape(x)}</th>' for x in head)+'</tr></thead><tbody>'+''.join('<tr>'+''.join(f'<{"th scope=\"row\"" if j==0 else "td"}>{escape(str(x))}</{"th" if j==0 else "td"}>' for j,x in enumerate(row))+'</tr>' for row in rows)+'</tbody></table>'
def build(out):
    full=load("benchmarks/opt04/full_engine.json")
    archives=load("benchmarks/opt04/archive_comparison.json")
    recovered=load("benchmarks/opt04/recovered_benchmark.json")
    recovered_valid=load("benchmarks/opt04/recovered_regression.json")
    profile_rows=[[label, f"{1000*recovered['workloads'][key]['median_seconds']['end_to_end_seconds']:.3f}"] for key,label in [("all_38_procedures","38 source operators"),("icre_7168_states","ICRE · 7,168 states"),("unve_5120_states","R94 · 5,120 states")]]
    tele=load("benchmarks/opt03/telemetry_compare.json")
    base,prev,now=(full["median_seconds"][x] for x in ("baseline","opt03","opt04"))
    result=full["result"]; hashes=full["parity"]
    def median(mode,path):
        values=[]
        for row in tele["trials"][mode]:
            x=row["analysis"]
            for k in path:x=x.get(k,0) if isinstance(x,dict) else 0
            values.append(x)
        return statistics.median(values)
    def ipc(m):return median(m,["ipc","worker/pickle_dumps/_ResultItem","bytes"])
    old,new=ipc("legacy"),ipc("sharded")
    def stage(m,k):return sec(median(m,["parent","stages_ns",k]))
    def worker(m,k):return sec(median(m,["worker_totals","stages_ns",k]))
    reduction=100*(1-new/old)
    comparisons="".join(bar(l,v,base,"s",k) for l,v,k in [("Baseline",base,"baseline"),("OPT-03",prev,"opt02"),("OPT-04",now,"opt03")])
    ipcbar=bar("Legacy",old/1e6,old/1e6,"MB","legacy")+bar("Sharded",new/1e6,old/1e6,"MB","sharded")
    trialrows=[[f"Round {i+1}",*(f"{full['runs'][v][i]['seconds']:.3f}" for v in ("baseline","opt03","opt04"))] for i in range(len(full["runs"]["baseline"]))]
    stage_rows=[[label,f"{stage('legacy',key):.3f}",f"{stage('sharded',other):.3f}"] for label,key,other in [
        ("Parent JSON encoding","witness_json_encode","witness_json_encode"),
        ("Parent gzip writes","gzip_text_write","gzip_text_write"),
        ("Result wait","ordered_result_wait","ordered_result_wait"),
        ("Group merge","group_aggregation","manifest_merge"),
        ("Shard copy","ordered_shard_copy","ordered_shard_copy")]]
    worker_rows=[[k.replace("worker_","").replace("_"," ").capitalize(),f"{worker('sharded',k):.3f}"] for k in ("worker_witness_json_encode","worker_gzip_write","worker_group_aggregation","worker_gzip_finalize")]
    baseline_kernel=load("benchmarks/opt04/regression/timing_baseline.json")["results"]
    optimized_kernel=load("benchmarks/opt04/regression/timing_optimized.json")["results"]
    inverse_cli=load("benchmarks/opt04/regression/inverse_cli.json")["results"]
    kernel_rows=[[label,fmt(baseline_kernel[k]["median_ms"]),fmt(optimized_kernel[k]["median_ms"])] for k,label in [("moon_100k","Moon · 100k"),("navagraha_100k","Navagraha · 100k"),("scalar_moon_1k","Scalar Moon · 1k"),("inverse_1527y_full_rejection","Inverse rejection"),("inverse_1527y_positive","Inverse positive")]]
    cli_rows=[[label,f"{inverse_cli[k]['median_seconds']['baseline']:.3f}",f"{inverse_cli[k]['median_seconds']['optimized']:.3f}"] for k,label in [("rejection","Rejected request"),("positive","Feasible request")]]
    paths={
      "full_engine.json":"benchmarks/opt04/full_engine.json",
      "opt03_full_engine.json":"benchmarks/opt03/full_engine.json",
      "source_report.md":"OPT04_SS_SOURCE_INTEGRATION_REPORT.md",
      "source_manifest.json":"benchmarks/opt04/source_manifest.json",
      "archive_comparison.json":"benchmarks/opt04/archive_comparison.json",
      "profile_comparison.json":"benchmarks/opt04/profile_comparison.json",
      "recovered_regression.json":"benchmarks/opt04/recovered_regression.json",
      "recovered_benchmark.json":"benchmarks/opt04/recovered_benchmark.json",
      "telemetry_compare.json":"benchmarks/opt03/telemetry_compare.json",
      "optimization_report.md":"OPT03_ENGINE_OPTIMIZATION_REPORT.md",
      "validation.log":"benchmarks/opt04/regression/validation.log",
      "forward_baseline.json":"benchmarks/opt04/regression/timing_baseline.json",
      "forward_optimized.json":"benchmarks/opt04/regression/timing_optimized.json",
      "inverse_cli.json":"benchmarks/opt04/regression/inverse_cli.json",
      "opt02_full_engine.json":"benchmarks/opt02/full_engine.json",
      "prior_telemetry.json":"benchmarks/telemetry/summary.json",
    }
    out.mkdir(parents=True,exist_ok=True);(out/"data").mkdir(exist_ok=True)
    for name,p in paths.items():shutil.copyfile(ROOT/p,out/"data"/name)
    shutil.copyfile(SOURCE/"style.css",out/"style.css")
    (out/".nojekyll").write_text("")
    downloads="".join(f'<div class="download"><a href="data/{n}">{escape(label)}</a><small>{escape(desc)}</small></div>' for n,label,desc in [
      ("full_engine.json","OPT-04 full engine benchmark","All fresh-process trials, environment and exact hashes"),
      ("source_report.md","OPT-04 integration report","Source profile decisions, benchmarks and limitations"),
      ("archive_comparison.json","49-archive comparison ledger","Static source hashes, definitions, overlap and constants"),
      ("source_manifest.json","Recovered source manifest","Exact original archive members and SHA-256"),
      ("profile_comparison.json","Numerical profile comparison","Equal elapsed native-day diagnostics; not observed accuracy"),
      ("recovered_regression.json","Recovered operator regression","Original archive comparisons"),
      ("recovered_benchmark.json","Recovered profile benchmark","In-process and cold CLI measurements"),
      ("opt03_full_engine.json","Archived OPT-03 benchmark","Earlier full-engine trials"),
      ("telemetry_compare.json","Instrumentation comparison","Paired legacy vs sharded stage timings, worker and IPC metrics"),
      ("optimization_report.md","Optimization report","Design, results, reproducibility and remaining bottlenecks"),
      ("validation.log","Regression log","Numerical and output checks; before/after measurements"),
      ("forward_baseline.json","Baseline kernel timings","Raw forward and inverse samples"),
      ("forward_optimized.json","Optimized kernel timings","Raw forward and inverse samples"),
      ("inverse_cli.json","Inverse CLI benchmark","Fresh-process requests and response parity"),
      ("opt02_full_engine.json","Archived OPT-02 benchmark","Earlier optimization results"),
      ("prior_telemetry.json","Archived bottleneck profile","Pre-OPT-03 instrumentation")])
    content=f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Native Sūrya Siddhānta · Engine optimization</title><link rel="stylesheet" href="style.css"></head><body>
<header><div class="wrap"><nav aria-label="Site navigation"><strong>Native SS / Research engine</strong><div><a href="#benchmark">Benchmarks</a><a href="#sources">Source profiles</a><a href="#ipc">Bottlenecks</a><a href="#validation">Validation</a><a href="#evidence">Evidence</a><a href="{BRANCH}">Source ↗</a></div></nav>
<div class="hero"><div class="eyebrow">OPT-04 · December 2026</div><h1>Recovered SS profiles.<br>Unchanged baseline.</h1><p>Native Sūrya Siddhānta engine research: two explicit recovered source profiles complement the unchanged V4 solver. Earlier worker-local serialization and compact manifests remain in place.</p></div></div></header>
<main class="wrap"><div class="metrics"><div class="metric"><strong>{now:.3f} s</strong><span>Full engine median</span></div><div class="metric"><strong>{base/now:.2f}×</strong><span>Speedup vs frozen baseline</span></div><div class="metric"><strong>{reduction:.2f}%</strong><span>OPT-03 IPC byte reduction</span></div></div>
<section id="benchmark" class="section"><h2>End-to-end benchmark</h2><p>Fresh Python process through complete bounded trajectory search, final gzip and summary output. Six workers; {len(trialrows)} rotating-order trials per implementation.</p><div class="grid"><div class="panel"><h3>Median elapsed time · lower is better</h3>{comparisons}<p class="footnote">OPT-04 is {100*(1-now/prev):.2f}% lower median elapsed time than OPT-03; this small difference is within timing variability.</p></div><div class="panel"><h3>Individual trials (seconds)</h3>{table(["Trial","Baseline","OPT-03","OPT-04"],trialrows)}<p class="footnote">Build and staging excluded; input sampling, imports, solving, IPC and output included.</p></div></div></section>
<section class="section"><h2>Forward and inverse engine</h2><div class="grid"><div class="panel"><h3>Kernel medians (ms)</h3>{table(["Workload","Baseline","Optimized"],kernel_rows)}<p class="footnote">Seven warm runs after warm-up. The output-path change targets trajectory search; these include prior kernel optimizations.</p></div><div class="panel"><h3>Inverse CLI (seconds)</h3>{table(["Request","Baseline","Optimized"],cli_rows)}<p class="footnote">Three fresh processes each, input JSON through response JSON. Responses byte-identical.</p></div></div></section>
<section id="sources" class="section"><h2>Recovered source implementations</h2><p>{archives["archive_count"]} archive ZIPs, {archives["source_entries"]:,} source entries and {archives["unique_content_hashes"]} unique source hashes. UNVE R94 and ICRE chapter closure execute directly in-process under explicit profiles; different epochs and sine tables cannot replace the V4 model silently.</p><div class="grid"><div class="panel"><h3>Complete source request medians (ms)</h3>{table(["Workload","Median"],profile_rows)}<p class="footnote">In-process calculation and response serialization. Different models and payloads, not an equivalent-speed comparison.</p></div><div class="panel"><h3 class="pass">PASS · archive parity</h3>{table(["Check","Count"],[("Operator fixtures",recovered_valid["operator_cases"]),("State body records",f"{recovered_valid['state_body_records']:,}"),("Original archive comparisons",f"{recovered_valid['independent_original_archive_comparisons']:,}"),("Malformed requests rejected",recovered_valid["invalid_request_cases"])])}<p class="footnote">Static comparison of every recovered archive, numerical revalidation of the promoted modules only.</p></div></div></section>
<section id="ipc" class="section"><h2>Serialization and IPC</h2><p>Encoding and gzip move from a serial parent loop to the six workers. The parent copies complete gzip members and merges only compact group summaries in deterministic task order.</p>
<div class="pipeline" aria-label="Optimized output pipeline"><div class="step"><b>Native solver</b><small>Existing validated witnesses</small></div><span class="arrow" aria-hidden="true">→</span><div class="step"><b>Worker output</b><small>JSONL + gzip + group extrema</small></div><span class="arrow" aria-hidden="true">→</span><div class="step"><b>Compact manifest</b><small>Count, representative, size</small></div><span class="arrow" aria-hidden="true">→</span><div class="step"><b>Ordered merge</b><small>Compressed stream + summary</small></div></div>
<div class="grid"><div class="panel"><h3>Result pickle payload</h3>{ipcbar}<p class="footnote">Decimal MB; worker result pickle bytes, not all pipe traffic. Median of instrumented runs.</p></div><div class="panel"><h3>Parent stage medians (seconds)</h3>{table(["Stage","Legacy","Sharded"],stage_rows)}<p class="footnote">Exclusive parent wall stages. Diagnostic timings include instrumentation.</p></div><div class="panel"><h3>Remaining worker output work</h3>{table(["Stage","Total s"],worker_rows)}<p class="footnote">Cumulative across six workers; these times overlap and are not serial elapsed time.</p></div><div class="panel"><h3>Diagnostic run elapsed</h3>{bar("Legacy",tele["median_seconds"]["legacy"],max(tele["median_seconds"].values()),"s","legacy")}{bar("Sharded",tele["median_seconds"]["sharded"],max(tele["median_seconds"].values()),"s","sharded")}<p class="footnote">Logging enabled for both modes. JSON and gzip are still required at the destination; only the large per-witness IPC path is removed.</p></div></div></section>
<section id="validation" class="section"><h2>Exact output validation</h2><div class="grid"><div class="panel"><h3 class="pass">PASS · byte-for-byte content parity</h3>{table(["Invariant","Value"],[("Independent draws",f"{result['independent_seeds']:,}"),("Tasks",result["tasks"]),("Witnesses",f"{result['witness_count']:,}"),("Groups",result["group_count"]),("DBM solver closures",f"{result['counts']['DBM_calls']:,}")])}</div><div class="panel"><h3>SHA-256</h3><p class="sub">Result JSON</p><code class="hash">{hashes["result_sha256"]}</code><p class="sub">Decompressed witness JSONL</p><code class="hash">{hashes["witness_jsonl_sha256"]}</code><p class="footnote">The gzip container is multi-member; raw compressed bytes differ. Legacy single-member mode remains available.</p></div></div><p class="footnote">Bounded search, not an exhaustive Mahāyuga scan. No constants, constraints or baseline data changed. Benchmark environment: {escape(full['platform'])}, Python {escape(full['python'])}, NumPy {escape(full['numpy'])}, SciPy {escape(full['scipy'])}.</p></section>
<section id="evidence" class="section"><h2>Research evidence</h2><div class="panel">{downloads}<div class="download"><a href="{BRANCH}/benchmarks/opt04">Full benchmark directory</a><small>Raw logs and all regression outputs on the dedicated branch</small></div></div></section>
</main><footer><div class="wrap">Planetory Software · Native SS · <a href="{BRANCH}">Dedicated optimization branch</a></div></footer></body></html>"""
    accuracy=build_accuracy(out)
    content=content.replace('<a href="#benchmark">Benchmarks</a>', '<a href="#accuracy">Source ledger</a><a href="#benchmark">Benchmarks</a>').replace('<section id="benchmark"', accuracy+'<section id="benchmark"',1)
    (out/"index.html").write_text(content,encoding="utf-8")
    class Links(HTMLParser):
        def handle_starttag(self,tag,attrs):
            for key,value in attrs:
                if key in ("href","src") and value and not value.startswith(("https:","#")):
                    assert (out/value.split("#",1)[0]).is_file(),value
    Links().feed(content)
    for reader in out.glob("ss-chapter-*.html"):Links().feed(reader.read_text(encoding="utf-8"))
    print(f"Built {out}; all local links verified; benchmark parity SHA-256: {hashes['result_sha256']}")

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",type=Path,required=True)
    build(p.parse_args().output)
