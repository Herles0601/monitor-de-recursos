from display import command_lines
from main import selection_index
from processes import Process


def process(pid, start=1):
    return Process(pid, "python", "S", start, 0, 1, 1)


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
