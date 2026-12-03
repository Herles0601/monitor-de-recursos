from datetime import datetime


def transitions(values, config, active, log):
    high = {key for key, value in values.items() if value > config[key + "_max"]}
    triggered = sorted(high - active)
    if triggered:
        stamp = datetime.now().astimezone().isoformat(timespec="seconds")
        with log.open("a", encoding="utf-8") as stream:
            for key in triggered:
                limit = config[key + "_max"]
                stream.write(f"{stamp} {key} {values[key]:.1f}% supera {limit}%\n")
    return high
