from app.benchmarks.capability import grade
from app.benchmarks.capability_tasks import all_tasks
from app.benchmarks.scoring import blended_strength, iq_from, status_from, suggestion_from
from app.schemas import CapabilityTask


def test_iq_calibration():
    assert iq_from(10, 12) == 125.0
    assert iq_from(8, 12) == 100.0
    assert iq_from(6, 12) == 75.0
    assert iq_from(5, 12) == 62.5
    assert iq_from(0, 12) == 0.0
    assert iq_from(0, 0) == 0.0


def test_status():
    assert status_from(125, 100) == "智商夯爆"
    assert status_from(80, 100) == "低迷"
    assert status_from(102, 100) == "稳定"


def test_suggestion_actions():
    assert suggestion_from(140, 20, 90).action == "speed_up"
    assert suggestion_from(40, -20, 30).action == "conserve"
    assert suggestion_from(95, 0, 60).action == "hold"


def test_blended_strength_bounds():
    assert blended_strength(150, 100) == 1.0
    assert blended_strength(0, 0) == 0.0


def _task(gtype, answer, prompt="?"):
    return CapabilityTask(id="t", kind="math", prompt=prompt, grader={"type": gtype, "answer": answer})


def test_grade_numeric():
    assert grade(_task("numeric", 391), "It is 391.")
    assert grade(_task("numeric", 391), "answer: 391")
    assert grade(_task("numeric", 0.9), "0.9 is larger")
    assert not grade(_task("numeric", 391), "I think 390")
    assert grade(_task("numeric", 5), "5 cents")


def test_grade_exact():
    assert grade(_task("exact", "YES"), "YES.")
    assert grade(_task("exact", "float"), "float")
    assert grade(_task("exact", "apple,banana,orange,pear"), "apple, banana, orange, pear")
    assert not grade(_task("exact", "YES"), "NO")


def test_grade_contains_all():
    assert grade(_task("contains_all", ["cat", "dog"]), "a cat and a dog")
    assert not grade(_task("contains_all", ["cat", "dog"]), "only a cat")


def test_every_task_grader_self_consistent():
    """The stored 'answer' should grade as correct for each task."""
    for t in all_tasks():
        ans = t.grader["answer"]
        text = ",".join(map(str, ans)) if isinstance(ans, list) else str(ans)
        assert grade(t, text), f"task {t.id} failed self-check"
