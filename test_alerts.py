from alerts import transitions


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
