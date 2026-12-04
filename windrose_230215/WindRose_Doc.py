from types import SimpleNamespace
import matplotlib.pyplot as plt
import numpy as np

from WindRandomDistrib import WindRandomDistrib
from WindRose import WindRose

# DATA
np.random.seed(31081987)
spd, dir = WindRandomDistrib(8760, 21.15)

# SIMPLE USAGE
figure_handle, count, speeds, directions, Table, Others = WindRose(dir, spd)

# REFERENCE ANGLES
figure_handle, count, speeds, directions, Table, Others = WindRose(dir, spd, "AngleNorth", 0, "AngleEast", 90)
figure_handle, count, speeds, directions, Table, Others = WindRose(dir, spd, "AngleNorth", 180, "AngleEast", 270)

# FREQUENCY LABELS
figure_handle, count, speeds, directions, Table, Others = WindRose(dir, spd, "FreqLabelAngle", 60)
figure_handle, count, speeds, directions, Table, Others = WindRose(dir, spd, "FreqLabelAngle", "auto")
figure_handle, count, speeds, directions, Table, Others = WindRose(dir, spd, "FreqLabelAngle", "none")
figure_handle, count, speeds, directions, Table, Others = WindRose(dir, spd, "FreqLabelAngle", "ruler")

# NUMBER OF DIRECTIONS & BIN ALIGNMENT
figure_handle, count, speeds, directions, Table, Others = WindRose(dir, spd, "nDirections", 8)
figure_handle, count, speeds, directions, Table, Others = WindRose(
    dir, spd, "nDirections", 8, "labels", ["N", "NE", "E", "SE", "S", "SW", "W", "NW"]
)
figure_handle, count, speeds, directions, Table, Others = WindRose(dir, spd, "nDirections", 8, "CenteredIn0", False)

# SPEED/INTENSITY RANGES & FREQUENCY GRID OPTIONS
figure_handle, count, speeds, directions, Table, Others = WindRose(dir, spd, "nSpeeds", 4)
figure_handle, count, speeds, directions, Table, Others = WindRose(dir, spd, "vWinds", [0, 0.5, 1, 1.2, 2, 5])
figure_handle, count, speeds, directions, Table, Others = WindRose(dir, spd, "SpeedRound", 40, "nSpeeds", 6)
figure_handle, count, speeds, directions, Table, Others = WindRose(dir, spd, "MaxFrequency", 6, "FreqLabelAngle", "auto")
figure_handle, count, speeds, directions, Table, Others = WindRose(dir, spd, "nFreq", 10, "FreqLabelAngle", 90)
figure_handle, count, speeds, directions, Table, Others = WindRose(dir, spd, "freqs", [0.4, 1, 2, 2.5], "FreqLabelAngle", "auto")
figure_handle, count, speeds, directions, Table, Others = WindRose(dir, spd, "radialgridnumber", 24)
figure_handle, count, speeds, directions, Table, Others = WindRose(dir, spd, "FreqRound", 2, "FreqLabelAngle", 45)
figure_handle, count, speeds, directions, Table, Others = WindRose(dir, spd, "inverse", True)

# TITLE, LEGEND LABEL, NEGATIVE AND ZERO VALUES
d_r = np.linspace(0, 350, 36)
int_vals = 3 * np.sin(np.deg2rad(-d_r)) + 3.5
int_vals = int_vals / np.max(int_vals)
DIR = np.concatenate([np.repeat(d_r[i], int(np.floor(100 * int_vals[i] + 0.5))) for i in range(len(d_r))])
INT = np.concatenate([np.repeat(100 * int_vals[i] - 130, int(np.floor(100 * int_vals[i] + 0.5))) for i in range(len(d_r))])
figure_handle, count, speeds, directions, Table, Others = WindRose(
    DIR, INT, "TitleString", ["COMTREND R252a", ""], "LabLegend", "Signal strength in dBm", "LegendVariable", "I_0", "zeroAndNegative", True
)

# MINIMUM RADIUS
figure_handle, count, speeds, directions, Table, Others = WindRose(dir, spd, "Min_Radius", 0, "TitleString", "Min Radius = 0")
figure_handle, count, speeds, directions, Table, Others = WindRose(dir, spd, "min_radius", 0.5, "TitleString", "Min Radius = 0.5")
figure_handle, count, speeds, directions, Table, Others = WindRose(dir, spd, "min_radius", 9, "TitleString", "Min Radius = 9")

# COLORMAP & COLORS
figure_handle, count, speeds, directions, Table, Others = WindRose(dir, spd, "cMap", "inv_copper")
figure_handle, count, speeds, directions, Table, Others = WindRose(dir, spd, "cMap", "magma")
figure_handle, count, speeds, directions, Table, Others = WindRose(dir, spd, "cMap", "inv_magma")

