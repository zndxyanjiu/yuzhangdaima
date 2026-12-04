import colorsys
import math
from types import SimpleNamespace
import warnings

import matplotlib.pyplot as plt
from matplotlib import cm
from matplotlib.colors import LinearSegmentedColormap, to_rgb
from matplotlib.patches import Polygon
from matplotlib.ticker import MaxNLocator
import numpy as np


def WindRose(direction, speed, *varargin, **kwargs):
    # Normalize varargin (paired args, single dict/SimpleNamespace, single list/tuple, or kwargs)
    if len(varargin) == 1 and isinstance(varargin[0], dict):
        pairs = []
        for k, v in varargin[0].items():
            pairs.extend([k, v])
        varargin = tuple(pairs)
    elif len(varargin) == 1 and isinstance(varargin[0], SimpleNamespace):
        pairs = []
        for k, v in vars(varargin[0]).items():
            pairs.extend([k, v])
        varargin = tuple(pairs)
    elif len(varargin) == 1 and isinstance(varargin[0], (list, tuple)):
        varargin = tuple(varargin[0])
    elif len(varargin) % 2 != 0:
        raise ValueError("Inputs must be paired: WindRose(direction, speed, 'PropertyName', PropertyValue, ...)")

    if kwargs:
        extra = []
        for k, v in kwargs.items():
            extra.extend([k, v])
        varargin = varargin + tuple(extra)

    speed = np.asarray(speed, dtype=float)
    direction = np.asarray(direction, dtype=float)
    if speed.shape != direction.shape:
        raise ValueError("Speed and Direction must be the same size.")

    # Default parameters
    CeteredIn0 = True
    ndirections = 36
    FrequenciesRound = None
    NFrequencies = 5
    NFrequenciesUser = False
    WindSpeedRound = None
    NSpeeds = None
    circlemax = None
    FreqLabelAngle = "auto"
    TitleString = "Wind Rose"
    lablegend = "Wind Speeds in m/s"
    height = 600
    width = 600
    figcolor = "w"
    TextColor = "k"
    label = SimpleNamespace(N="N", S="S", W="W", E="E")
    legendvariable = "u_w"
    RefN = 90
    RefE = 0
    min_radius = 1 / 15
    LegendType = 2
    MenuBar = "figure"
    ToolBar = "figure"
    colors = None
    inverse = False
    vwinds = None
    scalefactor = 1
    axs = None
    RadialGridColor = "k"
    CircularGridColor = "k"
    RadialGridWidth = 0.5
    CircularGridWidth = 0.5
    Ngridradius = 12
    considerZeroAndNegative = False
    textfontname = "Helvetica"
    plotinback = True
    LineWidth = 1
    EdgeColor = "normal"
    legendpos = "northwest"
    colorbarpos = "eastoutside"
    legendori = "vertical"
    analysis = False
    gap = 0

    frequencyFontSize = 10
    frequencyFontWeight = "normal"
    frequencyFontAngle = "normal"
    axisFontSize = 10
    axisFontWeight = "normal"
    axisFontAngle = "normal"
    titlefontsize = 10
    titlefontweight = "bold"
    titlefontangle = "normal"
    legendfontsize = 10
    legendfontweight = "normal"
    legendfontangle = "normal"
    normalization = False
    logscale = False
    logfactor = 10
    circlesUser = False
    maxfrequencyUser = False

    EdgeAlpha = 1
    FaceAlpha = 1
    X = 0
    Y = 0

    RadialGridStyle = "-"
    CircularGridStyle = "-"
    RadialGridAlpha = 0.3
    CircularGridAlpha = 0.3
    colorfun = "parula"

    # Optional font/color overrides
    frequencyFontName = None
    axisFontName = None
    legendfontname = None
    titlefontname = None
    frequencyFontColor = None
    axisFontColor = None
    TitleColor = None
    LegendColor = None
    LegendBarColor = None
    legendbarfontsize = None
    legendbarfontname = None
    legendbarfontweight = None
    legendbarfontangle = None

    figcolorspecif = False
    lots_of_labels = False
    colormap_set = False
    XYposition_set = False
    EdgeColorModified = False
    circles = None

    keys_lower = [str(varargin[k]).lower() for k in range(0, len(varargin), 2)]

    for i in range(0, len(varargin), 2):
        key = str(varargin[i]).lower()
        val = varargin[i + 1]
        if key == "centeredin0":
            CeteredIn0 = val
        elif key in ("ndirections", "ndir", "ndirs"):
            ndirections = val
        elif key == "freqround":
            FrequenciesRound = val
        elif key == "nfreq":
            NFrequencies = val
            NFrequenciesUser = True
        elif key == "speedround":
            WindSpeedRound = val
        elif key == "nspeeds":
            NSpeeds = val
        elif key == "freqlabelangle":
            FreqLabelAngle = val
        elif key == "titlestring":
            TitleString = val
        elif key == "lablegend":
            lablegend = val
        elif key in ("cmap", "colormap", "colmap"):
            colorfun = val
            if not isinstance(colorfun, str):
                arr = np.asarray(colorfun, dtype=float)
                if arr.ndim == 2 and arr.shape[0] > 1 and arr.shape[1] == 3:
                    colormap_set = True
                else:
                    raise ValueError("Colormap array must have shape at least (2, 3).")
        elif key == "height":
            height = val
        elif key == "width":
            width = val
        elif key == "textcolor":
            TextColor = val
        elif key == "figcolor":
            figcolor = val
            figcolorspecif = True
        elif key == "min_radius":
            min_radius = val
        elif key == "maxfrequency":
            circlemax = val
            maxfrequencyUser = True
        elif key == "legendvariable":
            legendvariable = val
        elif key == "legendtype":
            LegendType = val
        elif key == "inverse":
            inverse = val
        elif key == "labelnorth":
            label.N = val
        elif key == "labelsouth":
            label.S = val
        elif key == "labeleast":
            label.E = val
        elif key == "labelwest":
            label.W = val
        elif key == "labels":
            if isinstance(val, str):
                lots_of_labels = True
                label = [val] if val else []
            elif len(val) == 4:
                label = SimpleNamespace(N=val[0], E=val[1], S=val[2], W=val[3])
            else:
                lots_of_labels = True
                label = list(val)
                if "radialgridnumber" not in keys_lower:
                    Ngridradius = len(label)
        elif key == "menubar":
            MenuBar = val
        elif key == "toolbar":
            ToolBar = val
        elif key == "scalefactor":
            scalefactor = val
        elif key == "vwinds":
            if "nspeeds" in keys_lower:
                warnings.warn("'vwinds' and 'nspeeds' have been specified. 'nspeeds' will be omitted.")
            vwinds = val
        elif key == "colors":
            if "nspeeds" not in keys_lower and "vwinds" not in keys_lower:
                raise ValueError("To specify 'colors', you must specify 'nspeeds' or 'vwinds'.")
            if any(c in keys_lower for c in ("cmap", "colormap", "colmap")):
                warnings.warn("Specified colormap is not being used since 'colors' was set.")
            colors = val
        elif key == "anglenorth":
            if "angleeast" not in keys_lower:
                raise ValueError("Reference angles need to be specified for AngleEast and AngleNorth.")
        elif key == "angleeast":
            if "anglenorth" not in keys_lower:
                raise ValueError("Reference angles need to be specified for AngleEast and AngleNorth.")
            idx_n = keys_lower.index("anglenorth")
            RefE = val
            RefN = varargin[2 * idx_n + 1]
            if abs(RefN - RefE) != 90:
                raise ValueError("The angles specified for north and east must differ by 90 degrees.")
        elif key == "axes":
            axs = val
        elif key == "gridcolor":
            if "radialgridcolor" not in keys_lower:
                RadialGridColor = val
            if "circulargridcolor" not in keys_lower:
                CircularGridColor = val
        elif key == "gridstyle":
            if "radialgridstyle" not in keys_lower:
                RadialGridStyle = val
            if "circulargridstyle" not in keys_lower:
                CircularGridStyle = val
        elif key == "gridwidth":
            if "radialgridwidth" not in keys_lower:
                RadialGridWidth = val
            if "circulargridwidth" not in keys_lower:
                CircularGridWidth = val
        elif key == "gridalpha":
            if "radialgridalpha" not in keys_lower:
                RadialGridAlpha = val
            if "circulargridalpha" not in keys_lower:
                CircularGridAlpha = val
        elif key == "radialgridcolor":
            RadialGridColor = val
        elif key == "circulargridcolor":
            CircularGridColor = val
        elif key == "radialgridstyle":
            RadialGridStyle = val
        elif key == "circulargridstyle":
            CircularGridStyle = val
        elif key == "radialgridwidth":
            RadialGridWidth = val
        elif key == "circulargridwidth":
            CircularGridWidth = val
        elif key == "radialgridalpha":
            RadialGridAlpha = val
        elif key == "circulargridalpha":
            CircularGridAlpha = val
        elif key == "radialgridnumber":
            Ngridradius = val
        elif key == "zeroandnegative":
            considerZeroAndNegative = val
        elif key == "textfontname":
            textfontname = val
        elif key == "x":
            X = val
            XYposition_set = True
        elif key == "y":
            Y = val
            XYposition_set = True
        elif key == "centerlocation":
            X = val[0]
            Y = val[1]
            XYposition_set = True
        elif key == "plotontop":
            plotinback = not val
        elif key == "edgewidth":
            LineWidth = val
            if LineWidth <= 0:
                LineWidth = 0.01
                warnings.warn("EdgeWidth must be greater than 0. Using 0.01 instead.")
        elif key == "edgecolor":
            EdgeColor = val
            EdgeColorModified = True
        elif key == "legendposition":
            legendpos = val
            colorbarpos = val
        elif key == "legendorientation":
            legendori = val
        elif key == "analysismode":
            analysis = val
        elif key == "frequencyfontsize":
            frequencyFontSize = val
        elif key == "frequencyfontname":
            frequencyFontName = val
        elif key == "frequencyfontweight":
            frequencyFontWeight = val
        elif key == "frequencyfontangle":
            frequencyFontAngle = val
        elif key == "frequencyfontcolor":
            frequencyFontColor = val
        elif key == "axesfontsize":
            axisFontSize = val
        elif key == "axesfontname":
            axisFontName = val
        elif key == "axesfontweight":
            axisFontWeight = val
        elif key == "axesfontangle":
            axisFontAngle = val
        elif key == "axesfontcolor":
            axisFontColor = val
        elif key == "titlecolor":
            TitleColor = val
        elif key == "titlefontsize":
            titlefontsize = val
        elif key == "titlefontname":
            titlefontname = val
        elif key == "titlefontweight":
            titlefontweight = val
        elif key == "titlefontangle":
            titlefontangle = val
        elif key == "legendfontname":
            legendfontname = val
        elif key == "legendfontsize":
            legendfontsize = val
        elif key == "legendfontweight":
            legendfontweight = val
        elif key == "legendfontangle":
            legendfontangle = val
        elif key == "legendcolor":
            LegendColor = val
        elif key == "legendbarfontname":
            legendbarfontname = val
        elif key == "legendbarfontsize":
            legendbarfontsize = val
        elif key == "legendbarfontweight":
            legendbarfontweight = val
        elif key == "legendbarcolor":
            LegendBarColor = val
        elif key == "legendbarfontangle":
            legendbarfontangle = val
        elif key == "edgealpha":
            EdgeAlpha = val
        elif key == "facealpha":
            FaceAlpha = val
        elif key == "gap":
            gap = val
        elif key == "normalize":
            normalization = val
        elif key == "logscale":
            logscale = val
        elif key == "logfactor":
            logfactor = val
        elif key == "freqs":
            circles = val
            circlesUser = True
        else:
            warnings.warn(f"{varargin[i]} is not a valid property for WindRose function.")

    if logscale and logfactor <= 1:
        raise ValueError("logfactor must be greater than 1")

    if LegendType == 1 and colorbarpos.lower() in ("northeast", "northwest", "southeast", "southwest"):
        colorbarpos = colorbarpos[:5]
        warnings.warn(f"LegendType = 1 only accepts north, east, south, west. Assuming colorbarpos = {colorbarpos}")
    if LegendType == 1 and "outside" not in colorbarpos.lower():
        colorbarpos = colorbarpos + "outside"

    if frequencyFontName is None:
        frequencyFontName = textfontname
    if axisFontName is None:
        axisFontName = textfontname
    if legendfontname is None:
        legendfontname = textfontname
    if titlefontname is None:
        titlefontname = textfontname
    if frequencyFontColor is None:
        frequencyFontColor = TextColor
    if axisFontColor is None:
        axisFontColor = TextColor
    if TitleColor is None:
        TitleColor = TextColor
    if LegendColor is None:
        LegendColor = TextColor
    if LegendBarColor is None:
        LegendBarColor = LegendColor
    if legendbarfontsize is None:
        legendbarfontsize = legendfontsize
    if legendbarfontname is None:
        legendbarfontname = legendfontname
    if legendbarfontweight is None:
        legendbarfontweight = legendfontweight
    if legendbarfontangle is None:
        legendbarfontangle = legendfontangle

    CenterLocation = SimpleNamespace(X=X, Y=Y, S=XYposition_set)

    if vwinds is not None:
        vwinds = np.unique(np.asarray(vwinds, dtype=float).ravel())
        NSpeeds = len(vwinds)

    if colors is not None:
        colors = np.asarray(colors, dtype=float)
        if colors.shape != (NSpeeds, 3):
            raise ValueError("colors must be a nspeeds by 3 matrix")
        if np.any(colors > 1) or np.any(colors < 0):
            raise ValueError("colors must be in the range 0-1")

    if inverse:
        if isinstance(colorfun, str):
            colorfun = f"inv_{colorfun}".replace("inv_inv_", "").replace("inv_inv", "")
            if colorfun.startswith("_"):
                colorfun = colorfun[1:]
        if colors is not None:
            colors = np.flipud(colors)

    speed = speed.ravel()
    direction = direction.ravel()
    NumberElements = direction.size
    dir = np.mod((RefN - direction) / (RefN - RefE) * 90.0, 360.0)
    if not considerZeroAndNegative:
        valid = speed > 0
        dir = dir[valid]
        speed = speed[valid]

    # Bin Directions
    N = np.linspace(0.0, 360.0, ndirections + 1)[:-1]
    n = 180.0 / ndirections
    if not CeteredIn0:
        N = N + n

    # Bin intensities
    if vwinds is None:
        if WindSpeedRound is not None:
            if NSpeeds is None:
                NSpeeds = 6
            vmax = math.ceil(float(np.max(speed)) / WindSpeedRound) * WindSpeedRound if speed.size else WindSpeedRound
            if vmax == 0:
                vmax = WindSpeedRound
            vwinds = np.linspace(0.0, vmax, NSpeeds)
        else:
            locator = MaxNLocator(nbins=7)
            ticks = locator.tick_values(float(np.min(speed)) if speed.size else 0.0, float(np.max(speed)) if speed.size else 1.0)
            ticks = ticks[ticks >= 0] if not considerZeroAndNegative else ticks
            vwinds = ticks[: max(1, len(ticks) - 1)]
            if NSpeeds is not None:
                vwinds = np.linspace(float(np.min(vwinds)), float(np.max(vwinds)), int(NSpeeds))

    # Histogram in each direction
    count = PivotTableCount(N, n, vwinds, speed, dir, NumberElements)
    count2 = count.copy()

    if FrequenciesRound is None:
        locator = MaxNLocator(nbins=6)
        ticks = locator.tick_values(0.0, float(np.max(count)) if count.size else 1.0)
        FrequenciesRound = float(np.mean(np.diff(ticks))) if len(ticks) > 1 else 1.0

    if normalization:
        denom = np.where(count[:, -1:] == 0, 1.0, count[:, -1:])
        count = count / denom

    ruler = False
    if isinstance(FreqLabelAngle, str):
        fla = FreqLabelAngle.lower()
        if fla == "auto":
            idxmin = int(np.argmin(count[:, -1]))
            DirFreqAuto = N[idxmin]
            FreqLabelAngle = 90.0 - DirFreqAuto
        elif fla == "none":
            FreqLabelAngle = np.nan
        elif fla in ("ruler", "rulerright"):
            ruler = "right"
            FreqLabelAngle = None
        elif fla == "rulerleft":
            ruler = "left"
            FreqLabelAngle = None

    if circlemax is None:
        circlemax = math.ceil(float(np.max(count)) / FrequenciesRound) * FrequenciesRound if count.size else FrequenciesRound
        if circlemax == 0:
            circlemax = FrequenciesRound

    if not circlesUser:
        circles = np.linspace(0.0, circlemax, NFrequencies + 1)[1:]
    else:
        circles = np.asarray(circles, dtype=float)
        circles = circles[circles > 0]
        circlemax1 = circlemax
        circlemax = max(circlemax1, float(np.max(circles)))
        if circlemax > circlemax1:
            if maxfrequencyUser:
                warnings.warn("Maximum frequency has been overridden by the user-defined frequencies.")
        else:
            circles = np.append(circles, circlemax1)
            warnings.warn("User-defined frequencies have been extended to include the maximum frequency.")

    min_radius = min_radius * circlemax
    radiusmax = circlemax + min_radius
    escala = scalefactor / radiusmax

    if logscale:
        def escalado(x_val):
            return (
                np.log(1.0 + (logfactor - 1.0) * (x_val / escala - min_radius) / (radiusmax - min_radius))
                / np.log(logfactor)
                * (radiusmax - min_radius)
                * escala
                + min_radius * escala
            )

        if not NFrequenciesUser and not circlesUser:
            z = int(round(math.log(logfactor) / math.log(10.0)))
            if z > 0:
                f_arr = (0.5) ** np.arange(z, 0, -1)
                circles = np.concatenate([circles[0] * f_arr, circles])
                NFrequencies = NFrequencies + z
    else:
        def escalado(x_val):
            return x_val

    radius = circles + min_radius
    Others = SimpleNamespace(MaxFrequency=circlemax, nFrequencies=NFrequencies, freqs=circles)

    isaxisempty = axs is None
    axisangles = np.linspace(0.0, 360.0, Ngridradius + 1)[:-1] + 90.0
    R = np.array([min_radius, radiusmax])

    figure_handle = None
    if not analysis:
        if not CenterLocation.S:
            if isaxisempty:
                figure_handle, axs = plt.subplots(figsize=(width / 100.0, height / 100.0), dpi=100, facecolor=figcolor)
            else:
                figure_handle = axs.figure
                if not figcolorspecif:
                    figcolor = figure_handle.get_facecolor()
        else:
            axs = plt.gca() if axs is None else axs
            figure_handle = axs.figure

        axs.set_facecolor(figcolor)

        color, axs, PTCH, legend_handles = DrawPatches(
            N, n, vwinds, count, colorfun, figcolor, min_radius, colors, inverse,
            axs, colormap_set, escala, CenterLocation, LineWidth, EdgeColorModified,
            EdgeColor, gap, EdgeAlpha, FaceAlpha, escalado, plotinback,
        )

        # Constant frequency circles and radial axes
        theta_c = np.linspace(0.0, 2.0 * np.pi, 401)
        x = np.cos(theta_c)
        y = np.sin(theta_c)

        for r_c in radius[:-1]:
            axs.plot(
                x * escalado(r_c * escala) + CenterLocation.X,
                y * escalado(r_c * escala) + CenterLocation.Y,
                linestyle=CircularGridStyle,
                color=CircularGridColor,
                linewidth=CircularGridWidth,
                alpha=CircularGridAlpha,
                zorder=3,
            )
        axs.plot(x * min_radius * escala + CenterLocation.X, y * min_radius * escala + CenterLocation.Y, "-", color=CircularGridColor, linewidth=CircularGridWidth, zorder=3)
        axs.plot(x * radiusmax * escala + CenterLocation.X, y * radiusmax * escala + CenterLocation.Y, "-", color=CircularGridColor, linewidth=CircularGridWidth, zorder=3)

        R_scaled = escalado(R * escala)
        for ang in axisangles:
            rad = math.radians(ang)
            axs.plot(
                R_scaled * math.cos(rad) + CenterLocation.X,
                R_scaled * math.sin(rad) + CenterLocation.Y,
                linestyle=RadialGridStyle,
                color=RadialGridColor,
                linewidth=RadialGridWidth,
                alpha=RadialGridAlpha,
                zorder=3,
            )

        if normalization:
            FrequencyLabelsNormalize(
                count2, 90.0 - N, radius, escala, CenterLocation,
                frequencyFontSize, frequencyFontName, frequencyFontWeight, frequencyFontColor, frequencyFontAngle, axs,
            )
        elif FreqLabelAngle is not None and not np.isnan(FreqLabelAngle):
            FrequencyLabels(
                circles, radius, FreqLabelAngle, escala, CenterLocation, min_radius,
                frequencyFontSize, frequencyFontName, frequencyFontWeight, frequencyFontColor, frequencyFontAngle, escalado, axs,
            )

        CardinalLabels(
            radiusmax, label, lots_of_labels, escala, CenterLocation,
            axisFontSize, axisFontName, axisFontWeight, axisFontColor, axisFontAngle, axs,
        )

        axs.set_aspect("equal", adjustable="box")
        if not CenterLocation.S:
            axs.axis("off")
            axs.set_xlim(-1.25, 1.25)
            axs.set_ylim(-1.25, 1.25)

        title_txt = "\n".join(TitleString) if isinstance(TitleString, (list, tuple)) else str(TitleString)
        axs.set_title(
            title_txt,
            color=TitleColor,
            fontweight=titlefontweight,
            fontname=titlefontname,
            fontsize=titlefontsize,
            fontstyle=titlefontangle,
            pad=18,
        )

        if LegendType == 2:
            leyenda = CreateLegend(vwinds, lablegend, legendvariable, inverse)
            order_idx = list(range(len(vwinds) - 1, -1, -1)) if inverse else list(range(len(vwinds)))
            handles_ordered = [legend_handles[j] for j in reversed(order_idx)]
            l = axs.legend(
                handles_ordered,
                leyenda[1:],
                title=leyenda[0],
                ncol=len(handles_ordered) if legendori.lower() == "horizontal" else 1,
                frameon=False,
            )
            PrettyLegend(l, LegendColor, legendfontname, legendpos, legendori, legendfontsize, legendfontweight, legendfontangle)
        elif LegendType == 1:
            cmap_cb = LinearSegmentedColormap.from_list("windrose_cb", color, N=256)
            sm = cm.ScalarMappable(cmap=cmap_cb, norm=plt.Normalize(vmin=float(vwinds[0]), vmax=float(vwinds[-1])))
            sm.set_array([])
            pos_clean = colorbarpos.lower().replace("outside", "")
            ori = "horizontal" if pos_clean in ("north", "south") else "vertical"
            c = figure_handle.colorbar(sm, ax=axs, ticks=vwinds, orientation=ori)
            c.set_label(lablegend or "", color=LegendColor, fontsize=legendfontsize, fontname=legendfontname, fontweight=legendfontweight)
            c.ax.tick_params(colors=LegendBarColor, labelsize=legendbarfontsize)

        if ruler:
            K = -1.0 if ruler == "left" else 1.0
            circle_lab = np.concatenate([[0.0], circles])
            circle_pos = escalado(np.concatenate([[min_radius], radius]) * escala)
            max_cp = float(np.max(circle_pos))
            axs.plot(K * np.array([np.min(circle_pos), max_cp]) + CenterLocation.X, [CenterLocation.Y, CenterLocation.Y], "k", zorder=6)
            for i_r in range(len(circle_lab)):
                axs.plot([K * circle_pos[i_r] + CenterLocation.X] * 2, [CenterLocation.Y, CenterLocation.Y + 0.05 * max_cp], "-k", zorder=6)
                if i_r > 0:
                    mid_p = 0.5 * (circle_pos[i_r - 1] + circle_pos[i_r])
                    axs.plot([K * mid_p + CenterLocation.X] * 2, [CenterLocation.Y, CenterLocation.Y + 0.025 * max_cp], "-k", zorder=6)
                axs.text(
                    K * circle_pos[i_r] + CenterLocation.X,
                    CenterLocation.Y + 0.05 * max_cp,
                    f"{circle_lab[i_r]:g}%",
                    ha="center",
                    va="bottom",
                    fontname=frequencyFontName,
                    fontsize=frequencyFontSize,
                    fontweight=frequencyFontWeight,
                    fontstyle=frequencyFontAngle,
                    color=frequencyFontColor,
                    zorder=6,
                )

    count, speeds, directions, Table = CreateOutputs(count2, vwinds, N, n, RefN, RefE)
    return figure_handle, count, speeds, directions, Table, Others


