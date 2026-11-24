import matplotlib.pyplot as plt
import numpy as np

# Sample wind speed data (considering wake effect)
wind_speed_data = np.array([8.2, 7.5, 6.8, 8.0, 7.0, 5.5, 6.2, 7.8, 6.5, 7.0, 8.5])

# Plot probability-normalized histogram with BinWidth = 1
bin_start = np.floor(np.min(wind_speed_data))
bin_end = np.ceil(np.max(wind_speed_data)) + 1
bins = np.arange(bin_start, bin_end, 1.0)
weights = np.ones_like(wind_speed_data) / len(wind_speed_data)

plt.figure()
plt.hist(wind_speed_data, bins=bins, weights=weights, edgecolor="black", label="Wind Speed Distribution")
plt.xlabel("Wind Speed (m/s)")
plt.ylabel("Probability")
plt.title("Wind Speed Distribution Considering Wake Effect")

# Add mean and median lines
mean_speed = float(np.mean(wind_speed_data))
median_speed = float(np.median(wind_speed_data))
plt.axvline(mean_speed, color="r", linewidth=1, linestyle="--", label="Mean")
plt.axvline(median_speed, color="b", linewidth=1, linestyle="--", label="Median")
plt.legend(loc="best")
plt.show()