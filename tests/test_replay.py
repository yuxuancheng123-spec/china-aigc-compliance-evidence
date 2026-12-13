from src.replay import replay


def test_boundary_replay():
    report = replay()
    assert report["cases"] == 13
    assert report["historical_cases"] == 11
    assert report["historical_disagreements"] == 5
    assert report["design_changes"] == 2
    assert report["current_disagreements"] == 0, report["results"]
