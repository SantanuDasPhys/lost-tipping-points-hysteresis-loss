import numpy as np
import os
import time
from scipy.fft import fft2, ifft2, fftshift
from multiprocessing import Pool

# Function for Fast Fourier Transform (on 2D Lattice)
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

# Worker function
def worker(a_min, a_max, NT, L, b, c, D, dt, ic, sigma_d, del_a, mig_l, epsilon): # sigma_e,
    np.random.seed()
    u = ic * np.ones((L, L))
    den = np.zeros(NT)
    ar_i_list, ar_d_list = [], []
    urv_id = np.random.uniform(-0.5, 0.5, (L, L))

    for k in range(NT):
        ar_i = a_min + epsilon * k
        ar_if = ar_i + (del_a * urv_id)
        u = np.maximum(0, u + dt * (-ar_if * u + b * u**2 - c * u**3 + mig_l))
        #u = np.maximum(0, u + u * sigma_e * dt**0.5 * np.random.normal(0, 1, size=u.shape))
        u = np.maximum(0, fft2d(D * dt, u))
        if sigma_d != 0:
            lambda_m = 2 / (dt * sigma_d**2)
            Q = np.random.poisson(lambda_m * u)
            R = np.random.gamma(Q, 1)
            u = R / lambda_m
        den[k] = np.sum(u) / L**2
        ar_i_list.append((ar_i, den[k]))

    for k in range(NT):
        ar_d = a_max - epsilon * k
        ar_df = ar_d + (del_a * urv_id)
        u = np.maximum(0, u + dt * (-ar_df * u + b * u**2 - c * u**3 + mig_l))
        #u = np.maximum(0, u + u * sigma_e * dt**0.5 * np.random.normal(0, 1, size=u.shape))
        u = np.maximum(0, fft2d(D * dt, u))
        if sigma_d != 0:
            lambda_m = 2 / (dt * sigma_d**2)
            Q = np.random.poisson(lambda_m * u)
            R = np.random.gamma(Q, 1)
            u = R / lambda_m
        den[k] = np.sum(u) / L**2
        ar_d_list.append((ar_d, den[k]))

    return sigma_d, del_a, ar_i_list, ar_d_list
    
os.makedirs("data_hys", exist_ok=True)    

# Main execution
if __name__ == '__main__':
    # Parameters
    b = 2
    c = 1
    D = 1
    dt = 0.1
    L = 2**7
    ic = 2.1

    #sigma_e = 0.0
    n_res = 4
    n_pros = 12
    #epsilon = 0.00001    
    mig_l = 0.0001

    # Three cases: (sigma_d, del_a), matching panels (a), (b), (c)
    combinations = np.array([
        [0.0, 0.0],   # (a)
        [1.0, 0.0],   # (b)
        [0.0, 9.0],   # (c)
    ])
    total_combos = combinations.shape[0]
    batch_size = n_pros // n_res  # = 6

    for batch_start in range(0, total_combos, batch_size):
        batch = combinations[batch_start:batch_start + batch_size]
        tasks = []

        for sigma_d, del_a in batch:
            if del_a <= 4.0:
                a_min = -0.2
                a_max = 3.8
                epsilon = 0.000040
            else:
                a_min = -0.2
                a_max = 3.8
                epsilon = 0.000040

            NT = int(round((a_max - a_min) / epsilon))

            for _ in range(n_res):
                tasks.append((a_min, a_max, NT, L, b, c, D, dt, ic, sigma_d, del_a, mig_l, epsilon)) # sigma_e

        start_time = time.time()
        with Pool(processes=n_pros) as pool:
            results = pool.starmap(worker, tasks)
        end_time = time.time()

        print(f"\nBatch starting at combo {batch_start + 1}, Time: {(end_time - start_time)/60:.2f} mins")

        # Organize and save results
        grouped = {}
        for sigma_d, del_a, ar_i_list, ar_d_list in results:
            key = (sigma_d, del_a)
            if key not in grouped:
                grouped[key] = {"i": [], "d": []}
            grouped[key]["i"].append(ar_i_list)
            grouped[key]["d"].append(ar_d_list)

        for (sigma_d, del_a), data in grouped.items():
            NT = len(data["i"][0])
            ar_i_combined = np.zeros((NT, n_res + 1))
            ar_d_combined = np.zeros((NT, n_res + 1))
            for i in range(n_res):
                if i == 0:
                    ar_i_combined[:, 0] = [x for x, _ in data["i"][i]]
                    ar_d_combined[:, 0] = [x for x, _ in data["d"][i]]
                ar_i_combined[:, i + 1] = [x for _, x in data["i"][i]]
                ar_d_combined[:, i + 1] = [x for _, x in data["d"][i]]

            path_i = f"data_hys/dent_i_sd{sigma_d:.3f}_del{del_a:.3f}.npy"
            path_d = f"data_hys/dent_d_sd{sigma_d:.3f}_del{del_a:.3f}.npy"
            np.save(path_i, ar_i_combined)
            np.save(path_d, ar_d_combined)

