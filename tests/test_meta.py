"""Meta-Lens suggestion tests.

Guard the anti self-default behavior: history-based suggestions must not converge on
the constraints they already favor (recency penalty, exploration slot, no score from
unrelated sessions), and open constraint slots must be seeded from outside the model.

Run standalone:   python tests/test_meta.py
Run with pytest:  pytest tests/test_meta.py
"""

import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

import meta.analytics as analytics  # noqa: E402
from constraints.composer import load_library, suggest_constraints  # noqa: E402
from constraints.seeds import DOMAINS, PERSPECTIVES, PO_METHODS, roll  # noqa: E402


def _with_sessions(sessions, fn):
    """Run fn with SESSIONS_DIR pointed at a temp dir holding the given sessions (oldest first)."""
    original = analytics.SESSIONS_DIR
    with tempfile.TemporaryDirectory() as tmp:
        for i, s in enumerate(sessions):
            # Filenames sort by date: later index = newer session
            (Path(tmp) / f"lens-{i:06d}.json").write_text(json.dumps(s), encoding="utf-8")
        analytics.SESSIONS_DIR = Path(tmp)
        try:
            return fn()
        finally:
            analytics.SESSIONS_DIR = original


def _session(topic, constraints, useful=True):
    return {"topic": topic, "constraints_used": constraints, "efficacy": {"useful": useful}}


def test_unrelated_sessions_score_nothing():
    """Frequency of use alone must not rank a constraint: unrelated topics contribute zero."""
    sessions = [_session("pricing strategy for bakery chain", ["inversion"]) for _ in range(20)]
    result = _with_sessions(sessions, lambda: analytics.suggest_from_history("hiring nurses rural hospital"))
    assert result == [], f"unrelated history must yield no data-driven suggestion, got {result}"


def test_recent_use_is_penalized():
    """Two constraints with equal history: the one used in the latest sessions ranks lower."""
    old = [_session("newsletter names for lawyers", ["abductive"]) for _ in range(analytics.RECENT_WINDOW)]
    new = [_session("newsletter names for lawyers", ["inversion"]) for _ in range(analytics.RECENT_WINDOW)]
    result = _with_sessions(
        old + new,
        lambda: analytics.suggest_from_history("newsletter names for lawyers", max_suggestions=3),
    )
    ranked = [s["type"] for s in result if s["_confidence"] != "exploration"]
    assert ranked.index("abductive") < ranked.index("inversion"), f"recently used constraint should rank lower: {ranked}"
    assert "score halved" in next(s["_reason"] for s in result if s["type"] == "inversion")


def test_exploration_slot_is_unused_constraint():
    """The last slot goes to a library constraint absent from the ranked history."""
    sessions = [_session("onboarding flow for banking app", ["inversion", "abductive", "premortem"]) for _ in range(4)]
    result = _with_sessions(sessions, lambda: analytics.suggest_from_history("onboarding flow for banking app", max_suggestions=4))
    explore = [s for s in result if s["_confidence"] == "exploration"]
    assert len(explore) == 1, f"expected one exploration slot, got {result}"
    library_ids = {c["id"] for c in load_library()["constraints"]}
    assert explore[0]["type"] in library_ids
    assert explore[0]["type"] not in {"inversion", "abductive", "premortem"}
    assert len(result) <= 4


def test_seeds_fill_open_slots():
    assert roll("bisociative")["domain_forced"] in DOMAINS
    assert roll("defamiliarize")["perspective"] in PERSPECTIVES
    assert roll("provocation")["po_method"] in PO_METHODS
    assert roll("inversion") == {}


def test_heuristic_suggestions_are_seeded():
    """Creative suggestions carry a drawn domain/perspective, never a stock placeholder."""
    for _ in range(5):
        for s in suggest_constraints("anything", "creative ideas", max_constraints=5):
            if s["type"] == "bisociative":
                assert s["domain_forced"] in DOMAINS
            if s["type"] == "defamiliarize":
                assert s["perspective"] in PERSPECTIVES
                assert "alien anthropologist" not in s["perspective"]


def _run_all():
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_") and callable(v)]
    failures = 0
    for t in tests:
        try:
            t()
            print(f"PASS {t.__name__}")
        except AssertionError as e:
            failures += 1
            print(f"FAIL {t.__name__}: {e}")
    print(f"\n{len(tests) - failures}/{len(tests)} passed")
    return failures


if __name__ == "__main__":
    sys.exit(1 if _run_all() else 0)
