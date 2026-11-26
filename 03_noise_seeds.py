"""Step 3. Several noise seeds: how much do the closed-loop results spread?

Step 2 uses one seed for the measurement noise. Here the closed loop with the soft sensor
is repeated over ten seeds and the spread of each result is reported.

Noise enters only through the measurements that the Kalman filter uses (voltage 2 mV,
temperature 1 K). PI control and MPC with the nominal model use the true state, so their
results do not depend on the seed; they are taken from step 2 for comparison.
About 30-40 s per seed on a laptop CPU.
"""

import time

import numpy as np

from socmodels import results
from socmodels.control import closed_loop, metrics
from socmodels.dynamics import LIMITS, theta_true
from socmodels.models import full_model, trained_surrogate
from socmodels.plotting import plt

STEP = "noise_seeds"
SEEDS = list(range(10))
KEYS = ["rmse_W", "Tmax", "xtpb_min", "t_below_s", "t_hot_s", "eff", "theta_rmse", "theta_end_err"]


def compute():
    t0 = time.time()
    full, sur = full_model(), trained_surrogate()
    control, control_arrays = results.load("control")
    P_demand, t = control_arrays["Pdem"], control_arrays["t"]

    per_seed = []
    arrays = dict(t=t, seeds=np.array(SEEDS))
    for seed in SEEDS:
        log = closed_loop("mpc_sensor", P_demand, full, sur, seed=seed)
        m = metrics(log, P_demand)
        error = log["th_hat"] - theta_true(t)
        m.update(seed=seed, theta_rmse=float(np.sqrt(np.mean(error**2))), theta_end_err=float(abs(error[-1])))
        per_seed.append(m)
        arrays["P_%d" % seed] = log["P"]
        arrays["xtpb_%d" % seed] = log["xtpb"]
        arrays["th_hat_%d" % seed] = log["th_hat"]
        print(
            "seed %d: below TPB limit %.0f s, RMSE %.2f W, θ error at end %.3f"
            % (seed, m["t_below_s"], m["rmse_W"], m["theta_end_err"])
        )

    stats = {}
    for key in KEYS:
        values = np.array([m[key] for m in per_seed])
        stats[key] = dict(
            mean=float(values.mean()),
            std=float(values.std(ddof=1)),
            min=float(values.min()),
            max=float(values.max()),
        )
    r = dict(
        seeds=SEEDS, per_seed=per_seed, stats=stats, reference=control["metrics"], seconds=time.time() - t0
    )
    results.save(STEP, r, arrays)
    return r, arrays


def plot(r, a):
    t = a["t"]
    P_demand = results.load("control")[1]["Pdem"]
    nominal_xtpb = results.load("control")[1]["mpc_nominal__xtpb"]
    fig, ax = plt.subplots(1, 3, figsize=(14, 3.8))
    ax[0].plot(t, P_demand, "k--", label="demand")
    for seed in r["seeds"]:
        ax[0].plot(t, a["P_%d" % seed], "C0", alpha=0.35, lw=1)
        ax[1].plot(t, a["xtpb_%d" % seed], "C0", alpha=0.35, lw=1)
        ax[2].plot(t, a["th_hat_%d" % seed], "C0", alpha=0.35, lw=1)
    ax[1].plot(t, nominal_xtpb, "C1", lw=1.5, label="MPC, nominal model")
    ax[1].axhline(LIMITS["xtpb_min"], color="r", ls=":")
    ax[2].plot(t, theta_true(t), "k", lw=2, label="true θ (hidden)")
    titles = ["power [W]", "H$_2$ fraction at the TPB [-]", "estimated degradation factor θ [-]"]
    for axk, title in zip(ax, titles):
        axk.set_title(title + "  (blue: %d seeds, MPC + soft sensor)" % len(r["seeds"]), fontsize=9)
        axk.set_xlabel("time [s]")
        axk.axvspan(300, 500, color="k", alpha=0.05)
        axk.legend(fontsize=8)
    fig.tight_layout()
    results.save_figure(fig, STEP, "fig7_noise_seeds")

    s, ref = r["stats"], r["reference"]

    def spread(key, fmt):
        return (fmt + " ± " + fmt + "  (" + fmt + " to " + fmt + ")") % (
            s[key]["mean"],
            s[key]["std"],
            s[key]["min"],
            s[key]["max"],
        )

    def fixed(key, fmt):
        return [fmt % ref["pi"][key], fmt % ref["mpc_nominal"][key]]

    rows = [
        ["tracking RMSE [W]", spread("rmse_W", "%.2f")] + fixed("rmse_W", "%.2f"),
        ["max. temperature [K]", spread("Tmax", "%.1f")] + fixed("Tmax", "%.1f"),
        ["time above 1100 K [s]", spread("t_hot_s", "%.0f")] + fixed("t_hot_s", "%.0f"),
        ["min. H2 fraction at TPB [-]", spread("xtpb_min", "%.3f")] + fixed("xtpb_min", "%.3f"),
        ["time below the TPB limit [s]", spread("t_below_s", "%.0f")] + fixed("t_below_s", "%.0f"),
        ["electrical efficiency (LHV) [%]", spread("eff", "%.1f")] + fixed("eff", "%.1f"),
        ["θ estimate, RMSE over the run [-]", spread("theta_rmse", "%.3f"), "–", "–"],
        ["θ estimate, error at the end [-]", spread("theta_end_err", "%.3f"), "–", "–"],
    ]
    header = [
        "900 s closed loop",
        "MPC + soft sensor, %d seeds: mean ± s.d. (min to max)" % len(r["seeds"]),
        "PI + fixed Uf",
        "MPC, nominal model",
    ]
    results.save_table(STEP, results.markdown_table(rows, header))


if __name__ == "__main__":
    plot(*compute())
