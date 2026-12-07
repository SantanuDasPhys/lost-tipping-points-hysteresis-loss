# le_sdse

This folder holds the code that computes the **degradation** and **restoration-gap** indices for all combinations of $\sigma_d$ (demographic stochasticity) and $\sigma_e$ (environmental stochasticity), and then plots them.

## Folder structure

```
le_sdse/
├── input.ipynb      # Step 1: creates input.txt
├── input.txt        # list of (σ_d, σ_e) pairs
├── le_sd_se.py      # Step 2: main simulation (needs 16 processors)
├── data_hys/        # simulation output (.npy files; not included, see below)
├── analysis.ipynb   # Step 3: computes the indices
├── analysis/        # index files
├── sdse.ipynb       # Step 4: plotting
└── graph/           # final figure
```

## Data availability

The simulation data files in `data_hys/` are **not included** in this repository because they take up a lot of disk space. They were deleted after `analysis.ipynb` had been run.

The index files that `analysis.ipynb` produced **are included** in the `analysis/` folder. This means you can:

- **Reproduce the figure only:** skip Steps 1–3 and run **Step 4** (`sdse.ipynb`) directly.
- **Reproduce everything from scratch:** run Steps 1–4 in order. Step 2 regenerates the data in `data_hys/`.

## Requirements

- Python 3 with NumPy, SciPy and Matplotlib
- JupyterLab
- A LaTeX installation with the `amsmath` package (the plots use LaTeX text)
- **A machine with 16 processors**
- **A large amount of free disk space** for the simulation output

## How to run

Run every step from inside the `le_sdse` folder:

```bash
cd le_sdse
```

### Step 1: Create the input parameters

Open `input.ipynb` in JupyterLab and run all cells:

```bash
jupyter-lab
```

This creates **`input.txt`**, which lists every $(\sigma_d, \sigma_e)$ combination.

### Step 2: Run the simulation

From the terminal, run:

```bash
mkdir -p data_hys
python3 le_sd_se.py
```

- The code uses **16 processors**.
- The output is saved in the **`data_hys/`** folder.

> ⚠️ **Note:** this step writes a very large number of data files. Check that you have enough free disk space before you start.

### Step 3: Compute the indices

Open `analysis.ipynb` in JupyterLab and run all cells.

This computes the **degradation** and **restoration-gap** indices for every combination of $\sigma_d$ and $\sigma_e$. The results are saved in the **`analysis/`** folder.

> **Note:** the notebook adds rows to the end of the existing files. If you are regenerating the results, first delete the files already in `analysis/` (including the ones provided in this repository). Otherwise the rows will be duplicated.

### Step 4: Make the figure

Open `sdse.ipynb` in JupyterLab and run all cells.

The figure is saved as **`graph/RGI_DI_lesdse.pdf`**.

## Summary

| Step | File | Run with | Output |
|------|------|----------|--------|
| 1 | `input.ipynb` | JupyterLab | `input.txt` |
| 2 | `le_sd_se.py` | `python3 le_sd_se.py` | `data_hys/` (large) |
| 3 | `analysis.ipynb` | JupyterLab | `analysis/` |
| 4 | `sdse.ipynb` | JupyterLab | `graph/` |
