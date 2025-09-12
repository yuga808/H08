# -*- coding: utf-8 -*-
"""
H08 map drawer (paper-ready, absolute paths, discrete/continuous colorbar)
- Titles: absolute file paths
- Home root: HOME_DIR; file paths can be absolute or relative to HOME_DIR
- Supports .gl5 (5-min 2D), .g5o (5-min 1D), .hlf (0.5deg 2D), .hlo (0.5deg 1D)
- Lat/Lon ticks for publication
- Colorbar:
  - UNIFY_COLORBAR True/False
  - SHARED_COLORBAR True/False (use with UNIFY_COLORBAR)
  - COLORBAR_MODE: "continuous" or "discrete"
  - discrete: user BOUNDARIES or auto N_BINS (log: logspace, linear: linspace)
"""

import os
import numpy as np
import matplotlib.pyplot as plt
import cartopy.crs as ccrs
import cartopy.feature as cfeature
from matplotlib.colors import LogNorm, Normalize, BoundaryNorm, ListedColormap
from cartopy.mpl.ticker import LongitudeFormatter, LatitudeFormatter
from matplotlib.ticker import LogLocator, LogFormatterMathtext, ScalarFormatter, MaxNLocator

# ========== USER SETTINGS (edit here) ==========
# Project home directory (former "../../" root)
HOME_DIR = "/home/takahashi/H08/H08_20240718"

# File paths: absolute, or relative to HOME_DIR
FILE_PATHS = [
#met/dat
#    "met/dat/Prcp____/M370____20410000.hlf",
#    "met/dat/Prcp____/M370____20410000.hlo",
#    "met/dat/Prcp____/M370____20410000.gl5",
#    "met/dat/Prcp____/M370____20410000.g5o",
#    "met/dat/Rainf___/M370____20410101.g5o",

#lnd/out
#    "lnd/out/Qtot____/M370LR__20410101.g5o",
#    "lnd/out/Qtot____/M370N_C_20410101.g5o",
    "lnd/out/Qsb_____/M370LR__20410100.g5o",

#riv/out
#    "riv/out/riv_out_/M370LR__20410100.g5o",
#    "riv/out/riv_out_/M370N_C_20410101.g5o",
    # Add more files if needed...
]

# Project home directory (former "../../" root)
HOME_DIR = "/home/takahashi/H08/H08_20240718"

# Mapping files directory (relative to HOME_DIR or absolute)
MAP_BASE_REL = "map/dat/l2x_l2y_"   # <= add this line back

# Title path style: "relative_to_home" (default), "basename", or "absolute"
TITLE_PATH_MODE = "relative_to_home"

# Scale: "log" or "linear"
SCALE_MODE = "log"
#SCALE_MODE = "linear"
MASK_NONPOS_FOR_LOG = True

# Colorbar continuity: "continuous" or "discrete"
COLORBAR_MODE = "continous"
#COLORBAR_MODE = "discrete"

# Discrete scheme when BOUNDARIES is None: "equal_interval", "log_equal", or "quantile"
DISCRETE_SCHEME = "log_equal"
N_BINS = 7
# Explicit boundaries override scheme if given (strictly increasing)
BOUNDARIES = None          # e.g., [0,0.1,0.2,0.3,0.5,1.0]
DISCRETE_TICKS_AT = "edges"  # "edges" or "centers"

# vmin/vmax selection
VMIN_VMAX_MODE = "percentile"  # "percentile" or "fixed"
P_LO, P_HI = 2, 98
FIXED_VMIN = None
FIXED_VMAX = None

# Unify colorbar across plots
UNIFY_COLORBAR = True
SHARED_COLORBAR = False # if True, draw a single shared colorbar (use with UNIFY_COLORBAR)

# Map & color options
CMAP = "RdBu"
CBAR_LABEL = "Value"
NAN_COLOR   = None       # e.g., (0.9,0.9,0.9,1)
UNDER_COLOR = None        # e.g., (0.8,0.8,0.8,1)
OVER_COLOR  = None        # e.g., (0.2,0.2,0.2,1)
EXTEND = "neither"        # "neither", "min", "max", "both"

