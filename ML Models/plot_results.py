import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

models = ["squeezenet", "mobilenet_v2", "shufflenet_v2"]

means, stds = [], []
for m in models:
    data = np.loadtxt(f"{m}.csv")
    means.append(data.mean())
    stds.append(data.std())

plt.figure(figsize=(7, 5))
plt.bar(models, means, yerr=stds, capsize=4)
plt.ylabel("Energy per inference (J)")
plt.title("RAPL Energy per Inference - PyTorch CNN Models (CPU, single thread)")
plt.grid(axis="y")
plt.tight_layout()
plt.savefig("plot_ml_models.png", dpi=120)
plt.close()

for m, mean, std in zip(models, means, stds):
    print(f"{m}: mean={mean:.4f} J  std={std:.4f}")
