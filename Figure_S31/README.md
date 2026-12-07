# Figure S31

This folder holds the code for **Figure S31**. The figure shows how the **degradation index** and the **restoration-gap index** are computed from the hysteresis loop of biomass $B(\alpha)$ in the **desertification model**.

It shows three cases:

| Panel | $\sigma_d$ (demographic stochasticity) | $\Delta$ (spatial heterogeneity) |
|-------|------------|----------|
| (a) | 0.0 | 0.0 |
| (b) | 1.0 | 0.0 |
| (c) | 0.0 | 9.0 |

In each panel, the deterioration branch (increasing $\alpha$) is shown in red and the recovery branch (decreasing $\alpha$) in blue. The degradation index is marked by the violet dashed **vertical** line, and the restoration-gap index by the green dashed **horizontal** line.

## Folder structure

```
Figure_S31/
├── vd_sd_del.py     # Step 1: simulation of the three cases
├── data_hys/        # simulation output (.npy files)
├── analysis.ipynb   # Step 2: computes the indices and makes the plot
└── graph/           # final figure (Figure_S31.pdf)
```

## Requirements

- Python 3 with NumPy, SciPy and Matplotlib
- JupyterLab
- A LaTeX installation (the plots use LaTeX text)
- A machine with 12 processors

## How to run

Run every step from inside the `Figure_S31` folder:

```bash
cd Figure_S31
```

### Step 1: Run the simulation

From the terminal, run:

```bash
mkdir -p data_hys
python3 vd_sd_del.py
```

This runs 4 realizations for each of the three $(\sigma_d, \Delta)$ cases. The output is saved in the **`data_hys/`** folder, two files per case:

```
dent_i_sd{σ_d}_del{Δ}.npy   # increasing stress (deterioration)
dent_d_sd{σ_d}_del{Δ}.npy   # decreasing stress (recovery)
```

### Step 2: Make the figure

Open `analysis.ipynb` in JupyterLab and run it:

```bash
jupyter-lab
```

For each case, this takes the first realization, computes the degradation and restoration-gap indices, and draws them on the hysteresis loop. The figure is saved as **`graph/computation_DIRGI.pdf`**.

## Summary

| Step | File | Run with | Output |
|------|------|----------|--------|
| 1 | `vd_sd_del.py` | `python3 vd_sd_del.py` | `data_hys/` |
| 2 | `analysis.ipynb` | JupyterLab | `graph/Figure_S31.pdf` |
