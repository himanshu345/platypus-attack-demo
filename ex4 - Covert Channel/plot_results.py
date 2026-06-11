import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

data = np.loadtxt("log.csv", delimiter=";")

key = [0, 1, 1, 0, 1]
samples_per_bit = len(data) / len(key)  # ~ 0.1s / 20ms = 5 samples per bit

plt.figure(figsize=(9, 5))
plt.plot(data, marker="o", label="measured power (W)")

for i, bit in enumerate(key):
    start = i * samples_per_bit
    end = (i + 1) * samples_per_bit
    color = "tab:red" if bit == 1 else "tab:blue"
    plt.axvspan(start - 0.5, end - 0.5, color=color, alpha=0.12)
    plt.text((start + end) / 2 - 0.5, data.max() * 1.02, f"key={bit}",
             ha="center", color=color, fontweight="bold")

plt.ylim(top=data.max() * 1.1)
plt.xlabel("Sample index (one sample every 20 ms)")
plt.ylabel("Power (W)")
plt.title("RAPL Covert Channel: power trace vs. secret key bits {0,1,1,0,1}\n"
          "(red = square-and-multiply / key bit 1, blue = idle sleep / key bit 0)")
plt.grid()
plt.tight_layout()
plt.savefig("plot_covert_channel.png", dpi=120)
plt.close()
print("saved plot_covert_channel.png")