# Log formatting
LOG_BASE = 10.0
LOG_MAJOR_LOCATOR = LogLocator(base=LOG_BASE)
LOG_MINOR_LOCATOR = LogLocator(base=LOG_BASE, subs=np.arange(2,10)*0.1)
LOG_FORMATTER = LogFormatterMathtext(base=LOG_BASE)
SHOW_LOG_MINOR_TICKS = False

# Linear formatting
LINEAR_MAX_NTICKS = 6
LINEAR_USE_SCI = True
LINEAR_SCI_POWERLIMITS = (-3, 3)

# Map decorations
APPLY_FLIP = False
ADD_COASTLINES = True
ADD_BORDERS = True
TICK_STEP_LON = 60
TICK_STEP_LAT = 30
GRIDLINE_STYLE = dict(linestyle=":", linewidth=0.5, alpha=0.6)

# Layout & output
MAX_COLS = 2
SUBPLOT_W, SUBPLOT_H = 8.0, 4.8
TITLE_FONTSIZE = 9
SAVE_PNG = False
SAVE_DIR_REL = "met/png"
FIG_DPI = 300
# =========================================================

def make_abs(root, p):
    return p if os.path.isabs(p) else os.path.abspath(os.path.join(root, p))

HOME_DIR = os.path.abspath(HOME_DIR)
FILE_PATHS = [make_abs(HOME_DIR, p) for p in FILE_PATHS]
MAP_BASE = make_abs(HOME_DIR, MAP_BASE_REL)
SAVE_DIR = make_abs(HOME_DIR, SAVE_DIR_REL)

# Grid registry
GRID_REGISTRY = {
    "gl5": {"nx":4320,"ny":2160,"lon_res":1/12,"lat_res":1/12,"l2x":None,"l2y":None,"exts":[".gl5"]},
    "g5o": {"nx":4320,"ny":2160,"lon_res":1/12,"lat_res":1/12,
            "l2x":os.path.join(MAP_BASE,"l2x.g5o.txt"),"l2y":os.path.join(MAP_BASE,"l2y.g5o.txt"),"exts":[".g5o"]},
    "hlf": {"nx":720,"ny":360,"lon_res":0.5,"lat_res":0.5,"l2x":None,"l2y":None,"exts":[".hlf"]},
    "hlo": {"nx":720,"ny":360,"lon_res":0.5,"lat_res":0.5,
            "l2x":os.path.join(MAP_BASE,"l2x.hlo.txt"),"l2y":os.path.join(MAP_BASE,"l2y.hlo.txt"),"exts":[".hlo"]},
}

def load_l2xy(l2x_path, l2y_path):
    if (l2x_path is None) or (l2y_path is None): return None, None
    if (not os.path.exists(l2x_path)) or (not os.path.exists(l2y_path)): return None, None
    l2x = np.loadtxt(l2x_path, dtype=float).astype(np.int64) - 1
    l2y = np.loadtxt(l2y_path, dtype=float).astype(np.int64) - 1
    return l2x, l2y

def guess_grid_and_dim(path):
    ext = os.path.splitext(path)[1].lower()
    nbytes = os.path.getsize(path)
    if nbytes % 4 != 0: raise ValueError("Size not multiple of 4 bytes.")
    NL = nbytes // 4
    cand = [k for k,c in GRID_REGISTRY.items() if ext in c["exts"]]
    cand += [k for k in GRID_REGISTRY if k not in cand]
    for key in cand:
        c = GRID_REGISTRY[key]; nx,ny = c["nx"], c["ny"]
        l2x,l2y = load_l2xy(c["l2x"], c["l2y"]); l2_len = None if l2x is None else len(l2x)
        if NL == nx*ny: return key,"2D",c
        if (l2_len is not None) and (NL == l2_len): return key,"1D",c
    raise ValueError(f"Cannot infer grid for NL={NL} (ext={ext}).")

def to_2d(data1d, dim_type, cfg):
    nx,ny = cfg["nx"], cfg["ny"]
    if dim_type == "2D": return data1d.reshape((ny,nx))
    l2x,l2y = load_l2xy(cfg["l2x"], cfg["l2y"])
    if l2x is None or l2y is None: raise RuntimeError("Missing l2x/l2y for 1D.")
    arr = np.full((ny,nx), np.nan, dtype=np.float32)
    arr[l2y, l2x] = data1d.astype(np.float32)
    return arr