def PivotTableCount(N, n, vwinds, speed, dir, NumberElements):
    count = np.zeros((len(N), len(vwinds)), dtype=float)
    upper_edges = np.append(vwinds[1:], np.inf)
    for i in range(len(N)):
        d1 = (N[i] - n) % 360.0
        d2 = N[i] + n
        if d1 > d2:
            cond = (dir >= d1) | (dir < d2)
        else:
            cond = (dir >= d1) & (dir < d2)
        spd_c = speed[cond]
        counter = np.array([np.sum((spd_c >= y_v) & (spd_c < z_v)) for y_v, z_v in zip(vwinds, upper_edges)], dtype=float)
        count[i, :] = np.cumsum(counter)
    count = count / NumberElements * 100.0
    return count


def DrawPatches(
    N, n, vwinds, count, colorfun, figcolor, min_radius, colors, inverse,
    axs, colormap_set, escala, CenterLocation, LineWidth, EdgeColorModified,
    EdgeColor, gap, EdgeAlpha, FaceAlpha, escalado, plotinback=True,
):
    if colors is None:
        if not colormap_set:
            name = str(colorfun)
            inv = False
            if name.startswith("inv_"):
                inv = True
                name = name[4:]
            elif len(name) > 3 and name.startswith("inv") and name not in plt.colormaps():
                warnings.warn('The "inv" prefix is deprecated; use "inv_" instead.')
                inv = True
                name = name[3:]
            if name == "parula" and "parula" not in plt.colormaps():
                name = "viridis"
            base = plt.get_cmap(name)(np.linspace(0.0, 1.0, 256))[:, :3]
            idx = np.linspace(0, 255, len(vwinds))
            color = np.column_stack([np.interp(idx, np.arange(256), base[:, c]) for c in range(3)])
            if inv:
                color = np.flipud(color)
        else:
            arr = np.asarray(colorfun, dtype=float)
            src = np.linspace(0, arr.shape[0] - 1, arr.shape[0])
            dst = np.linspace(0, arr.shape[0] - 1, len(vwinds))
            color = np.column_stack([np.interp(dst, src, arr[:, c]) for c in range(3)])
    else:
        if colors.shape[0] != len(vwinds):
            warnings.warn("'colors' rows != number of speed bins; interpolating as colormap.")
            src = np.linspace(0, colors.shape[0] - 1, colors.shape[0])
            dst = np.linspace(0, colors.shape[0] - 1, len(vwinds))
            color = np.column_stack([np.interp(dst, src, colors[:, c]) for c in range(3)])
        else:
            color = colors

    if inverse:
        count = np.column_stack([count[:, 0], np.diff(count, axis=1)])
        count = np.cumsum(np.fliplr(count), axis=1)

    z_order = 2 if plotinback else 5
    PTCH = [[None] * len(vwinds) for _ in range(len(N))]
    legend_handles = [None] * len(vwinds)
    nstar = n * (1.0 - min(1.0, max(0.0, gap)))

    for i in range(len(N)):
        for j in range(len(vwinds) - 1, -1, -1):
            r0 = count[i, j - 1] if j > 0 else 0.0
            r1 = count[i, j]
            r = escalado((np.array([r0, r1]) + min_radius) * escala)
            alpha = np.deg2rad(np.linspace(-nstar, nstar, 100) + N[i])
            x1 = r[0] * np.sin(alpha[::-1])
            y1 = r[0] * np.cos(alpha[::-1])
            xp = np.concatenate([x1, r[1] * np.sin(alpha)]) + CenterLocation.X
            yp = np.concatenate([y1, r[1] * np.cos(alpha)]) + CenterLocation.Y

            if not EdgeColorModified or (isinstance(EdgeColor, str) and EdgeColor.lower() == "normal"):
                h_c, s_c, v_c = colorsys.rgb_to_hsv(*color[j])
                EdgeCol = colorsys.hsv_to_rgb(h_c, s_c, v_c * 0.7)
            else:
                EdgeCol = EdgeColor

            poly = Polygon(
                np.column_stack([xp, yp]),
                closed=True,
                facecolor=(*color[j], FaceAlpha),
                edgecolor="none" if EdgeCol == "none" else (*to_rgb(EdgeCol), EdgeAlpha),
                linewidth=LineWidth,
                zorder=z_order,
            )
            axs.add_patch(poly)
            PTCH[i][j] = poly
            if legend_handles[j] is None:
                legend_handles[j] = poly

    return color, axs, PTCH, legend_handles


