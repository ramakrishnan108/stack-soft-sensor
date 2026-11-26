# A soft sensor and predictive controller for a solid oxide cell

P Ramakrishnan · working report, 2026-11-26 · repository `stack-soft-sensor`

**Summary.** A reduced model (two balances plus a small neural network) and an extended Kalman filter estimate the hidden states of a cell from voltage and temperature only. The filter follows a hidden rise in anode tortuosity from 1.0 to 1.5 within 0.04. In a 900 s load-following run with that degradation, predictive control with the soft sensor spends 0 s below the hydrogen limit at the reaction zone, against 255 s for the same controller with a nominal model and 580 s for PI control. Over 10 noise seeds it spends 0 s below that limit in every seed, and its tracking error is 1.72 ± 0.00 W. All results are simulations.

## 1. Reduced model and estimator

![fig5_estimator](results/soft_sensor/fig5_estimator.png)

| quantity                                   | value              |
|--------------------------------------------|--------------------|
| surrogate voltage error (unseen points)    | 1.2 mV             |
| surrogate TPB fraction error               | 0.0008             |
| time per call, full model / surrogate      | 0.14 ms / 0.014 ms |
| estimate of channel H2 fraction, RMSE      | 0.000              |
| estimate of TPB H2 fraction, RMSE          | 0.004              |
| estimate of degradation factor, RMSE       | 0.040              |
| inside own ±3σ band (channel fraction / θ) | 100 % / 100 %      |

The neural network was trained on 30000 points of the full model and tested on 3929 unseen points. Measurement noise: 2 mV and 1 K.

## 2. Closed-loop control

![fig6_control](results/control/fig6_control.png)

| 900 s closed loop               | PI + fixed Uf | MPC, nominal model | MPC + soft sensor |
|---------------------------------|---------------|--------------------|-------------------|
| tracking RMSE [W]               | 5.52          | 2.12               | 1.72              |
| max. temperature [K]            | 1097.5        | 1100.2             | 1100.2            |
| time above 1100 K [s]           | 0             | 0                  | 0                 |
| min. H2 fraction at TPB [-]     | 0.042         | 0.044              | 0.108             |
| time below the TPB limit [s]    | 580           | 255                | 0                 |
| electrical efficiency (LHV) [%] | 38.4          | 34.3               | 32.6              |
| controller time per step [ms]   | 0.2           | 164.4              | 204.4             |

Largest safe steady power: 50.2 W healthy, 49.1 W degraded. One predictive-control step takes 4.41 s with the full model as predictor and 0.14 s with the surrogate on this CPU (x86_64); the sampling time is 5 s. This is a timing on a general CPU, not a test on an embedded board.

## 3. Several noise seeds

![fig7_noise_seeds](results/noise_seeds/fig7_noise_seeds.png)

| 900 s closed loop                 | MPC + soft sensor, 10 seeds: mean ± s.d. (min to max) | PI + fixed Uf | MPC, nominal model |
|-----------------------------------|-------------------------------------------------------|---------------|--------------------|
| tracking RMSE [W]                 | 1.72 ± 0.00  (1.71 to 1.72)                           | 5.52          | 2.12               |
| max. temperature [K]              | 1100.0 ± 0.1  (1099.9 to 1100.2)                      | 1097.5        | 1100.2             |
| time above 1100 K [s]             | 0 ± 0  (0 to 0)                                       | 0             | 0                  |
| min. H2 fraction at TPB [-]       | 0.104 ± 0.003  (0.099 to 0.108)                       | 0.042         | 0.044              |
| time below the TPB limit [s]      | 0 ± 0  (0 to 0)                                       | 580           | 255                |
| electrical efficiency (LHV) [%]   | 32.6 ± 0.0  (32.5 to 32.7)                            | 38.4          | 34.3               |
| θ estimate, RMSE over the run [-] | 0.035 ± 0.005  (0.026 to 0.041)                       | –             | –                  |
| θ estimate, error at the end [-]  | 0.031 ± 0.021  (0.000 to 0.064)                       | –             | –                  |

The closed loop with the soft sensor was repeated with 10 seeds of the measurement noise (voltage 2 mV, temperature 1 K). PI control and predictive control with the nominal model use the true state, so their results do not depend on the seed and are listed once.

## What is simplified

- The plant is the full model with illustrative thermal and holdup parameters, not a real stack.
- Kinetics and anode geometry are fixed inputs from the other two thrusts (see `socmodels/inputs.py`).
- The estimator is an extended Kalman filter. Moving-horizon estimation is not included.
- Fuel-cell mode with hydrogen only. Electrolysis mode and a measured solar profile come next.
