# Figure S51

This folder holds the code for **Figure S51**. The figure shows the hysteresis loops of four ecological models under increasing environmental stochasticity $\sigma_e$, as the stress $\alpha$ is slowly increased and then decreased.

| Row | Model | Code | $\sigma_e$ values | Plotted quantity |
|-----|-------|------|-------------------|------------------|
| (a) | Desertification | `vd` | 0.0, 1.2, 2.0, 2.8 | Biomass |
| (b) | Grazing | `gz` | 0.00, 0.90, 1.80, 3.15 | Biomass |
| (c) | Insect outbreak | `io` | 0.0, 0.6, 1.5, 2.1 | Biomass |
| (d) | Lake pollution | `le` | 0.00, 0.30, 0.60, 0.90 | Water quality (= 1 / density) |

## Folder structure

```
Figure_S51/
├── hys_se_all.py    # Step 1: simulation of all four models
├── data_hys/        # simulation output (.npy files; not included, see below)
├── analysis.ipynb   # Step 2: plotting
└── graph/           # final figure (hys_se_all.pdf)
```

## Data availability

The simulation data files in `data_hys/` are **not included** in this repository because of their size. The final figure is included in `graph/`.

To reproduce the figure, run Steps 1 and 2 in order. If any data file is missing, `analysis.ipynb` lists the missing files and does not produce or overwrite the figure.

The simulation uses unseeded random streams, so each rerun generates new stochastic realizations. The resulting hysteresis curves may differ from those in the PDF included in this repository.

## Requirements

- Python 3 with NumPy, SciPy and Matplotlib
- JupyterLab
- A LaTeX installation (the plots use LaTeX text)
- **A machine with 16 processors** (set `N_PROCS` in `hys_se_all.py` to match your machine)
- About 300 MB of free disk space

## How to run

Run every step from inside the `Figure_S51` folder:

```bash
cd Figure_S51
```

### Step 1: Run the simulation

From the terminal, run:

```bash
python3 hys_se_all.py
```

This runs 4 realizations for every model and every $\sigma_e$ value. To run only some of the models, list them:

```bash
python3 hys_se_all.py vd le
```

The output is saved in the **`data_hys/`** folder (the script creates it if needed), two files per model and $\sigma_e$:

```
dent_i_{model}_L256_se{σ_e}.npy   # increasing stress
dent_d_{model}_L256_se{σ_e}.npy   # decreasing stress
```

> ⚠️ **Note:** this step takes a long time to run.

### Step 2: Make the figure

Open `analysis.ipynb` in JupyterLab and run it:

```bash
jupyter-lab
```

The figure is saved as **`graph/hys_se_all.pdf`**. Increasing stress is shown as solid red lines and decreasing stress as dashed blue lines, for all 4 realizations.

## Summary

| Step | File | Run with | Output |
|------|------|----------|--------|
| 1 | `hys_se_all.py` | `python3 hys_se_all.py` | `data_hys/` |
| 2 | `analysis.ipynb` | JupyterLab | `graph/hys_se_all.pdf` |
