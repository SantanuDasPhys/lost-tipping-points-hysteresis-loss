"""
Hysteresis sweeps under environmental stochasticity (sigma_e) for four models:

    vd : vegetation (desertification)
    gz : grazing
    io : insect outbreak
    le : lake eutrophication

For every model and every sigma_e, the stress parameter alpha is swept slowly up
(increasing branch) and then back down (decreasing branch) on an L x L lattice with
diffusion, for N_RES independent realizations.

Environmental noise is multiplicative (log-normal) and independent at every lattice site:
    u -> u * exp(sigma_e * dW - 0.5 * sigma_e^2 * dt),   dW ~ N(0, dt)

Output (in data_hys/), one pair of files per (model, sigma_e):
    dent_i_{model}_L{L}_se{sigma_e}.npy   # increasing alpha
    dent_d_{model}_L{L}_se{sigma_e}.npy   # decreasing alpha
Each array has shape (NT, N_RES + 1): column 0 = alpha, columns 1..N_RES = mean density.

Usage:
    python3 hys_se_all.py              # run all four models
    python3 hys_se_all.py vd le        # run only the listed models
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
N_RES = 4       # realizations per (model, sigma_e)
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
        "sigma_e_values": [0.0, 1.2, 2.0, 2.8],
        "a_min": -0.8, "a_max": 1.2, "epsilon": 1e-5,
        "D": 1.0, "dt": 0.05, "L": 2**8, "ic": 1.0,
        "mig_inc": 0.0, "mig_dec": 1e-5,
    },
    "gz": {
        "params": {"r": 1, "K0": 10, "del_n": 0.5},
        "sigma_e_values": [0.0, 0.9, 1.8, 3.15],
        "a_min": -0.5, "a_max": 3.2, "epsilon": 1e-5,
        "D": 1.0, "dt": 0.05, "L": 2**8, "ic": 10.0,
        "mig_inc": 0.0, "mig_dec": 1e-5,
    },
    "io": {
        "params": {"r": 1, "K0": 10, "del_n": 0.5},
        "sigma_e_values": [0.0, 0.6, 1.5, 2.1],
        "a_min": -0.3, "a_max": 3.2, "epsilon": 1e-5,
        "D": 1.0, "dt": 0.1, "L": 2**8, "ic": 10.0,
        "mig_inc": 0.0, "mig_dec": 1e-5,
    },
    "le": {
        "params": {"b": 1, "c": 1, "del_n": 1, "p": 10},
        "sigma_e_values": [0.0, 0.3, 0.6, 0.9],
        "a_min": 0.2, "a_max": 0.8, "epsilon": 1e-5,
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
# Worker: one realization of one (model, sigma_e)
# =====================================================================
def worker(task):
    model, sigma_e, rep = task
    cfg = MODELS[model]
    f = RHS[model]
    p = cfg["params"]

    np.random.seed()  # independent random stream for each process

    L, D, dt = cfg["L"], cfg["D"], cfg["dt"]
    a_min, a_max, eps = cfg["a_min"], cfg["a_max"], cfg["epsilon"]
    NT = n_steps(cfg)

    u = cfg["ic"] * np.ones((L, L))
    den_i = np.zeros(NT)
    den_d = np.zeros(NT)

    def step(u, a, mig):
        # deterministic reaction step
        u = np.maximum(0, u + dt * (f(u, a, p) + mig))
        # environmental noise (multiplicative, log-normal)
        if sigma_e != 0:
            dW = np.random.normal(0, np.sqrt(dt), u.shape)
            u = np.maximum(0, u * np.exp(sigma_e * dW - 0.5 * sigma_e**2 * dt))
        # diffusion
        u = np.maximum(0, fft2d(D * dt, u))
        return u

    # Increasing branch
    for k in range(NT):
        u = step(u, a_min + eps * k, cfg["mig_inc"])
        den_i[k] = np.sum(u) / L**2

    # Decreasing branch
    for k in range(NT):
        u = step(u, a_max - eps * k, cfg["mig_dec"])
        den_d[k] = np.sum(u) / L**2

    return model, sigma_e, rep, den_i, den_d


# =====================================================================
# Saving
# =====================================================================
def save_group(model, sigma_e, runs):
    cfg = MODELS[model]
    NT = n_steps(cfg)
    k = np.arange(NT)
    alpha_i = cfg["a_min"] + cfg["epsilon"] * k
    alpha_d = cfg["a_max"] - cfg["epsilon"] * k

    runs = sorted(runs, key=lambda r: r[0])  # order by realization index
    ar_i = np.column_stack([alpha_i] + [den_i for _, den_i, _ in runs])
    ar_d = np.column_stack([alpha_d] + [den_d for _, _, den_d in runs])

    L = cfg["L"]
    path_i = os.path.join(OUT_DIR, f"dent_i_{model}_L{L}_se{sigma_e:.3f}.npy")
    path_d = os.path.join(OUT_DIR, f"dent_d_{model}_L{L}_se{sigma_e:.3f}.npy")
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

    tasks = [(m, se, rep)
             for m in selected
             for se in MODELS[m]["sigma_e_values"]
             for rep in range(N_RES)]

    print(f"Models: {selected}")
    print(f"Running {len(tasks)} tasks ({N_RES} realizations each) on {N_PROCS} processes\n", flush=True)

    start = time.time()
    pending = defaultdict(list)
    n_saved = 0
    n_groups = len(tasks) // N_RES

    with Pool(processes=N_PROCS) as pool:
        for model, sigma_e, rep, den_i, den_d in pool.imap_unordered(worker, tasks):
            key = (model, sigma_e)
            pending[key].append((rep, den_i, den_d))

            # Save as soon as all realizations of this (model, sigma_e) are done
            if len(pending[key]) == N_RES:
                path_i, path_d = save_group(model, sigma_e, pending.pop(key))
                n_saved += 1
                elapsed = (time.time() - start) / 60
                print(f"[{n_saved}/{n_groups}] {model}, sigma_e = {sigma_e:.3f} saved "
                      f"-> {os.path.basename(path_i)}, {os.path.basename(path_d)} "
                      f"| {elapsed:.2f} min", flush=True)

    print(f"\nAll done in {(time.time() - start) / 60:.2f} minutes.")
