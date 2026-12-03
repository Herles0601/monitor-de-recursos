import pytest

from metrics import cpu_times, cpu_usage, memory_usage, uptime


@pytest.mark.parametrize(
    ("line", "expected"),
    [("cpu 1 2 3 4", (10, 4)), ("cpu 10 0 2 5 3 0 0 0 10 0", (20, 8))],
)
def test_times(line, expected):
    assert cpu_times(line) == expected


@pytest.mark.parametrize(
    ("new", "expected"), [((20, 4), 100), ((20, 14), 0), ((20, 9), 50), ((10, 4), 0)]
)
def test_cpu(new, expected):
    assert cpu_usage((10, 4), new) == expected


def test_memory():
    assert memory_usage("MemTotal: 100 kB\nMemAvailable: 40 kB") == 60


def test_memory_without_available():
    assert memory_usage("MemTotal: 100 kB\nMemFree: 15 kB\nCached: 10 kB") == 75


def test_uptime():
    assert uptime(90060) == "1d 01h 01m"

def test_cpu_counter_reset():
    assert cpu_usage((100, 40), (50, 20)) == 0.0


def test_cpu_idle_counter_decreased():
    assert cpu_usage((100, 40), (120, 35)) == 0.0


def test_cpu_idle_greater_than_total():
    assert cpu_usage((100, 40), (120, 70)) == 0.0


def test_memory_total_zero():
    assert memory_usage("MemTotal: 0 kB\nMemAvailable: 0 kB") == 0.0
