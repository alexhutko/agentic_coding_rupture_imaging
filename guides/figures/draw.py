"""Draw the four schematic teaching figures. Run with NumPy and Matplotlib."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse
import numpy as np

OUTPUT = Path(__file__).resolve().parent
TITLES = {"backprojection": "Backprojection", "music": "MUSIC",
          "compressive-sensing": "Compressive sensing", "multi-cmt": "Multi-CMT"}
SOURCES = np.array([[0., 0.], [34., 8.], [77., 16.]])
TIMES = [0, 15, 30]
COLORS = ["#39266a", "#17827f", "#d98617"]
NOTES = {
    "backprojection": ("Cross-section of a point-source response", "Offset (km)", "Normalized power"),
    "music": ("Covariance eigenspectrum", "Eigenvalue index", "Relative eigenvalue"),
    "compressive-sensing": ("Penalty sensitivity", "Relative penalty", "Normalized RMS error"),
    "multi-cmt": ("Displacement at a held-out station", "Seconds since origin", "Normalized amplitude"),
}


def map_panel(ax, method, crowded):
    shift = np.array([[2., -1.], [1., 2.], [-3., 1.]])
    if crowded:
        shift = np.array([[9., -8.], [-9., 13.], [10., -11.]])
    xy = SOURCES + shift
    size = (50, 23) if crowded else (15, 10)
    if method == "multi-cmt":
        size = (66, 28) if crowded else (24, 14)
    for (east, north), color in zip(xy, COLORS):
        ax.add_patch(Ellipse((east, north), *size, angle=-23 if crowded else 12,
                             facecolor=color, alpha=.16, edgecolor=color, lw=1.2))
        ax.scatter(east, north, s=40, color=color, edgecolor="white", linewidth=.5, zorder=3)
    ax.scatter(*SOURCES.T, s=40, marker="+", color="#525858", linewidth=1.4, zorder=4)
    ax.set(xlim=(-40,120), ylim=(-50,50), xticks=[-40,0,40,80,120], yticks=[-50,0,50],
           xlabel="East of epicenter (km)", ylabel="North (km)", aspect="equal")


def diagnostic(ax, method, crowded):
    teal, dark = "#007d79", "#444c55"
    if method == "backprojection":
        x = np.linspace(-60, 60, 420)
        y = np.exp(-.5*(x/(11 if crowded else 6))**2)
        for direction in [-1, 1]:
            y += (.80 if crowded else .14)*np.exp(-.5*((x-direction*32)/7)**2)
        ax.plot(x,y,color=teal)
        ax.set(xlim=(-60,60), ylim=(0,1.1))
    elif method == "music":
        x = np.arange(1,11)
        y = [1,.65,.08,.06,.05,.04,.035,.03,.024,.02]
        if crowded:
            y = [1,.83,.69,.54,.42,.34,.29,.24,.20,.17]
        ax.semilogy(x,y,"o-",color=teal,ms=4)
        ax.set(xlim=(.7,10.3),ylim=(.012,1.35),xticks=[1,2,4,6,8,10])
    elif method == "compressive-sensing":
        x = [.03,.1,.3,1,3]
        train = [.08,.10,.14,.23,.56]
        holdout = [.76,.64,.59,.65,.84] if crowded else [.27,.21,.20,.26,.57]
        ax.semilogx(x,train,"--",color=dark,label="Training")
        ax.semilogx(x,holdout,"o-",color=teal,ms=4,label="Held out")
        ax.set(xlim=(.025,3.6),ylim=(0,1))
        ax.legend(frameon=False,fontsize=8,loc="upper left")
    else:
        x = np.linspace(0,90,400)
        def pulse(t):
            return np.sin(.16*(t-15))*np.exp(-((t-24)/15)**2) + .63*np.sin(.2*(t-57))*np.exp(-((t-63)/13)**2)
        ax.plot(x,pulse(x),color=dark,label="Observed")
        ax.plot(x,.92*pulse(x-(9 if crowded else 1)),"--",color=teal,label="Predicted")
        ax.set(xlim=(0,90),ylim=(-1.1,1.1))
        ax.legend(frameon=False,fontsize=8,loc="lower left")
    label, xlabel, ylabel = NOTES[method]
    ax.set(title=label,xlabel=xlabel,ylabel=ylabel)


def draw(method):
    plt.rcParams.update({"font.family":"DejaVu Sans","font.size":10,"axes.titlesize":11,
                         "axes.spines.top":False,"axes.spines.right":False,
                         "axes.labelcolor":"#30373c","figure.facecolor":"white"})
    fig, axes = plt.subplots(2,2,figsize=(8.8,6))
    fig.subplots_adjust(left=.10,right=.98,bottom=.11,top=.84,wspace=.30,hspace=.70)
    fig.suptitle(TITLES[method] + "  |  Synthetic interpretation examples",fontsize=15,
                 fontweight="bold",y=.975)
    legend = [plt.Line2D([],[],marker="+",color="#525858",ls="",label="Input position")]
    legend.extend(plt.Line2D([],[],marker="o",ls="",color=c,label=str(t)+" s") for c,t in zip(COLORS,TIMES))
    fig.legend(handles=legend,loc="upper center",bbox_to_anchor=(.5,.936),ncol=4,frameon=False,
               fontsize=9)
    for col, condition in enumerate(["Clean example","Low-trust example"]):
        top, bottom = axes[:,col]
        map_panel(top,method,bool(col))
        top.set_title(condition,fontweight="bold")
        diagnostic(bottom,method,bool(col))
        for ax in [top,bottom]:
            ax.grid(alpha=.18)
            ax.set_axisbelow(True)
    fig.savefig(OUTPUT/(method+".png"),dpi=175)
    plt.close(fig)


if __name__ == "__main__":
    for name in TITLES:
        draw(name)
