def optimize_fin_position(rocket, target_margin=1.2, step=0.01):
    """
    Moves fins forward to reduce stability margin
    while keeping margin >= 1 caliber
    """

    fins = [c for c in rocket.components if c.__class__.__name__ == "FinSet"]

    if not fins:
        return

    fin = fins[0]

    for _ in range(200):
        margin = rocket.stability_margin()

        if margin <= target_margin:
            break

        # move fins forward (reduces stability)
        fin.xb -= step

        # safety constraint
        if rocket.stability_margin() < 1.0:
            fin.xb += step
            break
