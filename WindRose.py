import colorsys
import math
import warnings

import matplotlib.pyplot as plt
from matplotlib import cm
from matplotlib.colors import LinearSegmentedColormap, to_rgb
from matplotlib.patches import Polygon
from matplotlib.ticker import MaxNLocator
import numpy as np


def _parse_windrose_options(args, kwargs):
    """Normalize MATLAB-style paired args, list/tuple, dict, or Python kwargs into a lowercase dict."""
    opts = {}
    if len(args) == 1 and isinstance(args[0], dict):
        for k, v in args[0].items():
            opts[k.lower()] = v
    elif len(args) == 1 and isinstance(args[0], (list, tuple)):
        seq = args[0]
        if len(seq) % 2 != 0:
            raise ValueError("Options sequence must contain key-value pairs.")
        for i in range(0, len(seq), 2):
            opts[str(seq[i]).lower()] = seq[i + 1]
    elif len(args) % 2 == 0:
        for i in range(0, len(args), 2):
            opts[str(args[i]).lower()] = args[i + 1]
    else:
        raise ValueError("Inputs must be paired: wind_rose(direction, speed, 'Property', Value, ...)")

    for k, v in kwargs.items():
        opts[k.lower()] = v
    return opts


def _resolve_colormap(colorfun, n_speeds, colors_arg, colormap_set):
    """Resolve wind speed colors from custom RGB arrays or Matplotlib colormap names (including inv_ prefix)."""
    if colors_arg is not None and len(colors_arg) > 0:
        arr = np.asarray(colors_arg, dtype=float)
        if arr.shape[0] != n_speeds:
            warnings.warn("'colors' rows != number of speed bins; interpolating as colormap.")
            idx_src = np.linspace(0, arr.shape[0] - 1, arr.shape[0])
            idx_dst = np.linspace(0, arr.shape[0] - 1, n_speeds)
            return np.column_stack([np.interp(idx_dst, idx_src, arr[:, c]) for c in range(3)])
        return arr

    if colormap_set:
        arr = np.asarray(colorfun, dtype=float)
        idx_src = np.linspace(0, arr.shape[0] - 1, arr.shape[0])
        idx_dst = np.linspace(0, arr.shape[0] - 1, n_speeds)
        return np.column_stack([np.interp(idx_dst, idx_src, arr[:, c]) for c in range(3)])

    name = str(colorfun)
    inv = False
    if name.startswith("inv_"):
        inv = True
        name = name[4:]
    elif len(name) > 3 and name.startswith("inv") and name not in plt.colormaps():
        warnings.warn('Using "inv" prefix is deprecated; use "inv_" instead.')
        inv = True
        name = name[3:]

    # Map MATLAB's parula to viridis if parula is not registered in Matplotlib
    if name == "parula" and "parula" not in plt.colormaps():
        name = "viridis"

    cmap = plt.get_cmap(name)
    base = cmap(np.linspace(0.0, 1.0, 256))[:, :3]
    idx = np.linspace(0, 255, n_speeds)
    out = np.column_stack([np.interp(idx, np.arange(256), base[:, c]) for c in range(3)])
    if inv:
        out = np.flipud(out)
    return out


def _pivot_table_count(N, n, vwinds, speed, direction, num_elements):
    """Cumulative frequency (%) per direction sector and wind speed bin."""
    count = np.zeros((len(N), len(vwinds)), dtype=float)
    upper_edges = np.append(vwinds[1:], np.inf)
    for i, center in enumerate(N):
        d1 = (center - n) % 360.0
        d2 = center + n
        if d1 > d2:
            cond = (direction >= d1) | (direction < d2)
        else:
            cond = (direction >= d1) & (direction < d2)
        spd_in = speed[cond]
        counter = np.array(
            [np.sum((spd_in >= lo) & (spd_in < hi)) for lo, hi in zip(vwinds, upper_edges)],
            dtype=float,
        )
        count[i, :] = np.cumsum(counter)
    return count / num_elements * 100.0


