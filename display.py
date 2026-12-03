import curses
import unicodedata


def colors():
    if not curses.has_colors():
        return 0
    curses.init_pair(1, curses.COLOR_RED, curses.COLOR_BLACK)
    return curses.color_pair(1) | curses.A_BOLD


def command_lines(command, width):
    """Split a command into lines measured in terminal columns."""
    parts = []
    start, used = 0, 0
    text = "".join(ch if ch.isprintable() else " " for ch in f"Comando: {command}")
    for index, char in enumerate(text):
        columns = 0 if unicodedata.combining(char) else 1
        if unicodedata.east_asian_width(char) in {"F", "W"}:
            columns = 2
        if used + columns > width:
            parts.append(text[start:index])
            start, used = index, 0
        used += columns
    parts.append(text[start:])
    return parts


def draw(window, sample, rows, index, order, query, mode, detail, red, detail_offset):
    height, width = window.getmaxyx()
    window.erase()

    def line(y, text, style=0):
        if y >= height:
            return
        clean = "".join(ch if ch.isprintable() else " " for ch in text)
        try:
            window.addnstr(y, 0, clean, max(0, width - 1), style)
        except curses.error:
            pass

    if height < 8 or width < 35:
        line(0, "Amplía la terminal · q salir")
        window.refresh()
        return detail_offset
    line(0, f"MONITOR  Activo {sample['up']}  Carga 1/5/15 min {sample['load']}", curses.A_BOLD)
    for y, key in enumerate(("cpu", "mem"), 1):
        value = sample["values"][key]
        fill = round(value / 5)
        bar = "#" * fill + "." * (20 - fill)
        line(y, f"{key.upper():3} [{bar}] {value:5.1f}%", red if key in sample["high"] else 0)
    if sample["error"]:
        line(3, sample["error"], curses.A_BOLD)

    if mode == "detail":
        hint = "Esc volver | q salir"
        if detail is None:
            line(5, "El proceso ha finalizado")
        else:
            row, command = detail
            line(5, f"PID {row.pid} · {row.name}")
            line(6, f"Hilos {row.threads} · Memoria residente {row.mem:.1f} MiB")
            room = height - 8
            if room:
                lines = command_lines(command, width - 1)
                detail_offset = min(detail_offset, max(0, len(lines) - room))
                visible_lines = lines[detail_offset : detail_offset + room]
                for y, text in enumerate(visible_lines, 7):
                    line(y, text)
                if len(lines) > room:
                    hint = "↑↓ desplazar comando | " + hint
            else:
                hint = "Amplía para ver el comando | " + hint
        line(height - 1, hint)
    else:
        labels = {
            "mem": "memoria",
            "cpu": "CPU",
            "pid": "PID",
            "name": "nombre",
        }
        line(4, f"Orden: {labels[order]}  Búsqueda: {query}")
        line(5, f"{'PID':>7} {'USUARIO':<12} E {'CPU%':>7} {'MiB':>8} NOMBRE", curses.A_BOLD)
        count = height - 7
        start = max(0, index - count + 1)
        for position, row in enumerate(rows[start : start + count], start):
            line(
                6 + position - start,
                f"{row.pid:7} {row.user[:12]:12} {row.state} {row.cpu:7.1f} "
                f"{row.mem:8.1f} {row.name}",
                curses.A_REVERSE if position == index else 0,
            )
        if not rows and count:
            line(6, "Sin procesos que coincidan")
        hint = (
            "Buscar | Enter aplicar | Esc limpiar | q salir"
            if mode == "search"
            else "↑↓ mover | m memoria | c CPU | p PID | n nombre | / buscar | Enter detalle"
        )
        if mode != "search":
            hint += " | Esc limpiar | q salir" if query else " | q salir"
        line(height - 1, hint)
    window.refresh()
    return detail_offset
