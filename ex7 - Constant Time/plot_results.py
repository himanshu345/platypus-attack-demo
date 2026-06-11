import sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

key = [0, 1, 1, 0, 0, 1]
colors = ['r', 'b']

for path in ["samples/good_1.csv", "samples/good_2.csv"]:
    data = np.loadtxt(path, delimiter=';')

    index = data[:, 0]
    energy = data[:, 1]
    counts = data[:, 2]
    N = len(counts)
    energy = energy / counts

    plt.figure(figsize=(9, 7))

    plt.subplot(2, 1, 1)
    for i in range(0, N, 5):
        plt.plot(index[i:i+6], energy[i:i+6], color=colors[key[i // 5]])
    plt.ylabel("Energy (uJ per zero-step)")
    plt.xlabel("Instruction Index")
    plt.title(f"Constant Time Algorithm SPA - {path}\n(red = key bit 1 segments, blue = key bit 0 segments)")
    plt.grid()

    plt.subplot(2, 1, 2)
    for i in range(0, N, 5):
        plt.plot(energy[i:i+6], color=colors[key[i // 5]])
    plt.xlabel("Instruction position within segment (overlayed)")
    plt.ylabel("Energy (uJ per zero-step)")
    plt.grid()

    plt.tight_layout()
    out = "plot_" + path.split("/")[-1].replace(".csv", ".png")
    plt.savefig(out, dpi=120)
    plt.close()
    print("saved", out)
