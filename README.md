# A soft sensor and predictive controller for a solid oxide cell

Thrust 3 of the research plan; it builds on [sofc-rnn-mpc](https://github.com/ramakrishnan108/sofc-rnn-mpc). Working code, not a paper.

**Summary.** A reduced model (two balances plus a small neural network) and an extended Kalman filter estimate the hidden states of a cell from voltage and temperature only. The filter follows a hidden rise in anode tortuosity from 1.0 to 1.5 within 0.04. In a 900 s load-following run with that degradation, predictive control with the soft sensor spends 0 s below the hydrogen limit at the reaction zone, against 255 s for the same controller with a nominal model and 580 s for PI control. Over 10 noise seeds it spends 0 s below that limit in every seed, and its tracking error is 1.72 ± 0.00 W. All results are simulations.

📄 **Report:** [`report.md`](report.md) · [`report.pdf`](report.pdf) · `report.html` (figures inside the file)

![main figure](results/control/fig6_control.png)

| 900 s closed loop               | PI + fixed Uf | MPC, nominal model | MPC + soft sensor |
|---------------------------------|---------------|--------------------|-------------------|
| tracking RMSE [W]               | 5.52          | 2.12               | 1.72              |
| max. temperature [K]            | 1097.5        | 1100.2             | 1100.2            |
| time above 1100 K [s]           | 0             | 0                  | 0                 |
| min. H2 fraction at TPB [-]     | 0.042         | 0.044              | 0.108             |
| time below the TPB limit [s]    | 580           | 255                | 0                 |
| electrical efficiency (LHV) [%] | 38.4          | 34.3               | 32.6              |
| controller time per step [ms]   | 0.2           | 164.4              | 204.4             |

## Quick start

```bash
pip install -r requirements.txt
python run_all.py            # every step in order, then the report
```

Each step is a plain script and can also be run on its own, in order:

| Script | What it does | Time on a laptop CPU |
|---|---|---|
| `01_soft_sensor.py` | neural surrogate of the full model; Kalman filter on voltage and temperature with hidden degradation | under 1 min |
| `02_control.py` | PI control, MPC with a nominal model, MPC with the soft sensor | about 1.5 min |
| `03_noise_seeds.py` | the soft-sensor closed loop over ten noise seeds | about 6 min |
| `04_report.py` | report.md and report.html | seconds |

`python run_all.py --from N` starts at step N and keeps the earlier results; `--only N` runs one step.
Results are written to `results/<step>/` (`results.json`, `arrays.npz`, figures, `table.md`).

## Repository

```
NN_*.py          the steps, run in order
run_all.py       runs the steps
socmodels/       model code used by the steps (constants, transport, kinetics, cell, dynamics, surrogate, estimator, control, models, inputs, results, report)
results/         numbers, arrays, figures and tables of each step
report.md/.pdf   short report built from the results
```

The `socmodels` folder is shared with the other repositories of this plan; each repository carries the modules it needs.

## Limits

See "What is simplified" at the end of `report.md`. In short: the kinetic mechanism is Cantera's example file, the 3-D structure is synthetic, and no experimental data are used. The numbers show that the methods run and what they can rank. They are not statements about a real cell. The predictive-control results can differ by a few seconds or millivolts between computers, because the optimiser amplifies round-off.

## Next steps

- Electrolysis mode under a measured solar profile; moving-horizon estimation.
- Real-time test on an embedded board.

## Related repositories

- [soc-chain](https://github.com/ramakrishnan108/soc-chain)
- [porous-electrode-transport](https://github.com/ramakrishnan108/porous-electrode-transport)
- [beyond-butler-volmer](https://github.com/ramakrishnan108/beyond-butler-volmer)
- [sofc-rnn-mpc](https://github.com/ramakrishnan108/sofc-rnn-mpc)

## Author

P Ramakrishnan — PhD (Chemical Engineering), NIT Rourkela. The implementation was developed with AI-assisted coding.

MIT License.
