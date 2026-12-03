import os
from dataclasses import dataclass
from functools import lru_cache


@dataclass
class Process:
    pid: int
    name: str
    state: str
    start: int
    ticks: int
    threads: int
    mem: float
    user: str = ""
    cpu: float = 0

    @property
    def identity(self):
        return self.pid, self.start


def parse_stat(raw, page_size):
    opening = raw.index("(")
    name, fields = raw[opening + 1 :].rsplit(")", 1)
    fields = fields.split()
    return Process(
        pid=int(raw[:opening]),
        name=name,
        state=fields[0],
        start=int(fields[19]),
        ticks=int(fields[11]) + int(fields[12]),
        threads=int(fields[17]),
        mem=max(0, int(fields[21])) * page_size / 1048576,
    )


@lru_cache(maxsize=256)
def username(uid):
    import pwd

    try:
        return pwd.getpwuid(uid).pw_name
    except KeyError:
        return str(uid)


def scan(root, previous, seconds):
    rows, counters = [], {}
    ticks_per_second = os.sysconf("SC_CLK_TCK")
    page_size = os.sysconf("SC_PAGE_SIZE")
    for path in root.iterdir():
        if not path.name.isascii() or not path.name.isdigit():
            continue
        try:
            row = parse_stat((path / "stat").read_text(errors="replace"), page_size)
            row.user = username(path.stat().st_uid)
        except (OSError, ValueError, IndexError):
            continue
        delta = row.ticks - previous.get(row.identity, row.ticks)
        row.cpu = 100 * max(0, delta) / ticks_per_second / seconds
        counters[row.identity] = row.ticks
        rows.append(row)
    return rows, counters


def command_line(root, row):
    path = root / str(row.pid)
    try:
        raw = (path / "cmdline").read_bytes()
        current = parse_stat((path / "stat").read_text(errors="replace"), 1)
    except (OSError, ValueError, IndexError):
        return "Línea de comando no disponible"
    if row.identity != current.identity:
        return "El proceso ha finalizado"
    return raw.rstrip(b"\0").replace(b"\0", b" ").decode(errors="replace") or "[sin argumentos]"
