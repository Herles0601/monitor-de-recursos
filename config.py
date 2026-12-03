import json


def load_config(path):
    values = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(values, dict):
        raise TypeError("config.json debe contener un objeto JSON")
    for name in ("cpu_max", "mem_max"):
        if name not in values:
            raise ValueError(f"falta el valor requerido: {name}")
        value = values.get(name)
        if type(value) not in (int, float) or not 0 <= value <= 100:
            raise ValueError(f"{name} debe ser un número entre 0 y 100")
    return values
