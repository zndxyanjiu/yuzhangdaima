import matplotlib.pyplot as plt
import numpy as np

# Assumes `wind_random_distrib` and `wind_rose` are imported from your converted modules.


def run_windrose_examples():
    """Executable Python translation of the WindRose_Doc.m demonstration script."""
    np.random.seed(31081987)
    spd, d = wind_random_distrib(8760, 21.15)

    # Simple usage
    wind_rose(d, spd)

    # Reference angles
    wind_rose(d, spd, anglenorth=0, angleeast=90)
    wind_rose(d, spd, anglenorth=180, angleeast=270)

    # Frequency labels
    wind_rose(d, spd, freqlabelangle=60)
    wind_rose(d, spd, freqlabelangle="auto")
    wind_rose(d, spd, freqlabelangle="none")
    wind_rose(d, spd, freqlabelangle="ruler")

    # Number of directions & bin alignment
    wind_rose(d, spd, ndirections=8)
    wind_rose(d, spd, ndirections=8, labels=["N", "NE", "E", "SE", "S", "SW", "W", "NW"])
    wind_rose(d, spd, ndirections=8, centeredin0=False)

    # Speed ranges & frequency options
    wind_rose(d, spd, nspeeds=4)
    wind_rose(d, spd, vwinds=[0, 0.5, 1, 1.2, 2, 5])
    wind_rose(d, spd, speedround=40, nspeeds=6)
    wind_rose(d, spd, maxfrequency=6, freqlabelangle="auto")
    wind_rose(d, spd, nfreq=10, freqlabelangle=90)
    wind_rose(d, spd, freqs=[0.4, 1, 2, 2.5], freqlabelangle="auto")
    wind_rose(d, spd, radialgridnumber=24)
    wind_rose(d, spd, freqround=2, freqlabelangle=45)
    wind_rose(d, spd, inverse=True)

    # Negative and zero values
    d_r = np.linspace(0, 350, 36)
    intensity = 3 * np.sin(np.deg2rad(-d_r)) + 3.5
    intensity = intensity / np.max(intensity)
    DIR = np.concatenate([np.repeat(d_r[i], int(round(100 * intensity[i]))) for i in range(len(d_r))])
    INT = np.concatenate([np.repeat(100 * intensity[i] - 130, int(round(100 * intensity[i]))) for i in range(len(d_r))])
    wind_rose(
        DIR,
        INT,
        titlestring=["COMTREND R252a", ""],
        lablegend="Signal strength in dBm",
        legendvariable="I_0",
        zeroandnegative=True,
    )

    # Minimum radius & colormaps
    wind_rose(d, spd, min_radius=0, titlestring="Min Radius = 0")
    wind_rose(d, spd, min_radius=0.5, titlestring="Min Radius = 0.5")
    wind_rose(d, spd, cmap="inv_copper")
    wind_rose(d, spd, cmap="magma")

    mycolormap = np.array([[0, 0, 1], [0, 1, 1], [0, 1, 0], [1, 1, 0], [1, 0, 0]], dtype=float)
    wind_rose(d, spd, nspeeds=5, colors=mycolormap)

    # Legend, gap, alpha, normalize, logscale
    wind_rose(d, spd, legendtype=1)
    wind_rose(d, spd, gap=0.2, edgecolor="none")
    wind_rose(d, spd, facealpha=0.7, edgealpha=0.3, edgewidth=8, gap=0.25, ndirections=6)
    wind_rose(d, spd, normalize=True, labels="")

    # Analysis mode (no figure created)
    fig, count, speeds, directions, table, others = wind_rose(d, spd, analysismode=True)
    print("Analysis mode Others:", others)
    plt.show()


if __name__ == "__main__":
    run_windrose_examples()