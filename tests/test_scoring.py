"""Does the scorer put every verdict in the right box?"""
from exam.step5_score import score


def row(mistake, verdict):
    return {"checker": "x", "mistake": mistake, "verdict": verdict}


def test_each_verdict_lands_in_the_right_box():
    s = score([row("made_up", "flagged"), row("made_up", "approved"), row("wrong_group", "review"),
               row("", "approved"), row("", "flagged"), row("", "review")])["x"]
    assert (s["caught"], s["missed"], s["wrong_review"]) == (1, 1, 1)
    assert (s["approved"], s["false_alarm"], s["right_review"]) == (1, 1, 1)
    assert s["wrong"] == 3 and s["right"] == 3
