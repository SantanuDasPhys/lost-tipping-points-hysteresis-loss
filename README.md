# Lost tipping points

Code, selected simulation data, analysis notebooks, and figures for the manuscript *Lost tipping points: multiple pathways to hysteresis loss under stochasticity and spatial heterogeneity*.

The study examines how demographic and environmental stochasticity, spatial heterogeneity, and dispersal affect hysteresis and tipping points in four ecological models of desertification, grazing, insect outbreaks, and lake eutrophication.

## Setup

Download and extract the repository or clone it. Keep the folder structure intact because the notebooks use paths relative to their working folders.

The local environment uses Python (3.12.3), NumPy (2.3.0), SciPy (1.15.3), Matplotlib (3.10.3), and JupyterLab (4.4.3). Install the Python packages in your environment.

```bash
python3 -m pip install numpy scipy matplotlib jupyterlab
```

Install a system LaTeX distribution if you plan to regenerate plots that use Matplotlib's LaTeX text rendering. Launch JupyterLab from the repository directory with `jupyter lab`, then open the notebook specified below and run its cells in order. Run simulation scripts from the figure or panel directory specified in its README.

## Figure workflows

Each link opens the instructions for the corresponding figure or panel. The last column gives the first step for regenerating plots.

| Figure | What it shows | How to regenerate the plots |
| --- | --- | --- |
| [4a–e](Figure_4/fig_4a-e/README.md) | Hysteresis and zoomed views of collapse and recovery in the insect outbreak model | Run `io_anaysis.ipynb` using the included simulation output. |
| [4f–g](Figure_4/fig_4f-g/README.md) | Collapse and recovery abruptness across dispersal and spatial heterogeneity | Run `io_delta_heatmap.ipynb` using the included processed results. |
| [5](Figure_5/README.md) | Degradation and restoration-gap indices under paired drivers in the lake eutrophication model | Run `sddel.ipynb` in [`le_sddel`](Figure_5/le_sddel/README.md), `sedel.ipynb` in [`le_sedel`](Figure_5/le_sedel/README.md), and `sdse.ipynb` in [`le_sdse`](Figure_5/le_sdse/README.md) using the included index files. |
| [S31](Figure_S31/README.md) | How the degradation and restoration-gap indices are calculated | Follow the documented workflow, starting with `vd_sd_del.py`, then run `analysis.ipynb`. |
| [S41](Figure_S41/README.md) | Hysteresis under demographic stochasticity in four models | Run `hys_sd_all.py`, then `analysis.ipynb`. |
| [S51](Figure_S51/README.md) | Hysteresis under environmental stochasticity in four models | Run `hys_se_all.py`, then `analysis.ipynb`. |
| [S61](Figure_S61/README.md) | Hysteresis under spatial heterogeneity in four models | Run `hys_del_all.py`, then `analysis.ipynb`. |
| [S62](Figure_S62/README.md) | Effects of dispersal and spatial heterogeneity on tipping points in the insect outbreak model | Run `analysis.ipynb` using the included simulation output. |
| [S63](Figure_S63/README.md) | Collapse abruptness across dispersal and spatial heterogeneity in the desertification model | Run `plot.ipynb` using the included processed results. |
| [S813](Figure_S813/README.md) | Degradation index across environmental stochasticity and spatial heterogeneity in the lake eutrophication model | Run `sedel.ipynb` using the included index files. |

The combined layouts for Figures 4 and 5 are available as PDF and editable SVG files in their figure folders. The plotting notebooks generate the component plots, which were assembled in Inkscape.

## Simulation data and full reruns

Raw simulation outputs are omitted for several workflows because of their size. Where processed results are included, the plotting notebooks can regenerate the component plots directly. See the linked READMEs for the full simulation and analysis steps, processor settings, and storage needs. For example, full reruns can generate about 9 GB of raw output for Figure S813 and about 35 GB for Figure S63.

Use a fresh working copy for full reruns and follow the figure-specific instructions for existing outputs. Some scripts overwrite files, and some analysis notebooks append rows to existing index files.

## License

See [LICENSE](LICENSE) for the MIT license.
