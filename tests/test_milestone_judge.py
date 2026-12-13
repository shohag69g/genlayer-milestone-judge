"""Local logic tests using a minimal genlayer stub.

These verify the deterministic contract logic (submission storage,
validation, verdict/score agreement) without GenLayer Studio.
Run: python3 -m pytest tests/ -q   (or plain python3 tests/test_milestone_judge.py)
"""
import importlib.util
import sys
import types
from pathlib import Path

# --- minimal genlayer stub -------------------------------------------------
genlayer = types.ModuleType("genlayer")


class _Address:
    def __init__(self, value="0x0000000000000000000000000000000000000001"):
        self.as_hex = value


class _UserError(Exception):
    pass


class _Return:
    def __init__(self, calldata):
        self.calldata = calldata


class _VM:
    UserError = _UserError
    Return = _Return

    @staticmethod
    def run_nondet_unsafe(leader_fn, validator_fn):
        result = leader_fn()
        assert validator_fn(_Return(result)), "validator rejected leader result"
        return result


class _Nondet:
    # Tests replace this with a fake judge.
    exec_prompt = staticmethod(lambda prompt, response_format=None: {})


class _Storage:
    @staticmethod
    def copy_to_memory(obj):
        return obj


class _Message:
    sender_address = _Address()


class _Public:
    @staticmethod
    def view(fn):
        return fn

    @staticmethod
    def write(fn):
        return fn


class _Contract:
    pass


class _GL:
    Contract = _Contract
    public = _Public
    vm = _VM
    nondet = _Nondet
    storage = _Storage
    message = _Message


genlayer.gl = _GL
genlayer.Address = _Address
genlayer.TreeMap = dict
genlayer.u32 = int
genlayer.allow_storage = lambda cls: cls
genlayer.__all__ = ["gl", "Address", "TreeMap", "u32", "allow_storage"]
sys.modules["genlayer"] = genlayer

spec = importlib.util.spec_from_file_location(
    "milestone_judge",
    Path(__file__).parent.parent / "contracts" / "milestone_judge.py",
)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
MilestoneJudge = module.MilestoneJudge


def make_contract():
    contract = MilestoneJudge.__new__(MilestoneJudge)
    contract.submissions = {}
    MilestoneJudge.__init__(
        contract,
        "Ship a public demo",
        "Public repo with README, working demo link, and tests",
        70,
    )
    return contract


def test_submit_and_read_back():
    contract = make_contract()
    sid = contract.submit_evidence(
        "https://github.com/example/demo",
        "Shipped the demo with README, live link and a passing test suite.",
    )
    assert sid == 0
    stored = contract.get_submission(0)
    assert stored["status"] == "pending"
    assert stored["evidence_url"] == "https://github.com/example/demo"
    assert contract.get_milestone()["submission_count"] == 1


def test_rejects_bad_evidence():
    contract = make_contract()
    for url, summary in [
        ("http://insecure.example", "x" * 30),
        ("https://ok.example", "too short"),
    ]:
        try:
            contract.submit_evidence(url, summary)
        except _UserError:
            pass
        else:
            raise AssertionError("expected UserError")


def test_review_approves_and_stores_verdict():
    contract = make_contract()
    contract.submit_evidence(
        "https://github.com/example/demo",
        "Shipped the demo with README, live link and a passing test suite.",
    )
    _Nondet.exec_prompt = staticmethod(
        lambda prompt, response_format=None: {
            "score": 85,
            "verdict": "approved",
            "reason": "All criteria described concretely.",
        }
    )
    result = contract.review_submission(0)
    assert result == {
        "score": 85,
        "verdict": "approved",
        "reason": "All criteria described concretely.",
    }
    stored = contract.get_submission(0)
    assert stored["status"] == "approved"
    assert stored["score"] == 85


def test_review_rejects_low_score_and_blocks_double_review():
    contract = make_contract()
    contract.submit_evidence(
        "https://github.com/example/demo",
        "I did some work, trust me, details will come later maybe soon.",
    )
    _Nondet.exec_prompt = staticmethod(
        lambda prompt, response_format=None: {
            "score": 30,
            "verdict": "approved",  # inconsistent on purpose: score wins
            "reason": "Too vague to verify any criterion.",
        }
    )
    result = contract.review_submission(0)
    assert result["verdict"] == "rejected"
    try:
        contract.review_submission(0)
    except _UserError:
        pass
    else:
        raise AssertionError("expected double-review to fail")


if __name__ == "__main__":
    test_submit_and_read_back()
    test_rejects_bad_evidence()
    test_review_approves_and_stores_verdict()
    test_review_rejects_low_score_and_blocks_double_review()
    print("all tests passed")