def FrequencyLabelsNormalize(count2, N, radius, escala, CenterLocation, frequencyFontSize, frequencyFontName, frequencyFontWeight, frequencyFontColor, frequencyFontAngle, axs):
    for j in range(len(N)):
        s = math.sin(math.radians(N[j]))
        c = math.cos(math.radians(N[j]))
        ha = "left" if c > 0 else ("right" if c < 0 else "center")
        va = "bottom" if s > 0 else ("top" if s < 0 else "center")
        axs.text(
            radius[-1] * c * escala + CenterLocation.X,
            radius[-1] * s * escala + CenterLocation.Y,
            f"{count2[j, -1]:g}%",
            ha=ha,
            va=va,
            fontsize=frequencyFontSize,
            fontname=frequencyFontName,
            fontweight=frequencyFontWeight,
            fontstyle=frequencyFontAngle,
            color=frequencyFontColor,
            zorder=6,
        )


def FrequencyLabels(circles, radius, angulo, escala, CenterLocation, rmin, frequencyFontSize, frequencyFontName, frequencyFontWeight, frequencyFontColor, frequencyFontAngle, escalado, axs):
    s = math.sin(math.radians(angulo))
    c = math.cos(math.radians(angulo))
    ha = "left" if c > 0 else ("right" if c < 0 else "center")
    va = "bottom" if s > 0 else ("top" if s < 0 else "center")
    for i in range(len(circles)):
        axs.text(
            c * escalado(radius[i] * escala) + CenterLocation.X,
            s * escalado(radius[i] * escala) + CenterLocation.Y,
            f"{circles[i]:g}%",
            ha=ha,
            va=va,
            fontsize=frequencyFontSize,
            fontname=frequencyFontName,
            fontweight=frequencyFontWeight,
            fontstyle=frequencyFontAngle,
            color=frequencyFontColor,
            zorder=6,
        )
    if rmin > 0:
        ha0 = "right" if c > 0 else ("left" if c < 0 else "center")
        va0 = "top" if s > 0 else ("bottom" if s < 0 else "center")
        axs.text(
            c * escalado(rmin * escala) + CenterLocation.X,
            s * escalado(rmin * escala) + CenterLocation.Y,
            "0%",
            ha=ha0,
            va=va0,
            fontsize=frequencyFontSize,
            fontname=frequencyFontName,
            fontweight=frequencyFontWeight,
            fontstyle=frequencyFontAngle,
            color=frequencyFontColor,
            zorder=6,
        )