def build_lonlat(nx,ny,lon_res,lat_res):
    lats = np.linspace(90-lat_res/2, -90+lat_res/2, ny)
    lons = np.linspace(-180+lon_res/2, 180-lon_res/2, nx)
    return np.meshgrid(lons, lats)

def add_lonlat_ticks(ax):
    xticks = np.arange(-180, 181, TICK_STEP_LON)
    yticks = np.arange(-90,  91, TICK_STEP_LAT)
    ax.set_xticks(xticks, crs=ccrs.PlateCarree())
    ax.set_yticks(yticks, crs=ccrs.PlateCarree())
    ax.xaxis.set_major_formatter(LongitudeFormatter(zero_direction_label=True))
    ax.yaxis.set_major_formatter(LatitudeFormatter())
    ax.gridlines(xlocs=xticks, ylocs=yticks, draw_labels=False, **GRIDLINE_STYLE)

def robust_range(A, p_lo=5, p_hi=95):
    valid = np.isfinite(A)
    if not np.any(valid): return None, None
    vals = A[valid]
    vmin = float(np.nanpercentile(vals, p_lo))
    vmax = float(np.nanpercentile(vals, p_hi))
    if np.isclose(vmin, vmax):
        vmin, vmax = float(np.nanmin(vals)), float(np.nanmax(vals))
        if np.isclose(vmin, vmax):
            eps = 1e-12 if vmax == 0 else abs(vmax)*1e-6
            return vmin-eps, vmax+eps
    return vmin, vmax

def discrete_boundaries_from_data(values, vmin, vmax, scheme, n_bins):
    vals = values[np.isfinite(values)]
    if vals.size == 0: return np.linspace(vmin, vmax, n_bins+1)
    if scheme == "quantile":
        qs = np.linspace(0, 100, n_bins+1)
        return np.unique(np.nanpercentile(vals, qs))
    if scheme == "log_equal":
        if vmin <= 0:  # ensure positive
            pos = vals[vals > 0]
            if pos.size == 0: return np.linspace(vmin, vmax, n_bins+1)
            vmin = max(np.nanmin(pos), 1e-30)
        return np.logspace(np.log10(vmin), np.log10(max(vmax, vmin*1.001)), n_bins+1)
    # equal_interval
    return np.linspace(vmin, vmax, n_bins+1)

def title_for(path):
    if TITLE_PATH_MODE == "basename":
        return os.path.basename(path)
    if TITLE_PATH_MODE == "absolute":
        return path
    # relative_to_home
    try:
        rel = os.path.relpath(path, HOME_DIR)
    except ValueError:
        rel = path
    return rel

# ---- Preload arrays ----
plots = []
for p in FILE_PATHS:
    if not os.path.exists(p):
        plots.append({"path": p, "error": "not found"}); continue
    key, dim, cfg = guess_grid_and_dim(p)
    data = np.fromfile(p, dtype=np.float32)
    arr = to_2d(data, dim, cfg)
    if APPLY_FLIP: arr = arr[::-1, :]
    plots.append({"path": p, "arr": arr, "cfg": cfg})

# ---- Global vmin/vmax and boundaries (if unify) ----
global_vmin = global_vmax = None
global_boundaries = None

# Pool values for stats
def pooled_values(mask_log):
    all_vals = []
    for it in plots:
        if "arr" not in it: continue
        a = it["arr"]
        if mask_log: a = np.where(a > 0, a, np.nan)
        all_vals.append(a)
    return np.concatenate([x.ravel() for x in all_vals]) if all_vals else np.array([])

if VMIN_VMAX_MODE == "fixed" and FIXED_VMIN is not None and FIXED_VMAX is not None:
    global_vmin, global_vmax = float(FIXED_VMIN), float(FIXED_VMAX)
elif UNIFY_COLORBAR:
    base_vals = pooled_values(MASK_NONPOS_FOR_LOG and SCALE_MODE=="log")
    if base_vals.size:
        vmin, vmax = robust_range(base_vals, P_LO, P_HI)
        if (vmin is not None) and (vmax is not None):
            global_vmin, global_vmax = vmin, vmax
            if SCALE_MODE == "log" and global_vmin <= 0:
                pos = base_vals[base_vals > 0]
                if pos.size: global_vmin = max(np.nanmin(pos), 1e-30)

