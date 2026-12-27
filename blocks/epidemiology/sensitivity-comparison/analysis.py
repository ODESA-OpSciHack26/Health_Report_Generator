def analyse(ctx, entry):
    r = ctx["record"]
    return dict(
        explanation=r["limits"][0],
        columns=[
            "Class",
            "Scenario",
            "Reference",
            "Latest",
            "Change (%)",
            "Omitted in sensitivity",
        ],
        rows=[
            [
                pair["class"],
                s["role"],
                s["reference"]["value"],
                s["latest"]["value"],
                round(float(s["reference_change"]["value"]), 2),
                ", ".join(pair["excluded_members"]),
            ]
            for pair in r["pairs"]
            for s in pair["specifications"]
        ],
    )
