"""Unit tests for the pure helpers (no network, no model)."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import second_reading_handoff as h

VECS = {"postpone": [1, 0], "delay": [0.9, 0.1], "refer": [0, 1], "defer": [0.5, 0.5], "pass": [-0.1, 1]}


def test_cosine():
    assert abs(h.cosine([1, 0], [1, 0]) - 1) < 1e-9
    assert h.cosine([1, 0], [0, 1]) == 0
    assert h.cosine([0, 0], [1, 1]) == 0


def test_residual_drops_sense_a_neighbours_word_and_cue():
    assoc = [("delay", .03), ("refer", .02), ("defer", .5), ("postpone", .1), ("pass", .04), ("zzz", .9)]
    got = [t for t, _, _ in h.residual(assoc, VECS, "postpone", "defer")]
    assert got == ["refer", "pass"]      # delay too close, unknown word skipped


def test_residual_unknown_sense_a_raises():
    try:
        h.residual([], VECS, "nonsense", "defer")
    except KeyError:
        return
    raise AssertionError("expected KeyError")


def test_parse_rank_stops_at_evidence_and_reads_columns():
    text = "A\tC0\t2.1\t0\tform\t1.05\t2\t7.1\nA\tC1\t1.9\t0\tform\t0.6\t2\t7.4\n#evidence\n{}"
    rows = h.parse_rank(text)
    assert [r["remote"] for r in rows] == ["C0", "C1"]
    assert rows[0]["swow_cost"] == 7.1 and rows[1]["swow_hops"] == 2
