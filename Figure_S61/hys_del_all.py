"""
Hysteresis sweeps under spatial heterogeneity (Delta) for four models:

    vd : vegetation (desertification)
    gz : grazing
    io : insect outbreak
    le : lake eutrophication

For every model and every Delta, the stress parameter alpha is swept slowly up
(increasing branch) and then back down (decreasing branch) on an L x L lattice with
diffusion, for N_RES independent realizations.

Spatial heterogeneity: the stress varies from site to site,
    alpha(x) = alpha + Delta * eta(x),   eta(x) ~ Uniform(-0.5, 0.5),
where eta is a fixed random field (no noise in time). In every realization, one
field is drawn and used for both the increasing and the decreasing branch, so
stress goes up and down on the same landscape.

Output (in data_hys/), one pair of files per (model, Delta):
    dent_i_{model}_L{L}_del{Delta}.npy   # increasing alpha
    dent_d_{model}_L{L}_del{Delta}.npy   # decreasing alpha
Each array has shape (NT, N_RES + 1): column 0 = alpha, columns 1..N_RES = mean density.

Usage:
    python3 hys_del_all.py             # run all four models
    python3 hys_del_all.py vd le       # run only the listed models
"""

import os
import sys
import time
from collections import defaultdict
from multiprocessing import Pool

import numpy as np
from scipy.fft import fft2, ifft2, fftshift

# =====================================================================
# General settings
# =====================================================================
OUT_DIR = "data_hys"
N_RES = 4       # realizations per (model, Delta)
N_PROCS = 16    # parallel processes


# =====================================================================
# Model right-hand sides  f(u, alpha)
# =====================================================================
def rhs_vd(u, a, p):
    # Vegetation: -alpha*u + b*u^2 - c*u^3
    return -a * u + p["b"] * u**2 - p["c"] * u**3


def rhs_gz(u, a, p):
    # Grazing: r*u - r*u^2/K0 - alpha*u/(del_n + u)
    return p["r"] * u - p["r"] * u**2 / p["K0"] - a * u / (p["del_n"] + u)


def rhs_io(u, a, p):
    # Insect outbreak: r*u - r*u^2/K0 - alpha*u^2/(del_n^2 + u^2)
    return p["r"] * u - p["r"] * u**2 / p["K0"] - a * u**2 / (p["del_n"]**2 + u**2)


def rhs_le(u, a, p):
    # Lake eutrophication: alpha - b*u + c*u^p/(del_n^p + u^p)
    q = p["p"]
    return a - p["b"] * u + p["c"] * u**q / (p["del_n"]**q + u**q)


RHS = {"vd": rhs_vd, "gz": rhs_gz, "io": rhs_io, "le": rhs_le}


# =====================================================================
# Model settings
#   mig_inc / mig_dec: small immigration term added on the increasing /
#   decreasing branch (as in the original single-model scripts)
# =====================================================================
MODELS = {
    "vd": {
        "params": {"b": 2, "c": 1},
        "del_values": [0.0, 2.4, 6.0, 8.4],
        "a_min": -0.8, "a_max": 3.0, "epsilon": 1e-5,
        "D": 1.0, "dt": 0.05, "L": 2**8, "ic": 1.0,
        "mig_inc": 0.0, "mig_dec": 1e-5,
    },
    "gz": {
        "params": {"r": 1, "K0": 10, "del_n": 0.5},
        "del_values": [0.0, 3.2, 8.0, 11.2],
        "a_min": -0.5, "a_max": 3.6, "epsilon": 1e-5,
        "D": 1.0, "dt": 0.05, "L": 2**8, "ic": 10.0,
        "mig_inc": 0.0, "mig_dec": 1e-5,
    },
    "io": {
        "params": {"r": 1, "K0": 10, "del_n": 0.5},
        "del_values": [0.0, 3.2, 8.0, 11.2],
        "a_min": -0.5, "a_max": 3.6, "epsilon": 1e-5,
        "D": 1.0, "dt": 0.1, "L": 2**8, "ic": 10.0,
        "mig_inc": 0.0, "mig_dec": 1e-5,
    },
    "le": {
        "params": {"b": 1, "c": 1, "del_n": 1, "p": 10},
        "del_values": [0.0, 1.0, 2.0, 3.0],
        "a_min": 0.0, "a_max": 1.0, "epsilon": 1e-5,
        "D": 1.0, "dt": 0.1, "L": 2**8, "ic": 0.2,
        "mig_inc": 0.0, "mig_dec": 0.0,
    },
}


