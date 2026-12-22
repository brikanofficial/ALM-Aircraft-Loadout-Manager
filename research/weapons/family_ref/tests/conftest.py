"""Shared, session-wide replays of the live state (they take a few seconds each)."""
import pytest


@pytest.fixture(scope="session")
def replayed():
    """The live state before the fix wave (famref.replay.replay)."""
    from famref.replay import replay

    return replay()


@pytest.fixture(scope="session")
def after_fixwave(replayed):
    """The live state after the fix wave (famref.replay.replay_fixwave)."""
    from famref.replay import replay_fixwave

    return replay_fixwave(rep=replayed)


@pytest.fixture(scope="session")
def after_round2(after_fixwave):
    """The live state after round 2 (famref.round3.live_after_round2: the round-2 model, proven
    equal to out/round2 as sent)."""
    from famref.round3 import live_after_round2

    return live_after_round2(fw=after_fixwave)


@pytest.fixture(scope="session")
def after_round3(after_round2):
    """The live state after round 3 (famref.round4.live_after_round3: the round-3 model, proven
    equal to out/round3 as sent)."""
    from famref.round4 import live_after_round3

    return live_after_round3(r2=after_round2)


@pytest.fixture(scope="session")
def after_round4(after_round3):
    """The live state after round 4 (famref.round5.live_after_round4: the round-4 model, proven
    equal to out/round4 as sent)."""
    from famref.round5 import live_after_round4

    return live_after_round4(r3=after_round3)


@pytest.fixture(scope="session")
def after_round5(after_round4):
    """The live state after round 5 (famref.round5.live_after_round5: the round-5 model, proven
    equal to out/round5 as sent)."""
    from famref.round5 import live_after_round5

    return live_after_round5(r4=after_round4)
