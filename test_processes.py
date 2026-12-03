from pathlib import Path

from filters import visible
from processes import Process, command_line, parse_stat, scan


def stat_line(name="python)", start=453):
    fields = ["0"] * 22
    for index, value in {0: "S", 11: "13", 12: "7", 17: "3", 19: str(start), 21: "256"}.items():
        fields[index] = value
    return "42 (" + name + ") " + " ".join(fields)


def test_parse_stat():
    row = parse_stat(stat_line(), 4096)
    assert row.identity == (42, 453)
    assert (row.name, row.ticks, row.threads, row.mem) == ("python)", 20, 3, 1)


def test_command(tmp_path):
    path = tmp_path / "42"
    path.mkdir()
    (path / "stat").write_text(stat_line())
    (path / "cmdline").write_bytes(b"python\0main.py\0")
    row = parse_stat(stat_line(), 4096)
    assert command_line(tmp_path, row) == "python main.py"
    (path / "stat").write_text(stat_line(start=600))
    assert command_line(tmp_path, row) == "El proceso ha finalizado"


def test_orders_and_search():
    python = Process(4, "Python", "S", 1, 0, 1, 2, cpu=7)
    shell = Process(2, "sh", "S", 2, 0, 1, 4, cpu=1)
    rows = [python, shell]
    assert visible(rows, "", "pid") == [shell, python]
    assert visible(rows, "", "mem") == [shell, python]
    assert visible(rows, "", "cpu") == [python, shell]
    assert visible(rows, "PY", "pid") == [python]

def test_scan_rejects_zero_interval(tmp_path):
    rows, counters = scan(tmp_path, {}, 0)

    assert rows == []
    assert counters == {}


def test_scan_skips_process_that_disappears(tmp_path, monkeypatch):
    process_path = tmp_path / "42"
    process_path.mkdir()

    (process_path / "stat").write_text(stat_line())

    original_stat = Path.stat

    def disappearing_stat(self, *args, **kwargs):
        if self == process_path:
            raise FileNotFoundError("El proceso desapareció")

        return original_stat(self, *args, **kwargs)

    monkeypatch.setattr(Path, "stat", disappearing_stat)

    rows, counters = scan(tmp_path, {}, 1)

    assert rows == []
    assert counters == {}


def test_command_long_arguments(tmp_path):
    path = tmp_path / "42"
    path.mkdir()

    (path / "stat").write_text(stat_line())

    long_argument = "x" * 100000
    expected = "python " + long_argument

    (path / "cmdline").write_bytes(expected.encode() + b"\0")

    row = parse_stat(stat_line(), 4096)

    assert command_line(tmp_path, row) == expected
