import matplotlib.pyplot as plt
from WindRandomDistrib import WindRandomDistrib
from WindRose import WindRose

Options = [
    "anglenorth", 0,
    "angleeast", 90,
    "labels", ["N (0°)", "NE (45°)", "E (90°)", "SE (135°)", "S (180°)", "SW (225°)", "W (270°)", "NW (315°)"],
    "freqlabelangle", "auto",
    "legendtype", 0,
    "min_radius", 0.25,
    "titlestring", "",
]

fig = plt.figure(figsize=(15, 5))

ax = [None, None, None]
ax[0] = fig.add_subplot(1, 3, 1)
speed, direction = WindRandomDistrib(8760, 20)
figure_handle, count, speeds, directions, Table, *_ = WindRose(direction, speed, Options + ["axes", ax[0]])

ax[1] = fig.add_subplot(1, 3, 2)
speed, direction = WindRandomDistrib(8760, 30)
figure_handle, count, speeds, directions, Table, *_ = WindRose(direction, speed, Options + ["axes", plt.gca()])

speed, direction = WindRandomDistrib(8760, 30)
ax[2] = fig.add_subplot(1, 3, 3)
figure_handle, count, speeds, directions, Table, *_ = WindRose(direction, speed, Options + ["axes", ax[2]])

plt.tight_layout()
plt.show()