def _create_outputs(count_cum, vwinds, N, n, ref_n, ref_e):
    """Build non-cumulative counts, sorted directions, and Excel-ready summary table."""
    count = np.column_stack([count_cum[:, 0], np.diff(count_cum, axis=1)])
    speeds = np.asarray(vwinds, dtype=float)
    directions = np.mod(ref_n - N / 90.0 * (ref_n - ref_e), 360.0)

    order = np.argsort(directions, kind="stable")
    directions = directions[order]
    count = count[order, :]

    edges = np.append(speeds, np.inf)
    wspeeds = [
        f"{'(' if edges[i] == 0 else '['}{edges[i]:g} , {edges[i + 1]:g})"
        for i in range(len(speeds))
    ]
    wdirs = [f"[{(d - n) % 360.0:g} , {d + n:g})" for d in directions]

    wind_zero_freq = 100.0 - float(np.sum(count))
    if wind_zero_freq / 100.0 <= np.finfo(float).eps:
        wind_zero_freq = 0.0

    table = []
    table.append(["Frequencies (%)", "", "Wind Speed Interval"] + [""] * len(wspeeds))
    table.append(["Direction Interval (°)", "Avg. Direction"] + wspeeds + ["TOTAL"])
    for idx in range(len(directions)):
        row = [wdirs[idx], float(directions[idx])] + [float(v) for v in count[idx, :]] + [float(np.sum(count[idx, :]))]
        table.append(row)
    table.append(["[0 , 360)", "TOTAL"] + [float(v) for v in np.sum(count, axis=0)] + [float(np.sum(count))])
    table.append(["No Direction", "Wind Speed = 0"] + [""] * len(wspeeds) + [wind_zero_freq])

    return count, speeds, directions, table


