import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

files = {"zero.csv": "imul operand = 0", "full.csv": "imul operand = 255"}

plt.figure(figsize=(8, 5))
means = {}
for f, label in files.items():
    data = np.loadtxt(f, delimiter=";")
    means[label] = (data.mean(), data.std())
    hist, bins = np.histogram(data, bins=50)
    plt.plot(bins[1:], hist, label=f"{label} (mean={data.mean():.6f} J)")

plt.ylabel("Count")
plt.xlabel("Energy per 20000 iterations of 'imul factor, result' (J)")
plt.title("RAPL Energy vs. Operand Value (imul 0 vs imul 255)")
plt.legend()
plt.grid()
plt.tight_layout()
plt.savefig("plot_compare_data.png", dpi=120)
plt.close()

for label, (m, s) in means.items():
    diff = (m - means["imul operand = 0"][0]) / means["imul operand = 0"][0] * 100
    print(f"{label}: mean={m:.6f} J  std={s:.6f}  rel.diff vs operand=0: {diff:+.2f}%")
