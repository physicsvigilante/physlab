"""M-next-1 (e) scratch audit: mine Sol's R2 R-mo authoring session logs (read-only) for
in-session self-check friction: how many physlab check / run_rmo_submission calls each attempt
made, which G-lint rules / refusal codes fired before submission, and recurring causes.
Reads C:/Users/samee/.codex*/sessions/2026/11/2[89] read-only; writes only probe_e/out.
"""
import collections, glob, json, re, sys
from pathlib import Path

ROOTS = [Path(r"C:/Users/samee/.codex/sessions/2026/11/28"), Path(r"C:/Users/samee/.codex_t3_personal/sessions/2026/11/28"),
         Path(r"C:/Users/samee/.codex_t3_personal/sessions/2026/11/29")]
OUT = Path(__file__).resolve().parent / "out"
RULE = re.compile(r'"rule":\s*"([A-Z][A-Za-z0-9\-]+)"')
REF = re.compile(r"\bRF-[A-Z\-]+\b")
MSG = re.compile(r'"message":\s*"([^"]{0,160})')


WT = {}
for bf in glob.glob(str(Path(__file__).resolve().parents[2] / "r2_runs" / "batch_*.json")):
    for row in json.load(open(bf, encoding="utf-8")):
        if row.get("arm") == "R-mo" and row.get("wt"):
            WT[str(Path(row["wt"]).parent).lower()] = f'{row["task_id"]}/{row["phase"]}/r{row["rep"]}/a{row["attempt"]}'


def sessions():
    for root in ROOTS:
        for f in sorted(root.glob("*.jsonl")):
            yield f


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    per, rules, refs, msgs = [], collections.Counter(), collections.Counter(), collections.Counter()
    for f in sessions():
        calls, outs, first_user, cwd = {}, {}, None, None
        for line in open(f, encoding="utf-8"):
            try:
                j = json.loads(line)
            except json.JSONDecodeError:
                continue
            p = j.get("payload") or {}
            t = p.get("type")
            if t == "message" and p.get("role") == "user" and first_user is None:
                txt = " ".join(c.get("text", "") for c in p.get("content", []) if isinstance(c, dict))
                m_cwd = re.search(r"<cwd>([^<]+)</cwd>", txt)
                if m_cwd and cwd is None:
                    cwd = m_cwd[1].strip().lower()
                if "Arm R-mo" in txt:
                    first_user = txt
            elif t in ("custom_tool_call", "function_call"):
                calls[p.get("call_id")] = p.get("input") or p.get("arguments") or ""
            elif t in ("custom_tool_call_output", "function_call_output"):
                o = p.get("output")
                o = o if isinstance(o, str) else json.dumps(o)
                for _ in range(3):
                    o = o.replace(chr(92) + '"', '"').replace(chr(92) * 2, chr(92))
                outs[p.get("call_id")] = o
        if not first_user or "Arm R-mo" not in first_user or "Guarded Direct Modelica" not in first_user:
            continue
        famid = WT.get(cwd or "", "?")
        phase = "rev" if re.search(r"topological revision", first_user) else ("repair" if "repair turn" in first_user else "base")
        att = 2 if "Attempt 2" in first_user else 1
        n_check = n_sim = n_fail = 0
        fired = []
        for cid, inp in calls.items():
            is_check = "physlab.cli check" in inp
            is_sim = "run_rmo_submission" in inp or "physlab.cli simulate" in inp
            if not (is_check or is_sim):
                continue
            n_check += is_check
            n_sim += is_sim
            o = outs.get(cid, "")
            rr = RULE.findall(o) + [x for x in REF.findall(o)]
            failed = ('"ok": false' in o) or ("False RF-" in o) or bool(re.search(r"\bFalse\s+'?RF-", o))
            n_fail += failed
            if failed:
                fired.append(sorted(set(rr)))
                for r in set(RULE.findall(o)):
                    rules[r] += 1
                for r in set(REF.findall(o)):
                    refs[r] += 1
                for m in MSG.findall(o):
                    msgs[re.sub(r"\d+(\.\d+)?", "#", m)[:110]] += 1
        per.append({"file": f.name, "family": famid, "phase": phase, "attempt": att,
                    "checks": n_check, "sims": n_sim, "failed_selfchecks": n_fail, "fired": fired})
    blocks = collections.defaultdict(lambda: [0, 0, 0])
    for r in per:
        b = r["family"][0]
        blocks[b][0] += 1; blocks[b][1] += r["failed_selfchecks"]; blocks[b][2] += r["checks"] + r["sims"]
    summary = {"sessions": len(per),
               "sessions_with_any_failed_selfcheck": sum(1 for r in per if r["failed_selfchecks"]),
               "failed_selfchecks_total": sum(r["failed_selfchecks"] for r in per),
               "selfcheck_calls_total": sum(r["checks"] + r["sims"] for r in per),
               "by_block[sessions,failed,calls]": dict(blocks), "rules": rules.most_common(), "refusals": refs.most_common(),
               "top_messages": msgs.most_common(25)}
    (OUT / "friction.json").write_text(json.dumps({"summary": summary, "per_session": per}, indent=1), encoding="utf-8")
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