if COLORBAR_MODE == "discrete" and UNIFY_COLORBAR:
    if BOUNDARIES is not None:
        global_boundaries = np.asarray(BOUNDARIES, dtype=float)
    elif (global_vmin is not None) and (global_vmax is not None):
        base_vals = pooled_values(MASK_NONPOS_FOR_LOG and SCALE_MODE=="log")
        global_boundaries = discrete_boundaries_from_data(base_vals, global_vmin, global_vmax,
                                                          DISCRETE_SCHEME, N_BINS)

# ---- Figure layout ----
n = len(FILE_PATHS)
cols = min(MAX_COLS, max(1, n))
rows = (n + cols - 1) // cols
fig_w, fig_h = SUBPLOT_W*cols, SUBPLOT_H*rows
proj = ccrs.PlateCarree()
fig, axes = plt.subplots(rows, cols, figsize=(fig_w, fig_h), subplot_kw={'projection': proj})
axes = np.atleast_1d(axes).flatten()

shared_mappable = None
shared_norm = None
shared_cmap = None

def apply_cmap_controls(cmap):
    if NAN_COLOR is not None: cmap.set_bad(NAN_COLOR)
    if UNDER_COLOR is not None: cmap.set_under(UNDER_COLOR)
    if OVER_COLOR  is not None: cmap.set_over(OVER_COLOR)
    return cmap

