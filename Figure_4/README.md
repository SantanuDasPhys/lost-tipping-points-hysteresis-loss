# Figure 4

This folder holds the code and results for **Figure 4**. The figure shows how spatial heterogeneity $\Delta$ and dispersal $D$ affect the **collapse** and **recovery** tipping points in the **insect outbreak model**.

## Folder structure

```
Figure_4/
├── fig_4a-e/        # panels (a–e): hysteresis loop and zoomed views at D = 1, Δ = 1
├── fig_4f-g/        # panels (f–g): abruptness heat maps over D and Δ
├── Fig_4a-e.pdf     # plot from fig_4a-e
├── DelD_io.pdf      # plot from fig_4f-g
├── Figure_4.svg     # final combined figure (Inkscape)
└── Figure_4.pdf     # final combined figure (Inkscape)
```

## Subfolders

| Folder | Panels | Content | Plot |
|--------|--------|---------|------|
| `fig_4a-e/` | (a–e) | Biomass $B(\alpha)$ under increasing and decreasing stress $\alpha$ at $D = 1$, $\Delta = 1$, with zoomed views and the rate $\lvert\partial B/\partial\alpha\rvert$ near collapse and recovery | `Fig_4a-e.pdf` |
| `fig_4f-g/` | (f–g) | Heat maps of the abruptness parameter for collapse and recovery over dispersal $D$ and spatial heterogeneity $\Delta$, normalized by the homogeneous reference $(\Delta = 0)$ | `DelD_io.pdf` |

Each subfolder has its own `README.md` with step-by-step instructions for running the simulation, the analysis and the plotting.
