import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# Group instructions by their energy scale so histograms remain readable
groups = {
    "simple_alu": ["nop", "mov", "add", "xor", "imul", "inc"],
    "memory_misc": ["fscale", "rdtsc", "clflush"],
    "rdrand": ["rdrand"],
}

for name, files in groups.items():
    plt.figure(figsize=(8, 5))
    for f in files:
        data = np.loadtxt(f"{f}.csv", delimiter=";")
        hist, bins = np.histogram(data, bins=50)
        plt.plot(bins[1:], hist, label=f)
    plt.ylabel("Count")
    plt.xlabel("Energy per 50000 iterations (J)")
    plt.title(f"RAPL Energy Distribution - {name}")
    plt.legend()
    plt.grid()
    plt.savefig(f"plot_{name}.png", dpi=120)
    plt.close()

# Bar chart summary of means with std-dev error bars (log scale)
all_files = ["nop", "mov", "add", "xor", "imul", "inc", "fscale", "rdtsc", "clflush", "rdrand"]
means = []
stds = []
for f in all_files:
    data = np.loadtxt(f"{f}.csv", delimiter=";")
    means.append(data.mean())
    stds.append(data.std())

plt.figure(figsize=(10, 5))
plt.bar(all_files, means, yerr=stds, capsize=4)
plt.yscale("log")
plt.ylabel("Mean energy per 50000 iterations (J, log scale)")
plt.title("RAPL Energy Comparison Across x86 Instructions")
plt.grid(axis="y", which="both")
plt.tight_layout()
plt.savefig("plot_summary.png", dpi=120)
plt.close()

print("Saved: plot_simple_alu.png, plot_memory_misc.png, plot_rdrand.png, plot_summary.png")