def CardinalLabels(circlemax, labels, lots_of_labels, escala, CenterLocation, axisFontSize, axisFontName, axisFontWeight, axisFontColor, axisFontAngle, axs):
    kw = dict(fontsize=axisFontSize, fontname=axisFontName, fontweight=axisFontWeight, color=axisFontColor, fontstyle=axisFontAngle, zorder=6)
    if not lots_of_labels and isinstance(labels, SimpleNamespace):
        axs.text(circlemax * escala + CenterLocation.X, CenterLocation.Y, f" {labels.E}", ha="left", va="center", **kw)
        axs.text(-circlemax * escala + CenterLocation.X, CenterLocation.Y, f"{labels.W} ", ha="right", va="center", **kw)
        axs.text(CenterLocation.X, circlemax * escala + CenterLocation.Y, f"{labels.N}\n", ha="center", va="bottom", **kw)
        axs.text(CenterLocation.X, -circlemax * escala + CenterLocation.Y, f"\n{labels.S}", ha="center", va="top", **kw)
    elif labels:
        angles = np.linspace(0.0, 2.0 * np.pi, len(labels) + 1)[:-1]
        for i, ang in enumerate(angles):
            if not labels[i]:
                continue
            x = math.sin(ang)
            y = math.cos(ang)
            ha = "left" if x > 1e-5 else ("right" if x < -1e-5 else "center")
            va = "bottom" if y > 1e-5 else ("top" if y < -1e-5 else "center")
            axs.text(abs(circlemax) * x * escala + CenterLocation.X, abs(circlemax) * y * escala + CenterLocation.Y, labels[i], ha=ha, va=va, **kw)


