import pytest

from alerts import transitions
from config import load_config


def test_threshold(tmp_path):
    log = tmp_path / "alertas.log"
    assert not transitions({"cpu": 80}, {"cpu_max": 80}, set(), log)
    assert not log.exists()


def test_repeated_alert_after_recovery(tmp_path):
    log = tmp_path / "alertas.log"
    config = {"cpu_max": 80}
    active = transitions({"cpu": 81}, config, set(), log)
    active = transitions({"cpu": 85}, config, active, log)
    active = transitions({"cpu": 80}, config, active, log)
    transitions({"cpu": 91}, config, active, log)
    assert len(log.read_text().splitlines()) == 2


@pytest.mark.parametrize("invalid", ["true", "-1", "101", "null", '"80"'])
def test_invalid_threshold(tmp_path, invalid):
    path = tmp_path / "config.json"
    path.write_text('{"mem_max": 90, "cpu_max": ' + invalid + "}")
    with pytest.raises(ValueError, match="cpu_max"):
        load_config(path)


def test_config(tmp_path):
    path = tmp_path / "config.json"
    path.write_text('{"mem_max": 90, "cpu_max": 80}')
    assert load_config(path) == {"mem_max": 90, "cpu_max": 80}
