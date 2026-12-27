def analyse(ctx, entry):
    r = ctx["record"]
    a, b = r["reference_count"]["value"], r["latest_count"]["value"]
    return dict(
        subject=r["subject"],
        measure=r["measure"],
        reference=a,
        latest=b,
        start=r["reference_year"],
        end=r["latest_year"],
        change=round(float(r["result"]["value"]), 1),
        plot=[(r["reference_year"], a), (r["latest_year"], b)],
    )
