from src.replay import replay


def test_boundary_replay():
    report = replay()
    assert report["cases"] == 13
    assert report["historical_cases"] == 11
    # Seven counterexamples deviated at the snapshot; they trace to five defects (see the paper, Table 2).
    assert report["historical_disagreements"] == 7
    assert report["current_disagreements"] == 0, report["results"]