for i, it in enumerate(plots):
    ax = axes[i]
    ax.set_global()
    if ADD_COASTLINES: ax.coastlines()
    if ADD_BORDERS: ax.add_feature(cfeature.BORDERS, linestyle=':')

    ax.set_title(title_for(it["path"]), fontsize=TITLE_FONTSIZE)

    if "error" in it:
        ax.text(0.5, 0.5, it["error"], ha="center", va="center", transform=ax.transAxes)
        add_lonlat_ticks(ax); continue

    arr = it["arr"]; cfg = it["cfg"]
    nx, ny = cfg["nx"], cfg["ny"]
    lon_grid, lat_grid = build_lonlat(nx, ny, cfg["lon_res"], cfg["lat_res"])

    # choose vmin/vmax
    if VMIN_VMAX_MODE == "fixed" and FIXED_VMIN is not None and FIXED_VMAX is not None:
        vmin, vmax = float(FIXED_VMIN), float(FIXED_VMAX)
    elif UNIFY_COLORBAR and (global_vmin is not None) and (global_vmax is not None):
        vmin, vmax = global_vmin, global_vmax
    else:
        base = arr if not (SCALE_MODE=="log" and MASK_NONPOS_FOR_LOG) else np.where(arr>0, arr, np.nan)
        vmin, vmax = robust_range(base, P_LO, P_HI)

    # Plot
    if COLORBAR_MODE == "discrete":
        # boundaries: global or per-plot
        if UNIFY_COLORBAR and (global_boundaries is not None):
            boundaries = global_boundaries
        else:
            if BOUNDARIES is not None:
                boundaries = np.asarray(BOUNDARIES, dtype=float)
            else:
                boundaries = discrete_boundaries_from_data(arr, vmin, vmax, DISCRETE_SCHEME, N_BINS)

        cmap = apply_cmap_controls(plt.get_cmap(CMAP, len(boundaries)-1))
        norm = BoundaryNorm(boundaries, cmap.N, clip=True)

        plot_arr = arr
        if SCALE_MODE=="log" and MASK_NONPOS_FOR_LOG:
            plot_arr = np.where(plot_arr>0, plot_arr, np.nan)

        pcm = ax.pcolormesh(lon_grid, lat_grid, plot_arr, cmap=cmap, norm=norm,
                            shading="auto", transform=proj)

        if not (SHARED_COLORBAR and UNIFY_COLORBAR):
            cax = ax.inset_axes([1.02, 0.12, 0.02, 0.76])
            ticks = (0.5*(boundaries[:-1]+boundaries[1:]) if DISCRETE_TICKS_AT=="centers" else boundaries)
            cb = fig.colorbar(pcm, cax=cax, boundaries=boundaries, ticks=ticks, extend=EXTEND)
            cb.ax.set_ylabel(CBAR_LABEL)
            if SCALE_MODE=="log":
                cb.formatter = LOG_FORMATTER; cb.update_ticks()
            else:
                cb.ax.yaxis.set_major_locator(MaxNLocator(LINEAR_MAX_NTICKS))
                if LINEAR_USE_SCI:
                    sf = ScalarFormatter(useMathText=True)
                    sf.set_powerlimits(LINEAR_SCI_POWERLIMITS)
                    cb.formatter = sf; cb.update_ticks()

    else:
        # continuous
        if SCALE_MODE=="log":
            plot_arr = np.where(arr>0, arr, np.nan) if MASK_NONPOS_FOR_LOG else arr
            if (vmin is None) or (vmax is None) or vmin <= 0:
                norm = Normalize(vmin=np.nanmin(arr), vmax=np.nanmax(arr))
            else:
                norm = LogNorm(vmin=max(vmin,1e-30), vmax=vmax)
        else:
            if (vmin is None) or (vmax is None):
                vmin, vmax = np.nanmin(arr), np.nanmax(arr)
            norm = Normalize(vmin=vmin, vmax=vmax)

        cmap = apply_cmap_controls(plt.get_cmap(CMAP))
        pcm = ax.pcolormesh(lon_grid, lat_grid, (plot_arr if SCALE_MODE=="log" else arr),
                            cmap=cmap, norm=norm, shading="auto", transform=proj)

        if not (SHARED_COLORBAR and UNIFY_COLORBAR):
            cax = ax.inset_axes([1.02, 0.12, 0.02, 0.76])
            cb = fig.colorbar(pcm, cax=cax, extend=EXTEND)
            cb.ax.set_ylabel(CBAR_LABEL)
            if SCALE_MODE=="log":
                cb.locator = LOG_MAJOR_LOCATOR
                cb.formatter = LOG_FORMATTER
                cb.update_ticks()
                if SHOW_LOG_MINOR_TICKS:
                    cb.ax.yaxis.set_minor_locator(LOG_MINOR_LOCATOR)
            else:
                cb.ax.yaxis.set_major_locator(MaxNLocator(LINEAR_MAX_NTICKS))
                if LINEAR_USE_SCI:
                    sf = ScalarFormatter(useMathText=True)
                    sf.set_powerlimits(LINEAR_SCI_POWERLIMITS)
                    cb.formatter = sf; cb.update_ticks()

    add_lonlat_ticks(ax)
    shared_mappable = pcm

# Shared colorbar
if SHARED_COLORBAR and UNIFY_COLORBAR and (shared_mappable is not None):
    cax = fig.add_axes([0.92, 0.15, 0.02, 0.7])
    cb = fig.colorbar(shared_mappable, cax=cax, extend=EXTEND)
    cb.ax.set_ylabel(CBAR_LABEL)
    if SCALE_MODE=="log":
        cb.locator = LOG_MAJOR_LOCATOR; cb.formatter = LOG_FORMATTER; cb.update_ticks()
        if SHOW_LOG_MINOR_TICKS: cb.ax.yaxis.set_minor_locator(LOG_MINOR_LOCATOR)
    else:
        cb.ax.yaxis.set_major_locator(MaxNLocator(LINEAR_MAX_NTICKS))
        if LINEAR_USE_SCI:
            sf = ScalarFormatter(useMathText=True)
            sf.set_powerlimits(LINEAR_SCI_POWERLIMITS)
            cb.formatter = sf; cb.update_ticks()

# Hide extras & save
for j in range(i+1, len(axes)): axes[j].axis("off")
plt.tight_layout()

if SAVE_PNG:
    os.makedirs(SAVE_DIR, exist_ok=True)
    tag = "_and_".join([os.path.basename(p) for p in FILE_PATHS]).replace("/", "_")
    out = os.path.join(SAVE_DIR, f"maps_{tag}.png")
    plt.savefig(out, dpi=FIG_DPI); print(f"[Saved] {out}")

plt.show()