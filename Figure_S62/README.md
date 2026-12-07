# Figure S62

This folder holds the code for **Figure S62**. The figure shows how dispersal $D$ and spatial heterogeneity $\Delta$ affect the **collapse** and **recovery** tipping points in the **insect outbreak model**, for four combinations of $(D, \Delta)$:

| Panel | $D$ | $\Delta$ |
|-------|-----|----------|
| (a) | 0.0 | 0.0 |
| (b) | 0.1 | 2.0 |
| (c) | 2.0 | 0.1 |
| (d) | 2.0 | 2.0 |

Each panel shows:
- the hysteresis loop of biomass $B(\alpha)$ under increasing stress (red) and decreasing stress (blue);
- zoomed views of the collapse and recovery transitions;
- the rate of change $\lvert\partial B/\partial\alpha\rvert$ near collapse and recovery (log scale). The mean peak height is shown in the top-right corner, and the abruptness parameter, normalized by the homogeneous reference $(D, \Delta) = (0, 0)$ in panel (a), is shown in bold at the bottom.

## Folder structure

```
Figure_S62/
├── io_del.py        # Step 1: simulation of the four (D, Δ) cases
├── data_hys/        # simulation output (.npy files; included)
├── analysis.ipynb   # Step 2: plotting
└── graph/           # final figure (S_62.pdf)
```

## Data availability

The simulation output in `data_hys/` **is included** in this repository (it is small). You can:

- **Reproduce the figure only:** skip Step 1 and run **Step 2** (`analysis.ipynb`) directly.
- **Reproduce everything from scratch:** run Steps 1 and 2 in order. Step 1 overwrites the files in `data_hys/`.

## Requirements

- Python 3 with NumPy, SciPy and Matplotlib
- JupyterLab
- A LaTeX installation (the plots use LaTeX text)
- A machine with 12 processors

## How to run

Run every step from inside the `Figure_S62` folder:

```bash
cd Figure_S62
```

### Step 1: Run the simulation

From the terminal, run:

```bash
python3 io_del.py
```

This runs 4 realizations for each of the four $(D, \Delta)$ cases, sweeping the stress $\alpha$ up and then back down. The output is saved in the **`data_hys/`** folder (the script creates it if needed), two files per case:

```
dent_i_L128_d{D}_del{Δ}.npy   # increasing stress
dent_d_L128_d{D}_del{Δ}.npy   # decreasing stress
```

### Step 2: Make the figure

Open `analysis.ipynb` in JupyterLab and run it:

```bash
jupyter-lab
```

The figure is saved as **`graph/S_62.pdf`**.

## Summary

| Step | File | Run with | Output |
|------|------|----------|--------|
| 1 | `io_del.py` | `python3 io_del.py` | `data_hys/` |
| 2 | `analysis.ipynb` | JupyterLab | `graph/S_62.pdf` |