# =====================================================================
# Diffusion via Fast Fourier Transform on a 2D periodic lattice
# =====================================================================
def fft2d(t, u):
    Ny, Nx = u.shape
    uhat = fft2(u)

    if Nx % 2 == 0:
        kap1x = fftshift((2 * np.pi / Nx) * np.arange(-Nx/2, Nx/2))
    else:
        kap1x = fftshift((2 * np.pi / Nx) * np.arange(-(Nx - 1)/2, (Nx - 1)/2 + 1))
        kap1x = np.hstack((0, kap1x[:-1]))

    if Ny % 2 == 0:
        kap1y = fftshift((2 * np.pi / Ny) * np.arange(-Ny/2, Ny/2))
    else:
        kap1y = fftshift((2 * np.pi / Ny) * np.arange(-(Ny - 1)/2, (Ny - 1)/2 + 1))
        kap1y = np.hstack((0, kap1y[:-1]))

    a1 = np.outer(np.exp(2 * t * (np.cos(kap1x) - 1)), np.exp(2 * t * (np.cos(kap1y) - 1)))
    duhat = a1 * uhat.T
    return np.real(ifft2(duhat.T))


def n_steps(cfg):
    return int(round((cfg["a_max"] - cfg["a_min"]) / cfg["epsilon"]))


# =====================================================================
# Worker: one realization of one (model, Delta)
# =====================================================================
def worker(task):
    model, del_a, rep = task
    cfg = MODELS[model]
    f = RHS[model]
    p = cfg["params"]

    np.random.seed()  # independent random stream for each process

    L, D, dt = cfg["L"], cfg["D"], cfg["dt"]

    # Fixed heterogeneity field for this realization (same landscape for both branches)
    eta = np.random.uniform(-0.5, 0.5, (L, L))

    a_min, a_max, eps = cfg["a_min"], cfg["a_max"], cfg["epsilon"]
    NT = n_steps(cfg)

    u = cfg["ic"] * np.ones((L, L))
    den_i = np.zeros(NT)
    den_d = np.zeros(NT)

    def step(u, a_field, mig):
        # reaction step with site-dependent stress
        u = np.maximum(0, u + dt * (f(u, a_field, p) + mig))
        # diffusion
        u = np.maximum(0, fft2d(D * dt, u))
        return u

    # Increasing branch
    for k in range(NT):
        u = step(u, a_min + eps * k + del_a * eta, cfg["mig_inc"])
        den_i[k] = np.sum(u) / L**2

    # Decreasing branch
    for k in range(NT):
        u = step(u, a_max - eps * k + del_a * eta, cfg["mig_dec"])
        den_d[k] = np.sum(u) / L**2

    return model, del_a, rep, den_i, den_d


# =====================================================================
# Saving
# =====================================================================
def save_group(model, del_a, runs):
    cfg = MODELS[model]
    NT = n_steps(cfg)
    k = np.arange(NT)
    alpha_i = cfg["a_min"] + cfg["epsilon"] * k
    alpha_d = cfg["a_max"] - cfg["epsilon"] * k

    runs = sorted(runs, key=lambda r: r[0])  # order by realization index
    ar_i = np.column_stack([alpha_i] + [den_i for _, den_i, _ in runs])
    ar_d = np.column_stack([alpha_d] + [den_d for _, _, den_d in runs])

    L = cfg["L"]
    path_i = os.path.join(OUT_DIR, f"dent_i_{model}_L{L}_del{del_a:.3f}.npy")
    path_d = os.path.join(OUT_DIR, f"dent_d_{model}_L{L}_del{del_a:.3f}.npy")
    np.save(path_i, ar_i)
    np.save(path_d, ar_d)
    return path_i, path_d


# =====================================================================
# Main
# =====================================================================
if __name__ == "__main__":
    os.makedirs(OUT_DIR, exist_ok=True)

    selected = sys.argv[1:] or list(MODELS)
    unknown = [m for m in selected if m not in MODELS]
    if unknown:
        raise SystemExit(f"Unknown model(s): {unknown}. Choose from {list(MODELS)}.")

    tasks = [(m, da, rep)
             for m in selected
             for da in MODELS[m]["del_values"]
             for rep in range(N_RES)]

    print(f"Models: {selected}")
    print(f"Running {len(tasks)} tasks ({N_RES} realizations each) on {N_PROCS} processes\n", flush=True)

    start = time.time()
    pending = defaultdict(list)
    n_saved = 0
    n_groups = len(tasks) // N_RES

    with Pool(processes=N_PROCS) as pool:
        for model, del_a, rep, den_i, den_d in pool.imap_unordered(worker, tasks):
            key = (model, del_a)
            pending[key].append((rep, den_i, den_d))

            # Save as soon as all realizations of this (model, Delta) are done
            if len(pending[key]) == N_RES:
                path_i, path_d = save_group(model, del_a, pending.pop(key))
                n_saved += 1
                elapsed = (time.time() - start) / 60
                print(f"[{n_saved}/{n_groups}] {model}, Delta = {del_a:.3f} saved "
                      f"-> {os.path.basename(path_i)}, {os.path.basename(path_d)} "
                      f"| {elapsed:.2f} min", flush=True)

    print(f"\nAll done in {(time.time() - start) / 60:.2f} minutes.")
