import numpy as np
import matplotlib.pyplot as plt
import time
from scipy.fft import fft2, ifft2, fftshift
from multiprocessing import Pool
from collections import defaultdict
import os

# -----------------------------
# Fast Fourier Transform diffusion on 2D lattice
# -----------------------------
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

    a1 = np.outer(np.exp(2 * t * (np.cos(kap1x) - 1)), np.exp(2 * t * (np.cos(kap1y) - 1)))
    duhat = a1 * uhat.T
    duout = np.real(ifft2(duhat.T))
    return duout

# -----------------------------
# Worker for a single realization
# -----------------------------
def worker(args):
    a, NT, L, r, K0, del_n, D, dt, mig_l, ic, epsilon, a_min, a_max, del_a = args
    np.random.seed()
    u = ic * np.ones((L, L))
    den = np.zeros(NT)
    ar_i_list = []
    ar_d_list = []

    urv_i = np.random.uniform(-0.5, 0.5, (L, L))
    urv_d = np.random.uniform(-0.5, 0.5, (L, L))

    # Increasing branch
    for k in range(NT):
        ar_i = a_min + epsilon * k
        ar_if = ar_i + (del_a * urv_i)
        #u = np.maximum(0, u + dt * (- ar_if * u + b * u**2 - c * u**3))
        u = np.maximum(0, u + dt * (r * u - r * u**2 / K0 - ar_if * u**2.0 / (del_n**2.0 + u**2.0) ))
        u = np.maximum(0, fft2d(D * dt, u))
        den[k] = np.sum(u) / L**2
        ar_i_list.append((ar_i, den[k]))

    # Decreasing branch
    for k in range(NT):
        ar_d = a_max - epsilon * k
        ar_df = ar_d + (del_a * urv_d)
        #u = np.maximum(0, u + dt * (- ar_df * u + b * u**2 - c * u**3 + mig_l))
        u = np.maximum(0, u + dt * (r * u - r * u**2 / K0 - ar_df * u**2.0 / (del_n**2.0 + u**2.0) + mig_l))
        u = np.maximum(0, fft2d(D * dt, u))
        den[k] = np.sum(u) / L**2
        ar_d_list.append((ar_d, den[k]))

    return D, del_a, ar_i_list, ar_d_list

# -----------------------------
# Main
# -----------------------------
if __name__ == '__main__':
    # Parameters (kept as in your script where possible)
    r = 1
    K0 = 10
    del_n = 0.5
    dt = 0.1
    L = 2**7
    ic = 8.0
    a_min = -1.0
    a_max = 4.2
    a = a_min
    mig_l = 0.0001
    epsilon = 0.0001 #0.00001
    NT = int(round((a_max - a_min) / epsilon))
    n_res = 4
    n_pros = 12

    # The requested (D, del_a) pairs
    D_del_pairs = [(0.0, 0.0), (0.1, 2.0), (2.0, 0.1), (2.0, 2.0)]

    # Ensure output directory exists
    os.makedirs('data_hys', exist_ok=True)

    # Build task list: replicate each (D, del_a) pair n_res times
    tasks = []
    for D, del_a in D_del_pairs:
        for _ in range(n_res):
            tasks.append((a, NT, L, r, K0, del_n, D, dt, mig_l, ic, epsilon, a_min, a_max, del_a))

    # Run in parallel
    start_time = time.time()
    with Pool(processes=n_pros) as pool:
        results = pool.map(worker, tasks)
    end_time = time.time()
    print(f"Total time taken: {(end_time - start_time)/60:.2f} minutes")

    # Organize results by (D, del_a)
    grouped = defaultdict(list)  # key: (D, del_a) -> list of (ar_i_list, ar_d_list)
    for D, del_a, ar_i_list, ar_d_list in results:
        grouped[(D, del_a)].append((ar_i_list, ar_d_list))

    # Save arrays per (D, del_a), combining the n_res realizations
    for D, del_a in D_del_pairs:
        runs = grouped[(D, del_a)]
        if len(runs) == 0:
            continue

        ar_i_comb = np.zeros((NT, n_res + 1))
        ar_d_comb = np.zeros((NT, n_res + 1))

        for i, (ar_i_list, ar_d_list) in enumerate(runs):
            if i == 0:
                ar_i_comb[:, 0] = [ar for ar, _ in ar_i_list]
                ar_d_comb[:, 0] = [ar for ar, _ in ar_d_list]
            ar_i_comb[:, i + 1] = [den for _, den in ar_i_list]
            ar_d_comb[:, i + 1] = [den for _, den in ar_d_list]

        np.save(f'data_hys/dent_i_L{L}_d{D:.2f}_del{del_a:.3f}.npy', ar_i_comb)
        np.save(f'data_hys/dent_d_L{L}_d{D:.2f}_del{del_a:.3f}.npy', ar_d_comb)

