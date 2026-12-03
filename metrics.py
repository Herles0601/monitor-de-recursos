def cpu_times(line):
    """Return the total and idle counters from the aggregate CPU row."""
    fields = line.split()

    if len(fields) < 5 or fields[0] != "cpu":
        raise ValueError("Falta la fila agregada de CPU")

    values = list(map(int, fields[1:9]))

    total = sum(values)
    idle = sum(values[3:5])

    return total, idle


def cpu_usage(old, new):
    """Calculate CPU usage safely between two measurements."""
    total_delta = new[0] - old[0]
    idle_delta = new[1] - old[1]

    # Protect against invalid or reset counters.
    if total_delta <= 0:
        return 0.0

    if idle_delta < 0 or idle_delta > total_delta:
        return 0.0

    usage = 100.0 * (total_delta - idle_delta) / total_delta

    return min(100.0, max(0.0, usage))


def memory_usage(raw):
    """Calculate used memory percentage safely."""
    fields = {}

    for line in raw.splitlines():
        key, _, value = line.partition(":")

        if key in {"MemTotal", "MemAvailable", "MemFree", "Buffers", "Cached"}:
            fields[key] = int(value.split()[0])

    total = fields["MemTotal"]

    # Avoid division by zero or invalid total memory.
    if total <= 0:
        return 0.0

    available = fields.get(
        "MemAvailable",
        sum(fields.get(key, 0) for key in ("MemFree", "Buffers", "Cached")),
    )

    usage = 100.0 * (total - available) / total

    return min(100.0, max(0.0, usage))


def uptime(seconds):
    minutes = int(seconds) // 60
    return f"{minutes // 1440}d {minutes // 60 % 24:02}h {minutes % 60:02}m"
