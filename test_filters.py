from filters import visible
from processes import Process


def process(pid, name):
    return Process(pid, name, "S", 1, 0, 1, 1)


def test_visible_orders_by_name():
    rows = [
        process(1, "python"),
        process(2, "bash"),
        process(3, "sshd"),
    ]

    result = visible(rows, "", "name")

    assert [row.name for row in result] == ["bash", "python", "sshd"]