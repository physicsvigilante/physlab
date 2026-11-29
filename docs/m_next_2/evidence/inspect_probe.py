import json
from pathlib import Path

rep = json.loads(Path(".physlab_tmp/m_next_2/neon_probe/work/probe_report.json").read_text(encoding="utf-8"))
for k in ["X4_rev", "F4_base", "R3aProbe", "R3aDiodeTrans"]:
    d = rep[k]
    print("===", k, d["class"], "===")
    print("  errors:", d["errors"])
    df = d["dae_flat"]
    print(f"  bytes={df['bytes']} top={df['top_tags']} eqs={df['n_eqs']} inits={df['n_inits']} algs={df['n_simple_algs']} zcs={df['n_zcs']} whens={df['n_whens']}")
    print("  inits:", df["inits"])
    print("  zcs:", df["zcs"])
    print("  info_when_eqs:", d.get("info_when_eqs"))
    if k.startswith("R3a"):
        print("  eqs:")
        for i, e in df["eqs"]:
            print(f"    {i}: {e}")
        print("  simple_algs:", df["simple_algs"])
    elif k == "X4_rev":
        for i, e in df["eqs"]:
            if "cutoff" in e or "terminate" in e:
                print(f"    EQ {i}: {e}")
        for i, a in df["simple_algs"]:
            if "cutoff" in a or "terminate" in a:
                print(f"    ALG {i}: {a}")
    elif k == "F4_base":
        for i, e in df["eqs"]:
            print(f"    {i}: {e}")

msl = Path(".physlab_tmp/omc_env/roam/.openmodelica/libraries/MSL-4.1.0/Modelica")
print("=== Ideal/ ===", sorted(p.name for p in (msl / "Electrical/Analog/Ideal").glob("*.mo")))
print("=== Basic/ ===", sorted(p.name for p in (msl / "Electrical/Analog/Basic").glob("*.mo")))
print("=== Sources/ ===", sorted(p.name for p in (msl / "Electrical/Analog/Sources").glob("*.mo")))
