def compute_cp(components, diameter):
    numerator = 0
    denominator = 0

    for c in components:
        if hasattr(c, "cn") and hasattr(c, "cp"):
            try:
                # Dynamic check for method signature
                cn = c.cn(diameter) if "diameter" in c.cn.__code__.co_varnames else c.cn()
                cp = c.cp()

                numerator += cn * cp
                denominator += cn
            except Exception:
                pass

    if denominator == 0:
        return 0

    return numerator / denominator
