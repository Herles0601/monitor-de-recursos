from operator import attrgetter


def visible(rows, query, order):
    term = query.casefold()
    matches = (row for row in rows if term in row.name.casefold())
    return sorted(matches, key=attrgetter(order), reverse=order in {"mem", "cpu"})