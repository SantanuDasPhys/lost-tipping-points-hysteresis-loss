# fig_4a-e

This folder holds the code for **Figure 4(a–e)**. The figure shows the hysteresis loop of biomass $B$ as the stress $\alpha$ is slowly increased and then decreased, for $D = 1.0$ and $\Delta = 1.0$, together with zoomed views of the **collapse** and **recovery** transitions.

## Folder structure

```
fig_4a-e/
├── io_del.py           # Step 1: simulation
├── data_hys/           # simulation output (.npy files; included)
├── io_anaysis.ipynb    # Step 2: plotting
└── graph/              # final figure (Fig_4a-e.pdf)
```

## Data availability

The simulation output in `data_hys/` **is included** in this repository (it is small). You can:

- **Reproduce the figure only:** skip Step 1 and run **Step 2** (`io_anaysis.ipynb`) directly.
- **Reproduce everything from scratch:** run Steps 1 and 2 in order. Step 1 overwrites the files in `data_hys/`.

## Requirements

- Python 3 with NumPy, SciPy and Matplotlib
- JupyterLab
- A LaTeX installation (the plots use LaTeX text)

## How to run

Run every step from inside the `fig_4a-e` folder:

```bash
cd fig_4a-e
```

### Step 1: Run the simulation

From the terminal, run:

```bash
python3 io_del.py
```

This runs 4 realizations for $D = 1.0$ and $\Delta = 1.0$, sweeping the stress $\alpha$ up and then back down. The output is saved in the **`data_hys/`** folder (the script creates it if needed):

```
dent_i_L128_d1.00_del1.000.npy   # increasing stress
dent_d_L128_d1.00_del1.000.npy   # decreasing stress
```

### Step 2: Make the figure

Open `io_anaysis.ipynb` in JupyterLab and run it:

```bash
jupyter-lab
```

The figure is saved as **`graph/Fig_4a-e.pdf`**. It has five panels:

- **(a)** the full hysteresis loop of biomass $B(\alpha)$;
- **(b)** and **(c)** zoomed views of the collapse and recovery transitions;
- **(d)** and **(e)** the rate of change $|\partial B / \partial \alpha|$ near collapse and recovery.

## Summary

| Step | File | Run with | Output |
|------|------|----------|--------|
| 1 | `io_del.py` | `python3 io_del.py` | `data_hys/` |
| 2 | `io_anaysis.ipynb` | JupyterLab | `graph/Fig_4a-e.pdf` |
