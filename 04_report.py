"""Step 4. Write report.md and report.html from the saved steps."""

from socmodels import report, results


def main():
    soft = results.load("soft_sensor")[0]
    ctrl = results.load("control")[0]
    seeds = results.load("noise_seeds")[0]
    m, est, s = ctrl["metrics"], soft["estimator"], seeds["stats"]

    below = s["t_below_s"]
    if below["min"] == below["max"]:
        seed_text = "%.0f s below that limit in every seed" % below["max"]
    else:
        seed_text = "between %.0f and %.0f s below that limit" % (below["min"], below["max"])

    summary = (
        "**Summary.** A reduced model (two balances plus a small neural network) and an extended "
        "Kalman filter estimate the hidden states of a cell from voltage and temperature only. The "
        "filter follows a hidden rise in anode tortuosity from 1.0 to 1.5 within %.2f. In a 900 s "
        "load-following run with that degradation, predictive control with the soft sensor spends %.0f s "
        "below the hydrogen limit at the reaction zone, against %.0f s for the same controller with a "
        "nominal model and %.0f s for PI control. Over %d noise seeds it spends %s, "
        "and its tracking error is %.2f ± %.2f W. All results are simulations."
        % (
            est["rmse_theta"],
            m["mpc_sensor"]["t_below_s"],
            m["mpc_nominal"]["t_below_s"],
            m["pi"]["t_below_s"],
            len(seeds["seeds"]),
            seed_text,
            s["rmse_W"]["mean"],
            s["rmse_W"]["std"],
        )
    )
    lines = [
        "# A soft sensor and predictive controller for a solid oxide cell",
        "",
        report.byline("stack-soft-sensor"),
        "",
        summary,
        "",
    ]
    lines += report.section(
        "1. Reduced model and estimator",
        "soft_sensor",
        "fig5_estimator",
        "The neural network was trained on %d points of the full model and tested on %d unseen points. "
        "Measurement noise: 2 mV and 1 K." % (soft["surrogate"]["n_train"], soft["surrogate"]["n_test"]),
    )
    lines += report.section(
        "2. Closed-loop control",
        "control",
        "fig6_control",
        "Largest safe steady power: %.1f W healthy, %.1f W degraded. One predictive-control step takes "
        "%.2f s with the full model as predictor and %.2f s with the surrogate on this CPU (%s); the "
        "sampling time is %.0f s. This is a timing on a general CPU, not a test on an embedded board."
        % (
            ctrl["Pmax_healthy_W"],
            ctrl["Pmax_degraded_W"],
            ctrl["t_mpc_full_s"],
            ctrl["t_mpc_sur_s"],
            ctrl["cpu"],
            ctrl["sample_time_s"],
        ),
    )
    lines += report.section(
        "3. Several noise seeds",
        "noise_seeds",
        "fig7_noise_seeds",
        "The closed loop with the soft sensor was repeated with %d seeds of the measurement noise "
        "(voltage 2 mV, temperature 1 K). PI control and predictive control with the nominal model use "
        "the true state, so their results do not depend on the seed and are listed once."
        % len(seeds["seeds"]),
    )
    lines += [
        "## What is simplified",
        "",
        "- The plant is the full model with illustrative thermal and holdup parameters, not a real stack.",
        "- Kinetics and anode geometry are fixed inputs from the other two thrusts (see `socmodels/inputs.py`).",
        "- The estimator is an extended Kalman filter. Moving-horizon estimation is not included.",
        "- Fuel-cell mode with hydrogen only. Electrolysis mode and a measured solar profile come next.",
        "",
    ]
    report.write(lines)


if __name__ == "__main__":
    main()
