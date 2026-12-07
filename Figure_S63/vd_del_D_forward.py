import os
import time
from collections import defaultdict
from multiprocessing import Pool

import numpy as np
from scipy.fft import fft2, ifft2, fftshift


# ===============================
# Diffusion via Fast Fourier Transform on 2D lattice
# ===============================
def fft2d(t, u):
    v = np.shape(u)
    Nx = v[1]
    Ny = v[0]
    uhat = fft2(u)
    if Nx % 2 == 0:
        kap_x = (2 * np.pi / Nx) * np.arange(-Nx/2, Nx/2)
        kap1x = fftshift(kap_x)
    else:
        kap_x = (2 * np.pi / Nx) * np.arange(-(Nx - 1)/2, (Nx - 1)/2 + 1)
        kap1x = fftshift(kap_x)
        kap1x = np.hstack((0, kap1x[:-1]))
    if Ny % 2 == 0:
        kap_y = (2 * np.pi / Ny) * np.arange(-Ny/2, Ny/2)
        kap1y = fftshift(kap_y)
    else:
        kap_y = (2 * np.pi / Ny) * np.arange(-(Ny - 1)/2, (Ny - 1)/2 + 1)
        kap1y = fftshift(kap_y)
        kap1y = np.hstack((0, kap1y[:-1]))

    a1 = np.outer(np.exp(2 * t * (np.cos(kap1x) - 1)),
                  np.exp(2 * t * (np.cos(kap1y) - 1)))
    duhat = a1 * uhat.T
    duout = np.real(ifft2(duhat.T))
    return duout


# ===============================
# Worker (single realization, increasing stress only)
# ===============================
def worker(args):
    """
    Run one realization for given (L, D, del_a) with the stress a increasing
    from a_min to a_max. Returns the mean density at every step.
    """
    (NT, L, b, c, D, dt, ic, epsilon, a_min, del_a) = args
    np.random.seed()

    u = ic * np.ones((L, L), dtype=np.float64)
    den = np.zeros(NT, dtype=np.float64)

    # Fixed heterogeneity field for this realization
    urv_i = np.random.uniform(-0.5, 0.5, (L, L))

    # Forward (increase a)
    for k in range(NT):
        ar_i = a_min + epsilon * k
        ar_if = ar_i + (del_a * urv_i)
        u = np.maximum(0.0, u + dt * (-ar_if * u + b * u**2 - c * u**3))
        u = np.maximum(0.0, fft2d(D * dt, u))
        den[k] = np.sum(u) / (L**2)

    return (L, D, del_a, den)


# ===============================
# Main execution
# ===============================
if __name__ == '__main__':
    # --- Model & sweep parameters ---
    b = 2.0
    c = 1.0
    dt = 0.1
    ic = 2.5
    a_min = -0.5
    a_max = 2.0
    epsilon = 4 * 1e-5
    NT = int(round((a_max - a_min) / epsilon))  # number of steps
    alpha = a_min + epsilon * np.arange(NT)     # stress values (column 0 of each file)

    # Counts
    n_res = 16    # realizations per (L, D, del_a)
    n_pros = 16   # processes for multiprocessing

    # Heterogeneity amplitudes: 0.00, 0.01, ..., 0.40  (41 values)
    del_a_values = [round(x, 2) for x in np.arange(0.0, 0.40 + 1e-9, 0.01)]

    # Only L = 128
    L_values = [128]

    # Dispersal: 0.00, 0.01, 0.05, then 0.10, 0.15, ..., 5.00  (102 values)
    D_values = sorted(
        set([0.00, 0.01, 0.05] + [round(x, 2) for x in np.arange(0.10, 5.00 + 1e-9, 0.05)])
    )

    # Ensure output directory exists
    out_dir = "data_hys"
    os.makedirs(out_dir, exist_ok=True)

    # Totals for reference
    total_groups_all = len(L_values) * len(D_values) * len(del_a_values)
    total_tasks_all = total_groups_all * n_res

    print(
        f"Planned {total_tasks_all} tasks total "
        f"({len(L_values)} L-values × {len(D_values)} D-values × {len(del_a_values)} del_a × {n_res} realizations)",
        flush=True
    )

    start_time_all = time.time()
    completed_groups_global = 0

    # Process del_a sequentially
    for del_a in del_a_values:
        print(f"\n==== Starting block for del_a={del_a:.2f} ====", flush=True)
        start_time_block = time.time()

        # Build tasks only for this del_a
        tasks = []
        for L in L_values:
            for D in D_values:
                for _ in range(n_res):
                    tasks.append((NT, L, b, c, D, dt, ic, epsilon, a_min, del_a))

        grouped = defaultdict(list)  # key -> list of density arrays
        completed_groups_block = 0
        total_groups_block = len(L_values) * len(D_values)
        total_tasks_block = total_groups_block * n_res

        print(f"Launching {total_tasks_block} tasks for del_a={del_a:.2f}", flush=True)

        # Run in parallel for this del_a and handle results as they complete
        with Pool(processes=n_pros) as pool:
            for L, D, del_a_local, den in pool.imap_unordered(worker, tasks, chunksize=1):
                key = (L, D, del_a_local)
                grouped[key].append(den)

                # When we have n_res realizations for this key, save and report
                if len(grouped[key]) == n_res:
                    # Columns: [alpha, realization 1, ..., realization n_res]
                    ar_i_comb = np.column_stack([alpha] + grouped[key])

                    fn_i = os.path.join(out_dir, f"dent_i_L{L}_d{D:.3f}_del{del_a_local:.3f}.npy")
                    np.save(fn_i, ar_i_comb)

                    completed_groups_block += 1
                    completed_groups_global += 1
                    elapsed_min = (time.time() - start_time_block) / 60.0
                    print(
                        f"[{completed_groups_block}/{total_groups_block}] "
                        f"Saved L={L}, D={D:.3f}, del_a={del_a_local:.3f} "
                        f"-> {os.path.basename(fn_i)} | block elapsed {elapsed_min:.2f} min",
                        flush=True
                    )

                    # Free memory for this finished group
                    del grouped[key]

        total_min_block = (time.time() - start_time_block) / 60.0
        print(
            f"==== Finished block del_a={del_a:.2f}: "
            f"completed {completed_groups_block}/{total_groups_block} groups "
            f"in {total_min_block:.2f} minutes ====",
            flush=True
        )

        # Safety: if anything left incomplete for this block
        if grouped:
            print(f"Warning: {len(grouped)} incomplete group(s) remained for del_a={del_a:.2f}.", flush=True)

    total_min_all = (time.time() - start_time_all) / 60.0
    print(
        f"\nAll done. Completed {completed_groups_global}/{total_groups_all} groups "
        f"across all del_a blocks in {total_min_all:.2f} minutes.",
        flush=True
    )