def CreateLegend(vwinds, lablegend, legendvariable, inverse):
    leyenda = [None] * len(vwinds)
    orden = range(len(vwinds) - 1, -1, -1) if inverse else range(len(vwinds))
    cont = 0
    for j in orden:
        cont += 1
        if j == len(vwinds) - 1:
            s = rf"${legendvariable} \geq {vwinds[j]:g}$"
        else:
            op = "<" if vwinds[j] == 0 else r"\leq"
            s = rf"${vwinds[j]:g} {op} {legendvariable} < {vwinds[j + 1]:g}$"
        leyenda[len(vwinds) - cont] = s
    if not lablegend:
        lablegend = " "
    return [lablegend] + leyenda


def PrettyLegend(l, TextColor, legendfontname, legendpos, legendori, legendfontsize, legendfontweight, legendfontangle):
    loc_map = {
        "northwest": "upper left",
        "northeast": "upper right",
        "southwest": "lower left",
        "southeast": "lower right",
        "north": "upper center",
        "south": "lower center",
        "east": "center right",
        "west": "center left",
    }
    l._set_loc(loc_map.get(legendpos.lower(), "upper left"))
    for txt in l.get_texts():
        txt.set_color(TextColor)
        txt.set_fontname(legendfontname)
        txt.set_fontsize(legendfontsize)
        txt.set_fontweight(legendfontweight)
        txt.set_fontstyle(legendfontangle)
    if l.get_title():
        l.get_title().set_color(TextColor)
        l.get_title().set_fontname(legendfontname)
        l.get_title().set_fontsize(legendfontsize)
        l.get_title().set_fontweight(legendfontweight)
        l.get_title().set_fontstyle(legendfontangle)


