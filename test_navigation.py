from display import command_lines
from filters import visible
from main import selection_index
from processes import Process


def process(pid, start=1, name="python", cpu=0, mem=1):
    return Process(pid, name, "S", start, 0, 1, mem, cpu=cpu)


def test_search_is_partial_and_case_insensitive():
    rows = [
        process(1, name="Python"),
        process(2, name="python-worker"),
        process(3, name="sshd"),
    ]
    assert visible(rows, "YtHo", "pid") == rows[:2]
    assert visible(rows, "missing", "pid") == []


def test_process_ordering():
    rows = [
        process(30, cpu=10, mem=30),
        process(10, cpu=30, mem=10),
        process(20, cpu=20, mem=20),
    ]
    assert [row.pid for row in visible(rows, "", "pid")] == [10, 20, 30]
    assert [row.pid for row in visible(rows, "", "cpu")] == [10, 20, 30]
    assert [row.pid for row in visible(rows, "", "mem")] == [30, 20, 10]


def test_search_results_keep_requested_order():
    rows = [
        process(1, name="python-api", cpu=5),
        process(2, name="sshd", cpu=100),
        process(3, name="python-job", cpu=40),
    ]
    assert [row.pid for row in visible(rows, "PYTHON", "cpu")] == [3, 1]


def test_selection_follows_process_after_reordering():
    chosen = process(42)
    rows = [process(17), process(23), chosen]
    assert selection_index(rows, chosen.identity, 0) == 2


def test_selection_does_not_follow_reused_pid():
    rows = [process(42, start=2), process(23)]
    assert selection_index(rows, (42, 1), 1) == 1


def test_selection_when_process_list_shrinks():
    assert selection_index([process(17)], (42, 1), 7) == 0
    assert selection_index([], (42, 1), 7) == 0


def test_command_preserves_long_arguments():
    command = "python " + "a" * 60
    lines = command_lines(command, 16)
    assert len(lines) > 1
    assert "".join(lines) == f"Comando: {command}"
    assert all(len(line) <= 16 for line in lines)


def test_command_respects_wide_character_columns():
    assert command_lines("界界", 12) == ["Comando: 界", "界"]


def test_command_removes_terminal_control_characters():
    assert command_lines("uno\ndos", 20) == ["Comando: uno dos"]
