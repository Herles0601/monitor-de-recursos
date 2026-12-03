def cpu_times(line):
    """Return the total and idle counters from the aggregate CPU row."""
    fields = line.split()
    if len(fields) < 5 or fields[0] != "cpu":
        raise ValueError("Falta la fila agregada de CPU")
    values = list(map(int, fields[1:9]))
    return sum(values), sum(values[3:5])


def cpu_usage(old, new):
    total = new[0] - old[0]
    idle = new[1] - old[1]
    if total <= 0:
        return 0.0
    return min(100.0, max(0.0, 100 * (total - idle) / total))


def memory_usage(raw):
    fields = {}
    for line in raw.splitlines():
        key, _, value = line.partition(":")
        if key in {"MemTotal", "MemAvailable", "MemFree", "Buffers", "Cached"}:
            fields[key] = int(value.split()[0])
    total = fields["MemTotal"]
    available = fields.get(
        "MemAvailable",
        sum(fields.get(key, 0) for key in ("MemFree", "Buffers", "Cached")),
    )
    return min(100.0, max(0.0, 100 * (total - available) / total))


def uptime(seconds):
    minutes = int(seconds) // 60
    return f"{minutes // 1440}d {minutes // 60 % 24:02}h {minutes % 60:02}m"