def wind_rose(direction, speed, *args, **kwargs):
    """
    Draw a Wind Rose and compute frequency tables.

    Returns
    -------
    tuple
        (figure_handle, count, speeds, directions, Table, Others)
    """
    direction = np.asarray(direction, dtype=float)
    speed = np.asarray(speed, dtype=float)
    if direction.shape != speed.shape:
        raise ValueError("Speed and Direction must be the same size.")

    opts = _parse_windrose_options(args, kwargs)

    # Defaults
    centered_in_0 = opts.get("centeredin0", True)
    ndirections = opts.get("ndirections", opts.get("ndir", opts.get("ndirs", 36)))
    freq_round = opts.get("freqround", None)
    n_freq_user = "nfreq" in opts
    n_freq = opts.get("nfreq", 5)
    speed_round = opts.get("speedround", None)
    n_speeds = opts.get("nspeeds", None)
    max_freq_user = "maxfrequency" in opts
    circlemax = opts.get("maxfrequency", None)
    freq_label_angle = opts.get("freqlabelangle", "auto")
    title_string = opts.get("titlestring", "Wind Rose")
    lab_legend = opts.get("lablegend", "Wind Speeds in m/s")
    legend_variable = opts.get("legendvariable", "u_w")
    height = opts.get("height", 600)
    width = opts.get("width", 600)
    figcolor = opts.get("figcolor", "w")
    text_color = opts.get("textcolor", "k")
    min_radius = opts.get("min_radius", 1.0 / 15.0)
    legend_type = opts.get("legendtype", 2)
    colors_arg = opts.get("colors", None)
    inverse = opts.get("inverse", False)
    vwinds = opts.get("vwinds", None)
    scalefactor = opts.get("scalefactor", 1.0)
    axs = opts.get("axes", None)
    consider_zero_neg = opts.get("zeroandnegative", False)
    text_font_name = opts.get("textfontname", "Helvetica")
    plot_in_back = not opts.get("plotontop", False)
    line_width = max(0.01, float(opts.get("edgewidth", 1.0)))
    edge_color_mod = "edgecolor" in opts
    edge_color = opts.get("edgecolor", "normal")
    legend_pos = opts.get("legendposition", "northwest")
    colorbar_pos = opts.get("legendposition", "east")
    legend_ori = opts.get("legendorientation", "vertical")
    analysis = opts.get("analysismode", False)
    gap = float(opts.get("gap", 0.0))
    edge_alpha = float(opts.get("edgealpha", 1.0))
    face_alpha = float(opts.get("facealpha", 1.0))
    normalization = opts.get("normalize", False)
    logscale = opts.get("logscale", False)
    logfactor = float(opts.get("logfactor", 10.0))
    circles_user = "freqs" in opts
    circles_in = opts.get("freqs", None)

    if logscale and logfactor <= 1:
        raise ValueError("logfactor must be greater than 1")

    # Colormap
    colorfun = opts.get("cmap", opts.get("colormap", opts.get("colmap", "parula")))
    colormap_set = not isinstance(colorfun, str)

    # Reference angles
    if ("anglenorth" in opts) != ("angleeast" in opts):
        raise ValueError("Reference angles need to be specified for both AngleEast and AngleNorth.")
    ref_n = opts.get("anglenorth", 90.0)
    ref_e = opts.get("angleeast", 0.0)
    if abs(ref_n - ref_e) != 90:
        raise ValueError("The angles specified for north and east must differ by 90 degrees.")

    # Labels & grid
    labels_opt = opts.get("labels", None)
    lots_of_labels = False
    n_grid_radius = opts.get("radialgridnumber", 12)
    if labels_opt is not None:
        if isinstance(labels_opt, str):
            lots_of_labels = True
            label = [labels_opt] if labels_opt else []
        elif len(labels_opt) == 4:
            label = {"N": labels_opt[0], "E": labels_opt[1], "S": labels_opt[2], "W": labels_opt[3]}
        else:
            lots_of_labels = True
            label = list(labels_opt)
            if "radialgridnumber" not in opts:
                n_grid_radius = len(label)
    else:
        label = {
            "N": opts.get("labelnorth", "N"),
            "E": opts.get("labeleast", "E"),
            "S": opts.get("labelsouth", "S"),
            "W": opts.get("labelwest", "W"),
        }

    radial_grid_color = opts.get("radialgridcolor", opts.get("gridcolor", "k"))
    circular_grid_color = opts.get("circulargridcolor", opts.get("gridcolor", "k"))
    radial_grid_style = opts.get("radialgridstyle", opts.get("gridstyle", "-"))
    circular_grid_style = opts.get("circulargridstyle", opts.get("gridstyle", "-"))
    radial_grid_width = opts.get("radialgridwidth", opts.get("gridwidth", 0.5))
    circular_grid_width = opts.get("circulargridwidth", opts.get("gridwidth", 0.5))
    radial_grid_alpha = opts.get("radialgridalpha", opts.get("gridalpha", 0.3))
    circular_grid_alpha = opts.get("circulargridalpha", opts.get("gridalpha", 0.3))

    # Center location
    xy_set = any(k in opts for k in ("x", "y", "centerlocation"))
    if "centerlocation" in opts:
        center_x, center_y = opts["centerlocation"][0], opts["centerlocation"][1]
    else:
        center_x = opts.get("x", 0.0)
        center_y = opts.get("y", 0.0)

    # Typography
    freq_font = {
        "fontsize": opts.get("frequencyfontsize", 10),
        "fontname": opts.get("frequencyfontname", text_font_name),
        "fontweight": opts.get("frequencyfontweight", "normal"),
        "fontstyle": opts.get("frequencyfontangle", "normal"),
        "color": opts.get("frequencyfontcolor", text_color),
    }
    axis_font = {
        "fontsize": opts.get("axesfontsize", 10),
        "fontname": opts.get("axesfontname", text_font_name),
        "fontweight": opts.get("axesfontweight", "normal"),
        "fontstyle": opts.get("axesfontangle", "normal"),
        "color": opts.get("axesfontcolor", text_color),
    }
    title_font = {
        "fontsize": opts.get("titlefontsize", 12),
        "fontname": opts.get("titlefontname", text_font_name),
        "fontweight": opts.get("titlefontweight", "bold"),
        "fontstyle": opts.get("titlefontangle", "normal"),
        "color": opts.get("titlecolor", text_color),
    }
    legend_color = opts.get("legendcolor", text_color)
    legend_fontsize = opts.get("legendfontsize", 10)
    legend_fontname = opts.get("legendfontname", text_font_name)
    legend_fontweight = opts.get("legendfontweight", "normal")
    legend_fontangle = opts.get("legendfontangle", "normal")
    legendbar_color = opts.get("legendbarcolor", legend_color)
    legendbar_fontsize = opts.get("legendbarfontsize", legend_fontsize)

    if vwinds is not None:
        vwinds = np.unique(np.asarray(vwinds, dtype=float).ravel())
        n_speeds = len(vwinds)

    if inverse:
        if isinstance(colorfun, str):
            colorfun = f"inv_{colorfun}" if not colorfun.startswith("inv_") else colorfun[4:]
        if colors_arg is not None:
            colors_arg = np.flipud(np.asarray(colors_arg, dtype=float))

    # Prepare data
    speed = speed.ravel()
    direction = direction.ravel()
    num_elements = direction.size
    dir_conv = np.mod((ref_n - direction) / (ref_n - ref_e) * 90.0, 360.0)
    if not consider_zero_neg:
        valid = speed > 0
        dir_conv = dir_conv[valid]
        speed = speed[valid]

    # Direction bins
    N = np.linspace(0.0, 360.0, ndirections + 1)[:-1]
    n = 180.0 / ndirections
    if not centered_in_0:
        N = N + n

    # Speed bins
    if vwinds is None:
        if speed_round is not None:
            if n_speeds is None:
                n_speeds = 6
            vmax = math.ceil(float(np.max(speed)) / speed_round) * speed_round if speed.size else speed_round
            if vmax == 0:
                vmax = speed_round
            vwinds = np.linspace(0.0, vmax, n_speeds)
        else:
            locator = MaxNLocator(nbins=7)
            ticks = locator.tick_values(float(np.min(speed)) if speed.size else 0.0, float(np.max(speed)) if speed.size else 1.0)
            ticks = ticks[ticks >= 0] if not consider_zero_neg else ticks
            vwinds = ticks[:-1] if len(ticks) > 1 else ticks
            if n_speeds is not None:
                vwinds = np.linspace(float(np.min(vwinds)), float(np.max(vwinds)), n_speeds)

    # Histogram
    count = _pivot_table_count(N, n, vwinds, speed, dir_conv, num_elements)
    count2 = count.copy()

    if freq_round is None:
        locator = MaxNLocator(nbins=6)
        ticks = locator.tick_values(0.0, float(np.max(count)) if count.size else 1.0)
        freq_round = float(np.mean(np.diff(ticks))) if len(ticks) > 1 else 1.0

    if normalization:
        denom = np.where(count[:, -1:] == 0, 1.0, count[:, -1:])
        count = count / denom

    # Frequency label angle
    ruler = False
    if isinstance(freq_label_angle, str):
        fla_low = freq_label_angle.lower()
        if fla_low == "auto":
            idxmin = int(np.argmin(count[:, -1]))
            freq_label_angle = 90.0 - N[idxmin]
        elif fla_low == "none":
            freq_label_angle = np.nan
        elif fla_low in ("ruler", "rulerright"):
            ruler = "right"
            freq_label_angle = None
        elif fla_low == "rulerleft":
            ruler = "left"
            freq_label_angle = None

    if circlemax is None:
        circlemax = math.ceil(float(np.max(count)) / freq_round) * freq_round if count.size else freq_round
        if circlemax == 0:
            circlemax = freq_round

    if not circles_user:
        circles = np.linspace(0.0, circlemax, n_freq + 1)[1:]
    else:
        circles = np.asarray(circles_in, dtype=float)
        circles = circles[circles > 0]
        circlemax1 = circlemax
        circlemax = max(circlemax1, float(np.max(circles)))
        if circlemax > circlemax1:
            if max_freq_user:
                warnings.warn("Maximum frequency has been overridden by user-defined frequencies.")
        else:
            circles = np.append(circles, circlemax1)
            warnings.warn("User-defined frequencies have been extended to include the maximum frequency.")

    min_radius_abs = min_radius * circlemax
    radiusmax = circlemax + min_radius_abs
    escala = scalefactor / radiusmax

    if logscale:
        def escalado(val):
            return (
                np.log(1.0 + (logfactor - 1.0) * (val / escala - min_radius_abs) / (radiusmax - min_radius_abs))
                / np.log(logfactor)
                * (radiusmax - min_radius_abs)
                * escala
                + min_radius_abs * escala
            )

        if not n_freq_user and not circles_user:
            z = int(round(math.log(logfactor) / math.log(10.0)))
            if z > 0:
                f = (0.5) ** np.arange(z, 0, -1)
                circles = np.concatenate([circles[0] * f, circles])
                n_freq += z
    else:
        def escalado(val):
            return val

    radius = circles + min_radius_abs
    others = {
        "MaxFrequency": circlemax,
        "nFrequencies": n_freq,
        "freqs": circles,
    }

    # Plotting
    figure_handle = None
    if not analysis:
        is_axis_empty = axs is None
        if not xy_set:
            if is_axis_empty:
                dpi = 100
                figure_handle, axs = plt.subplots(figsize=(width / dpi, height / dpi), dpi=dpi, facecolor=figcolor)
            else:
                figure_handle = axs.figure
        else:
            axs = plt.gca() if axs is None else axs
            figure_handle = axs.figure

        axs.set_facecolor(figcolor)
        color_rgb = _resolve_colormap(colorfun, len(vwinds), colors_arg, colormap_set)

        plot_count = count.copy()
        if inverse:
            non_cum = np.column_stack([plot_count[:, 0], np.diff(plot_count, axis=1)])
            plot_count = np.cumsum(np.fliplr(non_cum), axis=1)

        z_patches = 2 if plot_in_back else 5
        z_grid = 3

        # Draw patches
        nstar = n * (1.0 - min(1.0, max(0.0, gap)))
        legend_handles = [None] * len(vwinds)
        for i in range(len(N)):
            for j in range(len(vwinds) - 1, -1, -1):
                r0 = plot_count[i, j - 1] if j > 0 else 0.0
                r1 = plot_count[i, j]
                r_pair = escalado((np.array([r0, r1]) + min_radius_abs) * escala)

                alpha_deg = np.linspace(-nstar, nstar, 100) + N[i]
                alpha_rad = np.deg2rad(alpha_deg)
                x1 = r_pair[0] * np.sin(alpha_rad[::-1])
                y1 = r_pair[0] * np.cos(alpha_rad[::-1])
                xp = np.concatenate([x1, r_pair[1] * np.sin(alpha_rad)]) + center_x
                yp = np.concatenate([y1, r_pair[1] * np.cos(alpha_rad)]) + center_y

                fc = color_rgb[j]
                if not edge_color_mod or (isinstance(edge_color, str) and edge_color.lower() == "normal"):
                    h_c, s_c, v_c = colorsys.rgb_to_hsv(*fc)
                    ec = colorsys.hsv_to_rgb(h_c, s_c, v_c * 0.7)
                else:
                    ec = edge_color

                poly = Polygon(
                    np.column_stack([xp, yp]),
                    closed=True,
                    facecolor=(*fc, face_alpha),
                    edgecolor="none" if ec == "none" else (*to_rgb(ec), edge_alpha),
                    linewidth=line_width,
                    zorder=z_patches,
                )
                axs.add_patch(poly)
                if legend_handles[j] is None:
                    legend_handles[j] = poly

        # Circular and radial grid
        theta_c = np.linspace(0.0, 2.0 * np.pi, 401)
        cx, cy = np.cos(theta_c), np.sin(theta_c)
        for r_c in radius[:-1]:
            rr_s = escalado(r_c * escala)
            axs.plot(
                cx * rr_s + center_x,
                cy * rr_s + center_y,
                linestyle=circular_grid_style,
                color=circular_grid_color,
                linewidth=circular_grid_width,
                alpha=circular_grid_alpha,
                zorder=z_grid,
            )
        axs.plot(cx * min_radius_abs * escala + center_x, cy * min_radius_abs * escala + center_y, "-", color=circular_grid_color, linewidth=circular_grid_width, zorder=z_grid)
        axs.plot(cx * radiusmax * escala + center_x, cy * radiusmax * escala + center_y, "-", color=circular_grid_color, linewidth=circular_grid_width, zorder=z_grid)

        axis_angles = np.linspace(0.0, 360.0, n_grid_radius + 1)[:-1] + 90.0
        r_pair_grid = escalado(np.array([min_radius_abs, radiusmax]) * escala)
        for ang in axis_angles:
            rad = math.radians(ang)
            axs.plot(
                r_pair_grid * math.cos(rad) + center_x,
                r_pair_grid * math.sin(rad) + center_y,
                linestyle=radial_grid_style,
                color=radial_grid_color,
                linewidth=radial_grid_width,
                alpha=radial_grid_alpha,
                zorder=z_grid,
            )

        # Frequency labels
        if normalization:
            for j_dir, ang in enumerate(90.0 - N):
                s_a, c_a = math.sin(math.radians(ang)), math.cos(math.radians(ang))
                ha = "left" if c_a > 0 else ("right" if c_a < 0 else "center")
                va = "bottom" if s_a > 0 else ("top" if s_a < 0 else "center")
                axs.text(
                    radius[-1] * c_a * escala + center_x,
                    radius[-1] * s_a * escala + center_y,
                    f"{count2[j_dir, -1]:g}%",
                    ha=ha,
                    va=va,
                    zorder=6,
                    **freq_font,
                )
        elif freq_label_angle is not None and not np.isnan(freq_label_angle):
            s_a = math.sin(math.radians(freq_label_angle))
            c_a = math.cos(math.radians(freq_label_angle))
            ha = "left" if c_a > 0 else ("right" if c_a < 0 else "center")
            va = "bottom" if s_a > 0 else ("top" if s_a < 0 else "center")
            for c_val, r_val in zip(circles, radius):
                axs.text(
                    c_a * escalado(r_val * escala) + center_x,
                    s_a * escalado(r_val * escala) + center_y,
                    f"{c_val:g}%",
                    ha=ha,
                    va=va,
                    zorder=6,
                    **freq_font,
                )
            if min_radius_abs > 0:
                ha0 = "right" if c_a > 0 else ("left" if c_a < 0 else "center")
                va0 = "top" if s_a > 0 else ("bottom" if s_a < 0 else "center")
                axs.text(
                    c_a * escalado(min_radius_abs * escala) + center_x,
                    s_a * escalado(min_radius_abs * escala) + center_y,
                    "0%",
                    ha=ha0,
                    va=va0,
                    zorder=6,
                    **freq_font,
                )

        # Ruler
        if ruler:
            k_dir = -1.0 if ruler == "left" else 1.0
            circle_lab = np.concatenate([[0.0], circles])
            circle_pos = escalado(np.concatenate([[min_radius_abs], radius]) * escala)
            max_cp = float(np.max(circle_pos))
            axs.plot(k_dir * np.array([np.min(circle_pos), max_cp]) + center_x, [center_y, center_y], "k", zorder=6)
            for idx_r, (lab_v, pos_v) in enumerate(zip(circle_lab, circle_pos)):
                axs.plot([k_dir * pos_v + center_x, k_dir * pos_v + center_x], [center_y, center_y + 0.05 * max_cp], "-k", zorder=6)
                if idx_r > 0:
                    mid_p = 0.5 * (circle_pos[idx_r - 1] + pos_v)
                    axs.plot([k_dir * mid_p + center_x, k_dir * mid_p + center_x], [center_y, center_y + 0.025 * max_cp], "-k", zorder=6)
                axs.text(k_dir * pos_v + center_x, center_y + 0.05 * max_cp, f"{lab_v:g}%", ha="center", va="bottom", zorder=6, **freq_font)

        # Cardinal labels
        if not lots_of_labels and isinstance(label, dict):
            axs.text(radiusmax * escala + center_x, center_y, f" {label['E']}", ha="left", va="center", zorder=6, **axis_font)
            axs.text(-radiusmax * escala + center_x, center_y, f"{label['W']} ", ha="right", va="center", zorder=6, **axis_font)
            axs.text(center_x, radiusmax * escala + center_y, f"{label['N']}\n", ha="center", va="bottom", zorder=6, **axis_font)
            axs.text(center_x, -radiusmax * escala + center_y, f"\n{label['S']}", ha="center", va="top", zorder=6, **axis_font)
        elif label:
            angles = np.linspace(0.0, 2.0 * np.pi, len(label) + 1)[:-1]
            for ang_rad, txt in zip(angles, label):
                if not txt:
                    continue
                lx, ly = math.sin(ang_rad), math.cos(ang_rad)
                ha = "left" if lx > 1e-5 else ("right" if lx < -1e-5 else "center")
                va = "bottom" if ly > 1e-5 else ("top" if ly < -1e-5 else "center")
                axs.text(
                    abs(radiusmax) * lx * escala + center_x,
                    abs(radiusmax) * ly * escala + center_y,
                    txt,
                    ha=ha,
                    va=va,
                    zorder=6,
                    **axis_font,
                )

        axs.set_aspect("equal", adjustable="box")
        if not xy_set:
            axs.axis("off")
            axs.set_xlim(-1.25, 1.25)
            axs.set_ylim(-1.25, 1.25)

        # Title
        title_txt = "\n".join(title_string) if isinstance(title_string, (list, tuple)) else str(title_string)
        axs.set_title(title_txt, pad=18, **title_font)

        # Legend
        if legend_type == 2:
            order_idx = range(len(vwinds) - 1, -1, -1) if inverse else range(len(vwinds))
            labels_leg = []
            handles_leg = []
            for j in reversed(list(order_idx)):
                if j == len(vwinds) - 1:
                    s_txt = rf"${legend_variable} \geq {vwinds[j]:g}$"
                else:
                    op = "<" if vwinds[j] == 0 else r"\leq"
                    s_txt = rf"${vwinds[j]:g} {op} {legend_variable} < {vwinds[j + 1]:g}$"
                labels_leg.append(s_txt)
                handles_leg.append(legend_handles[j])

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
            leg = axs.legend(
                handles_leg,
                labels_leg,
                title=lab_legend,
                loc=loc_map.get(legend_pos.lower(), "upper left"),
                ncol=len(handles_leg) if legend_ori.lower() == "horizontal" else 1,
                frameon=False,
                prop={"family": legend_fontname, "size": legend_fontsize, "weight": legend_fontweight, "style": legend_fontangle},
            )
            for txt in leg.get_texts():
                txt.set_color(legend_color)
            if leg.get_title():
                leg.get_title().set_color(legend_color)
                leg.get_title().set_fontsize(legend_fontsize)
        elif legend_type == 1:
            cmap_cb = LinearSegmentedColormap.from_list("windrose_cb", color_rgb, N=256)
            norm = plt.Normalize(vmin=float(vwinds[0]), vmax=float(vwinds[-1]))
            sm = cm.ScalarMappable(cmap=cmap_cb, norm=norm)
            sm.set_array([])
            pos_clean = colorbar_pos.lower().replace("outside", "")
            ori = "horizontal" if pos_clean in ("north", "south") else "vertical"
            cb = figure_handle.colorbar(sm, ax=axs, ticks=vwinds, orientation=ori)
            cb.set_label(lab_legend, color=legend_color, fontsize=legend_fontsize)
            cb.ax.tick_params(colors=legendbar_color, labelsize=legendbar_fontsize)

    count_out, speeds_out, directions_out, table_out = _create_outputs(count2, vwinds, N, n, ref_n, ref_e)
    return figure_handle, count_out, speeds_out, directions_out, table_out, others