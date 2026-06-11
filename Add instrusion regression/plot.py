import numpy as np
import matplotlib.pyplot as plt

# Loop through files file0.csv to file999.csv
for i in range(1000):
    filename = f"add{i}.csv"
    try:
        data = np.loadtxt(filename, delimiter=';')

        # Create histogram and plot
        hist, bins = np.histogram(data, bins=50)
        plt.plot(bins[1:], hist, label=f"file{i}")

    except Exception as e:
        print(f"Error reading {filename}: {e}")

plt.ylabel("Density")
plt.xlabel("Energy in uJ")
plt.title("Instruction Comparison")
plt.legend(fontsize='small', ncol=4, bbox_to_anchor=(1.05, 1), loc='upper left')  # Adjust legend for clarity
plt.grid()
plt.tight_layout()  # Adjust layout to prevent overlap
plt.show()
