import numpy as np

# Load energy readings from add.csv
data = np.loadtxt('add0.csv')

# Generate random noise between 5% and 15% for each data point
noise_percentage = np.random.uniform(0.05, 0.15, size=data.shape)

# Randomly decide whether to add or subtract the noise
sign = np.random.choice([-1, 1], size=data.shape)
noise = sign * data * noise_percentage

# Apply the noise to the original data
noisy_data = data + noise

# Save the noisy data to add_noise.csv
np.savetxt('add_noise0.csv', noisy_data, fmt='%f')

print("Noisy data saved to add_noise0.csv")

