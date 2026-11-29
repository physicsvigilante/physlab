"""M-next-2 pre-contract scratch probe: which NATIVE OpenModelica 1.27.1 outputs carry
machine-readable mathematics (equations, variables, units, start/fixed, constraints, origins)?
Candidates: dumpXMLDAE (with MathML), getModelInstance (JSON instance tree), instantiateModel
(flat Modelica), buildModel *_info.json / *_init.xml, translateModelFMU modelDescription.xml.
Investigation only; writes under .physlab_tmp/m_next_2/probe_native/work.
"""
import json, re, shutil, sys
from pathlib import Path
REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
from physlab.omc import prepare_omc_env, msl_preamble, run_mos  # noqa: E402

SUB = REPO / ".physlab_tmp/r2_runs/submissions/R-mo"
PACK = REPO / "physlab/pack/PhysLab/package.mo"
WORK = Path(__file__).resolve().parent / "work"
CASES = [("X1_rev", SUB / "X1/rev/rep1/att1/model.mo"), ("F3_rev_att2", SUB / "F3/rev/rep1/att2/model.mo")]


def main():
    env = prepare_omc_env()
    for label, mo in CASES:
        cls = re.search(r"^\s*model\s+(\w+)", mo.read_text(encoding="utf-8"), re.M)[1]
        d = WORK / label
        shutil.rmtree(d, ignore_errors=True)
        s = msl_preamble(env.msl_dir)
        for f in (PACK, mo):
            s += f"loadFile({json.dumps(f.as_posix())}, uses=false);\n"
        s += f'print("__CHECK__=" + checkModel({cls}) + "\\n");\n'
        for lvl in ("flat", "optimiser", "backEnd"):
            s += (f'(b_{lvl}, x_{lvl}) := dumpXMLDAE({cls}, translationLevel="{lvl}", addOriginalAdjacencyMatrix=false, '
                  f'addSolvingInfo=true, addMathMLCode=true, dumpResiduals=false, fileNamePrefix="dae_{lvl}");\n'
                  f'print("__XML_{lvl}__=" + String(b_{lvl}) + " " + x_{lvl} + "\\n"); print(getErrorString());\n')
        s += f'writeFile("instance.json", getModelInstance({cls}, prettyPrint=true));\nprint(getErrorString());\n'
        s += f'writeFile("flat.mo", instantiateModel({cls}));\n'
        s += f'print("__FMU__=" + translateModelFMU({cls}, version="2.0", fmuType="me") + "\\n"); print(getErrorString());\n'
        proc, wall = run_mos(env, s, d, timeout=600)
        (d / "omc_stdout.txt").write_text(proc.stdout + "\n" + proc.stderr, encoding="utf-8")
        print(label, cls, f"{wall:.1f}s")
        print("\n".join(l for l in proc.stdout.splitlines() if l.startswith("__"))[:1500])
        for p in sorted(d.iterdir()):
            if p.is_file():
                print(f"   {p.name}  {p.stat().st_size}")


if __name__ == "__main__":
    main()
