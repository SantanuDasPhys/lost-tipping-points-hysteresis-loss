# fig_4f-g

This folder holds the code for **Figure 4(f–g)**. The figure shows the **abruptness** of the **collapse** and **recovery** tipping points in the **insect outbreak model** as heat maps over the plane of dispersal $D$ and spatial heterogeneity $\Delta$.

## Folder structure

```
fig_4f-g/
├── io_del.py              # Step 1: simulation (needs 32 processors)
├── data_hys/              # simulation output (.npy files; not included, see below)
├── analysis_1.ipynb       # Step 2: computes the maximum rate |∂B/∂α| for each (D, Δ)
├── analysis_2.ipynb       # Step 3: averages over realizations, normalizes by the Δ = 0 reference
├── analysis/              # processed results
├── io_delta_heatmap.ipynb # Step 4: plotting
└── graph/                 # final figure (DelD_io.pdf)
```

## Data availability

The simulation data files in `data_hys/` are **not included** in this repository because they take up a very large amount of disk space (tens of GB). They were deleted after the analysis had been run.

The processed files in `analysis/` **are included**. This means you can:

- **Reproduce the figure only:** skip Steps 1–3 and run **Step 4** (`io_delta_heatmap.ipynb`) directly.
- **Reproduce everything from scratch:** run Steps 1–4 in order. Step 1 regenerates the data in `data_hys/`.

## Requirements

- Python 3 with NumPy, SciPy and Matplotlib
- JupyterLab
- A LaTeX installation (the plots use LaTeX text)
- **A machine with 32 processors**
- **Tens of GB of free disk space** (only to re-run Step 1)

## How to run

Run every step from inside the `fig_4f-g` folder:

```bash
cd fig_4f-g
```

### Step 1: Run the simulation

From the terminal, run:

```bash
python3 io_del.py
```

- The stress $\alpha$ is swept up and then back down for every combination of $D$ ($0$ to $5$) and $\Delta$ ($0$ to $0.4$).
- The code uses **32 processors**.
- The output is saved in the **`data_hys/`** folder (the script creates it if needed).

> ⚠️ **Note:** this step writes a very large number of data files (tens of GB) and takes a long time to run.

### Step 2: Compute the maximum rate of change

Open `analysis_1.ipynb` in JupyterLab and run it:

```bash
jupyter-lab
```

For every $(D, \Delta)$ pair, this finds the maximum of $|\partial B / \partial \alpha|$ for each realization, for both the increasing and the decreasing stress branches. It saves:

```
analysis/dent_i_L128.npy   # increasing stress (collapse)
analysis/dent_d_L128.npy   # decreasing stress (recovery)
```

> **Note:** if `data_hys/` is empty, this step writes nothing and leaves the files in `analysis/` unchanged.

### Step 3: Average and normalize

Open `analysis_2.ipynb` in JupyterLab and run it.

For each branch, this averages the peak heights over the 16 realizations and normalizes them by the homogeneous reference $(\Delta = 0)$. The result, which lies in $[0, 1]$, is the **abruptness parameter**. It saves:

```
analysis/dent_if_L128.npy   # collapse
analysis/dent_df_L128.npy   # recovery
```

### Step 4: Make the figure

Open `io_delta_heatmap.ipynb` in JupyterLab and run it.

The figure is saved as **`graph/DelD_io.pdf`**. It has two panels:

- **(f)** abruptness of the collapse tipping point;
- **(g)** abruptness of the recovery tipping point.

## Summary

| Step | File | Run with | Output |
|------|------|----------|--------|
| 1 | `io_del.py` | `python3 io_del.py` | `data_hys/` (very large) |
| 2 | `analysis_1.ipynb` | JupyterLab | `analysis/dent_i_L128.npy`, `analysis/dent_d_L128.npy` |
| 3 | `analysis_2.ipynb` | JupyterLab | `analysis/dent_if_L128.npy`, `analysis/dent_df_L128.npy` |
| 4 | `io_delta_heatmap.ipynb` | JupyterLab | `graph/DelD_io.pdf` |
