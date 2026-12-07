# Figure S41

This folder holds the code for **Figure S41**. The figure shows the hysteresis loops of four ecological models under increasing demographic stochasticity $\sigma_d$, as the stress $\alpha$ is slowly increased and then decreased.

| Row | Model | Code | $\sigma_d$ values | Plotted quantity |
|-----|-------|------|-------------------|------------------|
| (a) | Desertification | `vd` | 0.0, 0.6, 1.2, 1.8 | Biomass |
| (b) | Grazing | `gz` | 0.0, 1.4, 2.8, 4.2 | Biomass |
| (c) | Insect outbreak | `io` | 0.0, 1.4, 2.8, 4.2 | Biomass |
| (d) | Lake pollution | `le` | 0.0, 0.2, 0.4, 0.7 | Water quality (= 1 / density) |

## Folder structure

```
Figure_S41/
├── hys_sd_all.py    # Step 1: simulation of all four models
├── data_hys/        # simulation output (.npy files; not included, see below)
├── analysis.ipynb   # Step 2: plotting
└── graph/           # final figure (hys_sd_all.pdf)
```

## Data availability

The simulation data files in `data_hys/` are **not included** in this repository because of their size. The final figure is included in `graph/`.

To reproduce the figure, run Steps 1 and 2 in order. If any data file is missing, `analysis.ipynb` lists the missing files and does not produce or overwrite the figure.

The simulation uses unseeded random streams, so each rerun generates new stochastic realizations. The resulting hysteresis curves may differ from those in the PDF included in this repository.

## Requirements

- Python 3 with NumPy, SciPy and Matplotlib
- JupyterLab
- A LaTeX installation (the plots use LaTeX text)
- **A machine with 16 processors** (set `N_PROCS` in `hys_sd_all.py` to match your machine)
- About 300 MB of free disk space

## How to run

Run every step from inside the `Figure_S41` folder:

```bash
cd Figure_S41
```

### Step 1: Run the simulation

From the terminal, run:

```bash
python3 hys_sd_all.py
```

This runs 4 realizations for every model and every $\sigma_d$ value. To run only some of the models, list them:

```bash
python3 hys_sd_all.py vd le
```

The output is saved in the **`data_hys/`** folder (the script creates it if needed), two files per model and $\sigma_d$:

```
dent_i_{model}_L256_sd{σ_d}.npy   # increasing stress
dent_d_{model}_L256_sd{σ_d}.npy   # decreasing stress
```

> ⚠️ **Note:** this step takes a long time to run.

### Step 2: Make the figure

Open `analysis.ipynb` in JupyterLab and run it:

```bash
jupyter-lab
```

The figure is saved as **`graph/hys_sd_all.pdf`**. Increasing stress is shown as solid red lines and decreasing stress as dashed blue lines, for all 4 realizations.

## Summary

| Step | File | Run with | Output |
|------|------|----------|--------|
| 1 | `hys_sd_all.py` | `python3 hys_sd_all.py` | `data_hys/` |
| 2 | `analysis.ipynb` | JupyterLab | `graph/hys_sd_all.pdf` |
