import pytest

from circadian.sleep.night import SleepConfig
from circadian.wake.agent import AgentConfig
from circadian.worlds.quirklib import QuirkLib
from circadian.llm import Scripted
from eval.baselines import KINDS, build

from test_cycle import brain


@pytest.mark.parametrize("kind", ["frozen", "reflexion", "replay", "random"])
def test_every_baseline_lives_a_day_and_a_night(kind):
    life = build(kind, Scripted(brain), QuirkLib(), seed=0, agent_config=AgentConfig(candidates=1, rounds=1),
                 sleep_config=SleepConfig(max_themes=1, dreams_per_theme=4), families=["rows"])
    day = life.wake(0, 4)
    life.sleep_night(0)
    assert day.tasks == 4
    if kind == "reflexion":
        assert life.memory.notes


def test_unknown_agent_is_refused():
    with pytest.raises(ValueError):
        build("magic", Scripted(brain), QuirkLib(), 0, AgentConfig(), SleepConfig())


def test_all_ablations_are_buildable():
    for kind in KINDS:
        build(kind, Scripted(brain), QuirkLib(), 0, AgentConfig(), SleepConfig())