mycolormap = np.array([[0, 0, 1], [0, 1, 1], [0, 1, 0], [1, 1, 0], [1, 0, 0]], dtype=float)
figure_handle, count, speeds, directions, Table, Others = WindRose(dir, spd, "cMap", mycolormap, "nSpeeds", 7)
figure_handle, count, speeds, directions, Table, Others = WindRose(dir, spd, "nSpeeds", 5, "colors", mycolormap)
figure_handle, count, speeds, directions, Table, Others = WindRose(dir, spd, "nSpeeds", 5, "cMap", mycolormap)

mycolormap = plt.get_cmap("bone")(np.linspace(0, 1, 5))[:, :3]
mycolormap[2, :] = [1, 0, 0]
figure_handle, count, speeds, directions, Table, Others = WindRose(dir, spd, "nSpeeds", 5, "colors", mycolormap)

# LEGEND TYPE, POSITION, ORIENTATION
figure_handle, count, speeds, directions, Table, Others = WindRose(dir, spd, "LegendType", 1)
figure_handle, count, speeds, directions, Table, Others = WindRose(dir, spd, "LegendType", 2, "LegendPosition", "south", "LegendOrientation", "vertical")
figure_handle, count, speeds, directions, Table, Others = WindRose(dir, spd, "LegendType", 2, "LegendPosition", "southeast", "LegendOrientation", "horizontal")
figure_handle, count, speeds, directions, Table, Others = WindRose(dir, spd, "LegendType", 1, "LegendPosition", "west")
figure_handle, count, speeds, directions, Table, Others = WindRose(dir, spd, "LegendType", 1, "LegendPosition", "north")

# FIGURE SIZE, SCALE FACTOR, COLORS, LABELS
figure_handle, count, speeds, directions, Table, Others = WindRose(dir, spd, "height", 256, "width", 512)
figure_handle, count, speeds, directions, Table, Others = WindRose(dir, spd, "scalefactor", 0.5)
figure_handle, count, speeds, directions, Table, Others = WindRose(dir, spd, "figColor", "k", "textColor", [1, 1, 0.5], "gridColor", "w")
figure_handle, count, speeds, directions, Table, Others = WindRose(dir, spd, "labelNorth", "North", "labelSouth", "South", "labelEast", "East", "labelWest", "West")
figure_handle, count, speeds, directions, Table, Others = WindRose(dir, spd, "labels", ["North (90°)", "East (0°)", "South (270°)", "West (180°)"])
figure_handle, count, speeds, directions, Table, Others = WindRose(
    dir, spd, "labels",
    ["N", "", "This is North-East", "ENE", "E", "ESE", "SE - Note!", "SSE", "S", "SSW", "This is not North-East", "WSW", "W", "", "NW", "NNW"],
)

# GRID LINE STYLES
Options1 = ["gridstyle", ":", "gridcolor", "b", "gridwidth", 2, "gridalpha", 0.5]
figure_handle, count, speeds, directions, Table, Others = WindRose(dir, spd, Options1)
Options2 = [
    "radialgridstyle", "-.", "circulargridstyle", "--",
    "radialgridcolor", "r", "circulargridcolor", [0, 0.7, 0],
    "radialgridwidth", 1, "circulargridwidth", 2,
    "radialgridalpha", 0.75, "circulargridalpha", 0.25,
]
figure_handle, count, speeds, directions, Table, Others = WindRose(dir, spd, Options2)

# NORMALIZE & LOGSCALE
figure_handle, count, speeds, directions, Table, Others = WindRose(dir, spd, "normalize", True, "labels", "")

x = np.linspace(0, 360, 37)
y = 87 * (x == 20) + 10 * (x == 140) + 1 * (x == 270) + 1 * (x == 180) + 1 * (x == 300)
DIR_log = np.concatenate([np.repeat(x[i], int(round(y[i] * 100))) for i in range(len(x))])
SPD_log = np.concatenate([np.abs(np.random.rand(int(round(y[i] * 100))) * 10) for i in range(len(x))])
WindRose(DIR_log, SPD_log, "logscale", False)
WindRose(DIR_log, SPD_log, "logscale", True)
WindRose(DIR_log, SPD_log, "logscale", True, "logfactor", 10)
WindRose(DIR_log, SPD_log, "logscale", True, "logfactor", 1000)

# SUBPLOT & TILEDLAYOUT
np.random.seed(22081983)
spd2, dir2 = WindRandomDistrib(8760, 20)
np.random.seed(2062020)
spd3, dir3 = WindRandomDistrib(8760, 20)

