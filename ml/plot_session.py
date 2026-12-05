"""Plot one recorded segment: every wired analog channel with event markers, plus the average around presses.

    python ml/plot_session.py ml/data/P00/typing
"""
import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from band import ANALOG

PRE_MS, POST_MS = 500, 300
GROUPS = {  # label: (kind, injected, color)
    "key (human)": ("key_down", 0, "tab:green"),
    "click (human)": ("click_down", 0, "tab:blue"),
    "key (injected)": ("key_down", 1, "tab:red"),
    "click (injected)": ("click_down", 1, "tab:orange"),
}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folder", type=Path, help="segment folder with signals.csv and events.csv")
    ap.add_argument("--no-show", action="store_true", help="only save plot.png")
    args = ap.parse_args()

    signals = pd.read_csv(args.folder / "signals.csv")
    events = pd.read_csv(args.folder / "events.csv")
    t0 = signals["t_ns"].iloc[0]
    t = (signals["t_ns"] - t0).to_numpy() / 1e9

    names = [c for c in ANALOG if c in signals and signals[c].std() > 0]  # unwired channels are constant
    fig = plt.figure(figsize=(14, 2.2 * len(names) + 3), constrained_layout=True)
    grid = fig.add_gridspec(len(names) + 1, len(names))
    fig.suptitle(f"{args.folder.parent.name} / {args.folder.name}")

    top = None
    for row, name in enumerate(names):
        top = ax = fig.add_subplot(grid[row, :], sharex=top)
        ax.plot(t, signals[name], color="black", linewidth=0.6)
        ax.set_ylabel(name)
        for label, (kind, injected, color) in GROUPS.items():
            times = events.loc[(events["kind"] == kind) & (events["injected"] == injected), "t_ns"]
            for i, te in enumerate((times - t0) / 1e9):
                ax.axvline(te, color=color, alpha=0.5, linewidth=0.8, label=label if i == 0 else None)
    top.set_xlim(t[0], t[-1])
    top.set_xlabel("time (s)")
    handles, labels = top.get_legend_handles_labels()
    if handles:
        fig.legend(handles, labels, loc="upper right", ncols=4, fontsize=8)

    # Average of each signal around the presses: shows at a glance whether peaks line up.
    window = np.arange(-PRE_MS, POST_MS)
    for col, name in enumerate(names):
        ax = fig.add_subplot(grid[len(names), col])
        values = signals[name].to_numpy()
        for label, (kind, injected, color) in GROUPS.items():
            times = events.loc[(events["kind"] == kind) & (events["injected"] == injected), "t_ns"]
            centers = np.searchsorted(signals["t_ns"].to_numpy(), times)
            centers = centers[(centers >= PRE_MS) & (centers < len(values) - POST_MS)]
            if len(centers):
                ax.plot(window, values[centers[:, None] + window].mean(axis=0), color=color,
                        label=f"{label}, n={len(centers)}")
        ax.axvline(0, color="gray", linestyle="--", linewidth=0.8)
        ax.set_title(f"{name}: average around presses", fontsize=9)
        ax.set_xlabel("ms from press")
        if ax.lines[:-1]:
            ax.legend(fontsize=7)

    out = args.folder / "plot.png"
    fig.savefig(out, dpi=130)
    print(f"Saved {out}")
    if not args.no_show:
        plt.show()


if __name__ == "__main__":
    main()
