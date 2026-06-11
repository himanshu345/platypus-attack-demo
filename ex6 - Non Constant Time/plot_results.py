import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

data = np.loadtxt("log.csv", delimiter=';')

index = data[:, 0]
energy = data[:, 1]
counts = data[:, 2]
energy = energy / counts

# secret key drives a variable number of recorded instructions per loop iteration:
# bit == 0  -> 3 instructions (read key, square, increment)
# bit == -1 -> 4 instructions (read key, square, multiply, increment)
key = [0, -1, -1, 0, 0, -1]
group_sizes = [3 if k == 0 else 4 for k in key]

plt.figure(figsize=(10, 5))
plt.stem(index, energy)

pos = 0
for k, size in zip(key, group_sizes):
    color = "tab:blue" if k == 0 else "tab:red"
    plt.axvspan(pos - 0.5, pos + size - 0.5, color=color, alpha=0.12)
    plt.text(pos + (size - 1) / 2, energy.max() * 1.02, f"key={0 if k==0 else 1}",
             ha="center", color=color, fontweight="bold")
    pos += size

plt.ylim(top=energy.max() * 1.1)
plt.xlabel("Instruction Index (per loop iteration of the victim)")
plt.ylabel("Energy (uJ per zero-step)")
plt.title("Non-Constant-Time Square-and-Multiply: SPA via RAPL\n"
          "(blue = key bit 0 -> square only, red = key bit 1 -> square+multiply)")
plt.grid()
plt.tight_layout()
plt.savefig("plot_non_constant_time.png", dpi=120)
plt.close()
print("saved plot_non_constant_time.png")
