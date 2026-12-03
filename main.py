import curses
import sys
import time
from pathlib import Path

from alerts import transitions
from config import load_config
from display import colors, draw
from filters import visible
from metrics import cpu_times, cpu_usage, memory_usage, uptime
from processes import command_line, scan

ROOT = Path(__file__).resolve().parent
PROC = Path("/proc")
INTERVAL = 2.0
ORDER_KEYS = {"m": "mem", "c": "cpu", "p": "pid", "n": "name"}
ENTER_KEYS = ("\n", "\r", curses.KEY_ENTER)
BACKSPACE_KEYS = ("\b", "\x7f", curses.KEY_BACKSPACE)


def read_cpu():
    with (PROC / "stat").open() as stream:
        return cpu_times(stream.readline())


def selection_index(rows, identity, index):
    for position, row in enumerate(rows):
        if row.identity == identity:
            return position
    return min(index, max(0, len(rows) - 1))


def monitor(screen, config):
    red = colors()
    screen.keypad(True)
    screen.timeout(150)
    try:
        curses.curs_set(0)
    except curses.error:
        pass
    order, query, mode = "mem", "", "list"
    index, selected = 0, None
    detail_offset = 0
    previous_time, previous_cpu = time.monotonic(), read_cpu()
    counters, active = {}, set()
    entries, processes = [], []
    next_sample = previous_time
    window = None

    while True:
        now = time.monotonic()
        if now >= next_sample:
            identity = entries[index].identity if entries else None
            current_cpu = read_cpu()
            processes, counters = scan(PROC, counters, max(0.001, now - previous_time))
            entries = visible(processes, query, order)
            index = selection_index(entries, identity, index)
            values = {
                "cpu": cpu_usage(previous_cpu, current_cpu),
                "mem": memory_usage((PROC / "meminfo").read_text()),
            }
            error = ""
            try:
                active = transitions(values, config, active, ROOT / "alertas.log")
            except OSError:
                error = "No se pudo escribir alertas.log"
            sample = {
                "up": uptime(float((PROC / "uptime").read_text().split()[0])),
                "load": " ".join((PROC / "loadavg").read_text().split()[:3]),
                "values": values,
                "high": {key for key in values if values[key] > config[key + "_max"]},
                "error": error,
            }
            previous_time, previous_cpu = now, current_cpu
            next_sample = now + INTERVAL

        size = screen.getmaxyx()
        if window is None or window.getmaxyx() != size:
            window = curses.newwin(*size, 0, 0)
        detail = None
        if mode == "detail":
            row = next((row for row in processes if row.identity == selected), None)
            if row is not None:
                detail = row, command_line(PROC, row)

        detail_offset = draw(
            window,
            sample,
            entries,
            index,
            order,
            query,
            mode,
            detail,
            red,
            detail_offset,
        )
        try:
            key = screen.get_wch()
        except curses.error:
            continue
        if key == "q":
            return
        if key == curses.KEY_RESIZE:
            window = None
            continue
        previous_filter = order, query
        if mode == "search":
            if key in ENTER_KEYS:
                mode = "list"
            elif key == "\x1b":
                mode, query = "list", ""
            elif key in BACKSPACE_KEYS:
                query = query[:-1]
            elif isinstance(key, str) and key.isprintable():
                query += key
            index = 0
        elif mode == "detail":
            if key == "\x1b":
                mode = "list"
            elif key == curses.KEY_UP:
                detail_offset = max(0, detail_offset - 1)
            elif key == curses.KEY_DOWN:
                detail_offset += 1
        elif key == "\x1b" and query:
            query, index = "", 0
        elif key in ORDER_KEYS:
            order, index = ORDER_KEYS[key], 0
        elif key == "/":
            mode, query, index = "search", "", 0
        elif key == curses.KEY_UP:
            index = max(0, index - 1)
        elif key == curses.KEY_DOWN:
            index = min(index + 1, max(0, len(entries) - 1))
        elif key in ENTER_KEYS and entries:
            selected = entries[index].identity
            mode, detail_offset = "detail", 0
        if (order, query) != previous_filter:
            entries = visible(processes, query, order)


def main():
    try:
        config = load_config(ROOT / "config.json")
        curses.wrapper(monitor, config)
    except (OSError, ValueError, TypeError, curses.error) as exc:
        print(f"Monitor: {exc}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        return 130
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
