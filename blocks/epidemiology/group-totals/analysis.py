def analyse(ctx, entry):
    rows = [r for r in ctx["metrics"] if r["subject"].endswith(":main")]
    totals = [r for r in rows if r["metric_type"] == "group_total"]
    index = {
        (r["subject"], r["year"]): r["value"]
        for r in rows
        if r["metric_type"] == "group_index"
    }
    return {
        "rows": [
            [
                r["subject"].split(":")[0],
                r["year"],
                r["value"],
                index.get((r["subject"], r["year"])),
            ]
            for r in totals
        ],
        "columns": ["Class", "Year", "Cases", "Index"],
        "plot": [
            (r["subject"].split(":")[0] + " " + r["year"], r["value"]) for r in totals
        ],
    }
