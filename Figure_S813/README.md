# Figure S813

This folder holds the code for **Figure S813**. The figure shows heat maps of the **degradation index** in the **lake pollution model** over the plane of environmental stochasticity $\sigma_e$ and spatial heterogeneity $\Delta$.

- **(a)** one realization, on the full grid of $\sigma_e \in [0, 1]$ and $\Delta \in [0, 2.25]$;
- **(b)** the mean of 4 realizations, normalized to $[0, 1]$, with isoclines at $0.1, 0.2, \dots, 0.9$;
- **(c)** the same as (b) after smoothing and cubic interpolation, giving a gap-free surface with clearer isoclines.

## Folder structure

```
Figure_S813/
├── input.ipynb      # Step 1: creates input.txt
├── input.txt        # list of (σ_e, Δ) pairs
├── le_se_del.py     # Step 2: main simulation (needs 16 processors)
├── data_hys/        # simulation output (.npy files; not included, see below)
├── analysis.ipynb   # Step 3: computes the indices
├── analysis/        # index files
├── sedel.ipynb      # Step 4: plotting
└── graph/           # final figure (DI_lesedel.pdf)
```

## Data availability

The simulation data files in `data_hys/` are **not included** in this repository because they take up a lot of space (about 9 GB). They were deleted after `analysis.ipynb` had been run.

The index files that `analysis.ipynb` produced **are included** in the `analysis/` folder. This means you can:

- **Reproduce the figure only:** skip Steps 1–3 and run **Step 4** (`sedel.ipynb`) directly.
- **Reproduce everything from scratch:** run Steps 1–4 in order. Step 2 regenerates the data in `data_hys/`.

## Requirements

- Python 3 with NumPy, SciPy and Matplotlib
- JupyterLab
- A LaTeX installation (the plots use LaTeX text)
- **A machine with 16 processors**
- **About 9–10 GB of free disk space**

## How to run

Run every step from inside the `Figure_S813` folder:

```bash
cd Figure_S813
```

### Step 1: Create the input parameters

Open `input.ipynb` in JupyterLab and run all cells:

```bash
jupyter-lab
```

This creates **`input.txt`**, which lists every $(\sigma_e, \Delta)$ combination ($\sigma_e$ from 0 to 1.0, $\Delta$ from 0 to 2.25).

### Step 2: Run the simulation

From the terminal, run:

```bash
mkdir -p data_hys
python3 le_se_del.py
```

- The code uses **16 processors**.
- The output is saved in the **`data_hys/`** folder.

> ⚠️ **Note:** this step writes a very large number of data files (about 9 GB). Check that you have enough free disk space before you start.

### Step 3: Compute the indices

Open `analysis.ipynb` in JupyterLab and run all cells.

This computes the **degradation** and **restoration-gap** indices for every combination of $\sigma_e$ and $\Delta$. The results are saved in the **`analysis/`** folder.

> **Note:** the notebook adds rows to the end of the existing files. If you are regenerating the results, first delete the files already in `analysis/` (including the ones provided in this repository). Otherwise the rows will be duplicated. If `data_hys/` is empty, the notebook writes nothing.

### Step 4: Make the figure

Open `sedel.ipynb` in JupyterLab and run all cells.

The figure is saved as **`graph/DI_lesedel.pdf`**.

## Summary

| Step | File | Run with | Output |
|------|------|----------|--------|
| 1 | `input.ipynb` | JupyterLab | `input.txt` |
| 2 | `le_se_del.py` | `python3 le_se_del.py` | `data_hys/` (large) |
| 3 | `analysis.ipynb` | JupyterLab | `analysis/` |
| 4 | `sedel.ipynb` | JupyterLab | `graph/DI_lesedel.pdf` |
