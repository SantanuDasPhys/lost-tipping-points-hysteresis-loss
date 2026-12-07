# Figure S63

This folder holds the code for **Figure S63**. The figure shows heat maps of the **abruptness parameter** of the collapse tipping point in the **desertification model**, over the plane of dispersal $D$ and spatial heterogeneity $\Delta$.

- **(a)** one realization, on the full grid of $D \in [0, 5]$ and $\Delta \in [0, 0.4]$;
- **(b)** the average over 16 realizations, normalized to $[0, 1]$ and smoothed with a Gaussian filter;
- **(c)** the same as (b), with isoclines at $0.1, 0.2, \dots, 0.9$.

## Folder structure

```
Figure_S63/
├── vd_del_D_forward.py   # Step 1: simulation, increasing stress only (needs 16 processors)
├── data_hys/             # simulation output (.npy files; not included, see below)
├── analysis_1.ipynb      # Step 2: maximum rate |∂B/∂α| for each (D, Δ) and realization
├── analysis_2.ipynb      # Step 3: average over realizations and normalize
├── analysis/             # processed results
├── plot.ipynb            # Step 4: plotting
└── graph/                # final figure (Figure_S63.pdf)
```

## Data availability

The simulation data files in `data_hys/` are **not included** in this repository because they take up a very large amount of disk space (about 35 GB). They were deleted after the analysis had been run.

The processed files in `analysis/` **are included**. This means you can:

- **Reproduce the figure only:** skip Steps 1–3 and run **Step 4** (`plot.ipynb`) directly.
- **Reproduce everything from scratch:** run Steps 1–4 in order. Step 1 regenerates the data in `data_hys/`.

## Requirements

- Python 3 with NumPy, SciPy and Matplotlib
- JupyterLab
- A LaTeX installation (the plots use LaTeX text)
- **A machine with 16 processors**
- **About 35 GB of free disk space** (only to re-run Step 1)

## How to run

Run every step from inside the `Figure_S63` folder:

```bash
cd Figure_S63
```

### Step 1: Run the simulation

From the terminal, run:

```bash
python3 vd_del_D_forward.py
```

- The stress $\alpha$ is increased slowly from $-0.5$ to $2.0$ for every combination of $D$ ($0$ to $5$) and $\Delta$ ($0$ to $0.4$), with 16 realizations each.
- The code uses **16 processors**.
- The output is saved in the **`data_hys/`** folder (the script creates it if needed), one file per $(D, \Delta)$ pair:

```
dent_i_L128_d{D}_del{Δ}.npy
```

> ⚠️ **Note:** this step writes a very large number of data files (about 35 GB) and takes a long time to run.

### Step 2: Compute the maximum rate of change

Open `analysis_1.ipynb` in JupyterLab and run it:

```bash
jupyter-lab
```

For every $(D, \Delta)$ pair, this finds the maximum of $\lvert\partial B / \partial \alpha\rvert$ for each realization. It saves:

```
analysis/dent_i_L128.npy
```

> **Note:** if `data_hys/` is empty, this step writes nothing and leaves the file in `analysis/` unchanged.

### Step 3: Average and normalize

Open `analysis_2.ipynb` in JupyterLab and run it.

This averages over the 16 realizations and normalizes the result to $[0, 1]$ (the **abruptness parameter**). It saves:

```
analysis/dent_if_L128.npy
```

### Step 4: Make the figure

Open `plot.ipynb` in JupyterLab and run it.

The figure is saved as **`graph/Figure_S63.pdf`**.

## Summary

| Step | File | Run with | Output |
|------|------|----------|--------|
| 1 | `vd_del_D_forward.py` | `python3 vd_del_D_forward.py` | `data_hys/` (very large) |
| 2 | `analysis_1.ipynb` | JupyterLab | `analysis/dent_i_L128.npy` |
| 3 | `analysis_2.ipynb` | JupyterLab | `analysis/dent_if_L128.npy` |
| 4 | `plot.ipynb` | JupyterLab | `graph/Figure_S63.pdf` |
