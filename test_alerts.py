import pytest

from alerts import transitions


@pytest.mark.parametrize(("resource", "limit"), [("cpu", 80), ("mem", 90)])
def test_threshold_does_not_trigger_at_limit(tmp_path, resource, limit):
    log = tmp_path / "alertas.log"
    assert not transitions(
        {resource: limit}, {resource + "_max": limit}, set(), log
    )
    assert not log.exists()


@pytest.mark.parametrize(("resource", "limit"), [("cpu", 80), ("mem", 90)])
def test_threshold_triggers_above_limit(tmp_path, resource, limit):
    log = tmp_path / "alertas.log"
    value = limit + 0.1
    assert transitions(
        {resource: value}, {resource + "_max": limit}, set(), log
    ) == {resource}
    assert f"{resource} {value:.1f}% supera {limit}%" in log.read_text(
        encoding="utf-8"
    )


def test_continuous_episode_writes_once_per_resource(tmp_path):
    log = tmp_path / "alertas.log"
    config = {"cpu_max": 80, "mem_max": 90}
    active = set()

    for values in (
        {"cpu": 81, "mem": 91},
        {"cpu": 95, "mem": 99},
        {"cpu": 82, "mem": 93},
    ):
        active = transitions(values, config, active, log)

    lines = log.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 2
    assert sum(" cpu " in line for line in lines) == 1
    assert sum(" mem " in line for line in lines) == 1


def test_repeated_alert_after_recovery(tmp_path):
    log = tmp_path / "alertas.log"
    config = {"cpu_max": 80}
    active = transitions({"cpu": 81}, config, set(), log)
    active = transitions({"cpu": 85}, config, active, log)
    active = transitions({"cpu": 80}, config, active, log)
    transitions({"cpu": 91}, config, active, log)
    assert len(log.read_text().splitlines()) == 2