def CreateOutputs(count, vwinds, N, n, RefN, RefE):
    count = np.column_stack([count[:, 0], np.diff(count, axis=1)])
    speeds = np.asarray(vwinds, dtype=float)
    directions = np.mod(RefN - N / 90.0 * (RefN - RefE), 360.0)
    edges = np.append(speeds, np.inf)

    i_ord = np.argsort(directions, kind="stable")
    directions = directions[i_ord]
    count = count[i_ord, :]

    wspeeds = [f"{'(' if edges[i] == 0 else '['}{edges[i]:g} , {edges[i + 1]:g})" for i in range(len(speeds))]
    wdirs = [f"[{(directions[i] - n) % 360.0:g} , {directions[i] + n:g})" for i in range(len(directions))]

    WindZeroFreqency = 100.0 - float(np.sum(count))
    if WindZeroFreqency / 100.0 <= np.finfo(float).eps:
        WindZeroFreqency = 0.0

    Table = [
        ["Frequencies (%)", "", "Wind Speed Interval"] + [""] * len(wspeeds),
        ["Direction Interval (°)", "Avg. Direction"] + wspeeds + ["TOTAL"],
    ]
    for i in range(len(directions)):
        Table.append([wdirs[i], float(directions[i])] + [float(v) for v in count[i, :]] + [float(np.sum(count[i, :]))])
    Table.append(["[0 , 360)", "TOTAL"] + [float(v) for v in np.sum(count, axis=0)] + [float(np.sum(count))])
    Table.append(["No Direction", "Wind Speed = 0"] + [""] * len(wspeeds) + [WindZeroFreqency])

    return count, speeds, directions, Table