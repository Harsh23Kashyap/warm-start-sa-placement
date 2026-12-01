import json
import os
import random
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "src"))
sys.path.insert(0, os.path.join(HERE, "..", "scripts"))
import nmplace as m  # noqa: E402


def test_adder_size():
    types, nets, io = m.ripple_adder(2)
    assert len(types) == 72 and types.count(m.P) == 36
    assert all(len(nets[n]) >= 1 for n in io)


def test_mst_square():
    assert abs(m.mst_length([(0, 0), (1, 0), (1, 1), (0, 1)]) - 3.0) < 1e-9


def test_mapping_types_and_injective():
    types, nets, io = m.ripple_adder(2)
    lay = m.mesh_layout(len(types), 5)
    for mapping in (m.random_mapping(types, lay, random.Random(1)), m.serpentine_mapping(types, nets, io, lay)):
        assert len(set(mapping)) == len(mapping)
        assert all(lay["kind"][ph] == types[t] for t, ph in enumerate(mapping))


def test_incremental_cost_matches_full():
    types, nets, io = m.ripple_adder(1)
    lay = m.mesh_layout(len(types), 3)
    pl = m.Placement(types, nets, io, lay)
    pl.assign(m.random_mapping(types, lay, random.Random(2)))
    m.anneal(pl, 2000, random.Random(3))
    assert abs(pl.total - sum(pl.net_cost(k) for k in pl.nets)) < 1e-6
    assert len(set(pl.where)) == len(pl.where)


def test_deterministic():
    a = m.run_instance(1, 9, 9, 0.1, "warm")
    b = m.run_instance(1, 9, 9, 0.1, "warm")
    assert a["psi_r"] == b["psi_r"]


def test_runner_refuses_existing_dir(tmp_path, monkeypatch):
    import runlib
    monkeypatch.setattr(runlib, "PKG", str(tmp_path))
    (tmp_path / "results" / "x").mkdir(parents=True)
    try:
        runlib.run_grid("results/x", [])
    except SystemExit as e:
        assert "refusing" in str(e)
    else:
        raise AssertionError("runner overwrote an existing run directory")


def test_extension_checks_seal_first(tmp_path):
    import run_extension
    src = open(run_extension.__file__).read()
    assert src.index("check_seal") < src.index("run_grid(RUN_DIR")


def test_analyse_verdicts():
    import run_extension as rx
    rows = []
    for s in rx.COHORT:
        for a, f, v in (("warm", 0.1, 100 + s % 3), ("random", 0.1, 120 + s % 3), ("random", 1.0, 100 + s % 3), ("random", 3.0, 99 + s % 3)):
            rows.append({"layout_seed": s, "start": a, "budget_frac": f, "psi_r": float(v)})
    assert rx.analyse(rows)["verdict"].startswith("(a)")
    assert rx.analyse(rows[:40])["verdict"].startswith("inconclusive")
