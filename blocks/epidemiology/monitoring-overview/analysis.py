def analyse(ctx, entry):
    return dict(
        columns=["Topic", "Year", "Value", "Measure"],
        rows=[
            [r["topic"], r.get("latest_year"), r.get("latest_value"), r.get("measure")]
            for r in ctx["record"]["rows"]
        ],
    )
