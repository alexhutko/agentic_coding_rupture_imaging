"""Write GitHub-readable catalog tables with sortable column headings."""

from resource_monitoring.common import write


def sortable_catalog(directory, introduction, columns, records):
    """Each record has the visible column values and the URL of its event page."""
    directory.mkdir(parents=True, exist_ok=True)
    views = directory / "sort"
    views.mkdir(exist_ok=True)
    for column, (key, title) in enumerate(columns):
        for descending in (False, True):
            main = column == 0 and not descending
            root = "" if main else "../"
            order = "desc" if descending else "asc"
            path = directory / "README.md" if main else views / f"{key}-{order}.md"
            text = (
                list(introduction)
                if main
                else [
                    introduction[0],
                    "",
                    f"Sorted by {title.lower()}, {'descending' if descending else 'ascending'}.",
                    "",
                    "[Catalog and methods](../README.md)",
                    "",
                ]
            )
            headings = []
            for j, (other_key, label) in enumerate(columns):
                if j == column:
                    target_order = "asc" if descending else "desc"
                else:
                    target_order = "desc" if other_key == "magnitude" else "asc"
                if j == 0 and target_order == "asc":
                    target = root + "README.md"
                else:
                    target = (
                        "sort/" if main else ""
                    ) + f"{other_key}-{target_order}.md"
                headings.append(f"[{label}]({target})")
            text.append("| " + " | ".join(headings) + " |")
            text.append(
                "|"
                + "|".join(
                    "---:"
                    if k in ("magnitude", "arrays", "figures", "movies")
                    else "---"
                    for k, _ in columns
                )
                + "|"
            )

            def sort_key(entry):
                values, _ = entry
                value = values[column]
                if isinstance(value, str):
                    value = value.casefold()
                return value, values[0]

            # Missing counts follow all measured counts in either sort order.
            present = [entry for entry in records if entry[0][column] is not None]
            missing = [entry for entry in records if entry[0][column] is None]
            for values, target in (
                sorted(present, key=sort_key, reverse=descending) + missing
            ):
                url = target if target.startswith("https://") else root + target
                cells = [("—" if v is None else str(v)) for v in values]
                cells[1] = f"[{cells[1]}]({url})"
                text.append("| " + " | ".join(cells) + " |")
            write(path, "\n".join(text) + "\n", 0o644)