Options = ["anglenorth", 0, "angleeast", 90, "labels", ["N (0°)", "E (90°)", "S (180°)", "W (270°)"], "freqlabelangle", 45, "legendtype", 0]

fig_sub = plt.figure(figsize=(12, 9))
ax1 = fig_sub.add_subplot(2, 2, 1)
figure_handle, count1, speeds1, directions1, Table1, _ = WindRose(dir, spd, Options + ["axes", ax1, "cmap", "jet"])
axes1 = fig_sub.add_subplot(2, 2, 2)
figure_handle, count2, speeds2, directions2, Table2, _ = WindRose(dir2, spd2, Options + ["axes", axes1, "cmap", "parula"])
ax3 = fig_sub.add_subplot(2, 2, 3)
figure_handle, count3, speeds3, directions3, Table3, _ = WindRose(dir3, spd3, Options + ["axes", ax3, "cmap", "inv_bone"])

fig_tile, axs_tile = plt.subplots(2, 2, figsize=(10, 10))
WindRose(dir, spd, "axes", axs_tile[0, 0], "cmap", "parula", "legendtype", 0)
WindRose(dir, spd, "axes", axs_tile[0, 1], "cmap", "winter", "legendtype", 0)
WindRose(dir, spd, "axes", axs_tile[1, 0], "cmap", "jet", "legendtype", 0)
WindRose(dir, spd, "axes", axs_tile[1, 1], "cmap", "hsv", "legendtype", 0)

# TEXT APPEARANCE, GAP, OPACITY
Options4 = SimpleNamespace(textfontname="Arial Black", titlefontname="Courier New", legendfontname="Calibri Light", cmap="spring")
WindRose(dir, spd, Options4)
WindRose(dir, spd, "TitleFontWeight", "demi")

Options_txt = SimpleNamespace(
    TextColor="k", TextFontName="Poor Richard",
    FrequencyFontColor="r", FrequencyFontWeight="bold", FrequencyFontName="Comic Sans MS", FrequencyFontSize=12, FrequencyFontAngle="italic",
    AxesFontColor="b", AxesFontWeight="bold", AxesFontName="Rockwell Extra Bold", AxesFontSize=15, AxesFontAngle="normal",
    TitleColor=[1, 0.7, 0.7], TitleFontSize=20, TitleFontWeight="normal", TitleFontName="Jokerman",
    LegendColor=[1, 0.4, 0], LegendFontSize=25, LegendFontWeight="normal", LegendFontName="Calibri", LegendFontAngle="italic",
    LegendBarColor=[0, 0.8, 0], LegendBarFontSize=9, LegendBarFontWeight="demi", LegendBarFontAngle="normal", LegendBarFontName="Gill Sans Ultra Bold Condensed",
    Labels=["N", "NE", "E", "SE", "S", "SW", "W", "NW"], legendtype=1,
)
WindRose(dir, spd, Options_txt)

WindRose(dir, spd, "gap", 0.2, "edgecolor", "none")
WindRose(dir, spd, "gap", 0.8)
WindRose(dir, spd, "faceAlpha", 0.7, "edgeAlpha", 0.3, "EdgeWidth", 8, "gap", 0.25, "Ndirections", 6)

# PLOT AT X, Y COORDINATES
fig_xy, ax_xy = plt.subplots(figsize=(12, 8))
Options5 = SimpleNamespace(freqlabelangle="auto", nfreq=1, labels="", radialgridnumber=12, axes=ax_xy, X=5, Y=6)
WindRose(dir, spd, Options5)
Options5.X, Options5.Y, Options5.scalefactor = -1, -2, 2
WindRose(dir, spd, Options5)
Options5.X, Options5.Y, Options5.scalefactor = 4, 1, 0.75
WindRose(dir, spd, Options5)
ax_xy.grid(True)
ax_xy.set_ylim(-5, 8)

# PLOT EXTRA STUFF ON AN EXISTING WINDROSE
Options6 = SimpleNamespace(freqlabelangle="auto")
figure_handle, count, speeds, directions, Table, Others = WindRose(dir, spd, Options6)
ax_extra = figure_handle.axes[0]
x_ex = np.linspace(0, 1, 150) * 2 - 1
y_ex = np.cos((x_ex + 1) * 2 * np.pi)
ax_extra.plot(x_ex, y_ex, "k", linewidth=3, label="_nolegend_")
ax_extra.quiver(0, 0, 0.6084, -0.4987, angles="xy", scale_units="xy", scale=1, color="r", linewidth=3, label="VECTOR!")

# ANALYSIS MODE
figure_handle, count, speeds, directions, Table, Others = WindRose(dir, spd, "analysismode", True)

plt.show()