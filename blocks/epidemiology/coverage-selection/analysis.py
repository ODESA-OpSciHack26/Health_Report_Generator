def analyse(ctx, entry):
    r = ctx["record"]
    return dict(
        counts=" · ".join(
            f"{k.replace('_', ' ')}: {v}" for k, v in r["counts"].items()
        ),
        columns=["Excluded topic", "Reason"],
        rows=[[x["topic"], "; ".join(x["reasons"])] for x in r["excluded"]],
    )
