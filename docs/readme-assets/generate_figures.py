"""Generate README illustrations from the repository's own geometry and data.

Run after copying this folder into the repository:
    python -m pip install -e . matplotlib
    python docs/readme-assets/generate_figures.py
The project itself does not require matplotlib.
"""
# ruff: noqa: E501
import csv
from pathlib import Path

import matplotlib
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LinearSegmentedColormap, Normalize
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

from fourd_video.assets import read_asset
from fourd_video.math4d import (
    apply_rotation,
    compose_rotations,
    project_orthographic,
    project_perspective,
    rotation_xt,
    rotation_yt,
    source_time_mask,
)
from fourd_video.tesseract import generate_tesseract

matplotlib.use("Agg")
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]

NAVY = "#221A36"
DEEP = "#161326"
PINK = "#D45A90"
ROSE = "#A93E70"
PALE = "#FFF5F8"
GOLD = "#D9A441"
INK = "#2D253A"
MUTED = "#6D6075"
LAVENDER = "#8B6BB4"
WHITE = "#FFF8F9"
plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 11,
    "text.color": INK, "axes.labelcolor": INK,
    "xtick.color": MUTED, "ytick.color": MUTED,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.edgecolor": "#D9C9D6", "figure.facecolor": PALE,
    "axes.facecolor": PALE, "savefig.facecolor": PALE,
})

def save(fig, filename):
    fig.savefig(HERE / filename, dpi=160, bbox_inches=None, pad_inches=0)
    plt.close(fig)

# 01. Editorial header: precise projected hypercube rather than conceptual AI art.
fig = plt.figure(figsize=(10, 3.25), facecolor=DEEP)
bg = fig.add_axes([0,0,1,1])
bg.set_axis_off()
gx, gy = np.meshgrid(np.linspace(0,1,1000), np.linspace(0,1,325))
w = np.clip(0.65*gx+0.15*np.exp(-((gx-.75)**2+(gy-.55)**2)/.08),0,1)
bg.imshow(w, cmap=LinearSegmentedColormap.from_list("night",[DEEP,"#392445"]), extent=(0,1,0,1), aspect="auto")
bg.plot([.06,.14],[.82,.82], color=GOLD, lw=2.3)
fig.text(.06,.87,"MINERVAROSE  /  OPEN RESEARCH", fontsize=10, color="#F1C77B", weight="bold")
fig.text(.06,.66,"Video as", fontsize=36, color=WHITE, weight="bold")
fig.text(.06,.46,"Spacetime", fontsize=41, color="#F4A8CD", weight="bold")
fig.text(.065,.30,"A reproducible pipeline for interactive", fontsize=12, color="#E5D8E9")
fig.text(.065,.23,"4D representation of monocular video", fontsize=12, color="#E5D8E9")
fig.text(.065,.09,"Sabrina Palis  •  2026", fontsize=10.4, color="#F1C77B")
v,e=generate_tesseract()
rot = compose_rotations([rotation_xt(np.deg2rad(22)), rotation_yt(np.deg2rad(-13))])
p3=project_perspective(apply_rotation(v,rot))
# Orthographic 3D camera (azimuth/elevation), then display in 2D.
az,el=np.deg2rad([29,19])
cam=np.array([[np.cos(az),0,-np.sin(az)],[np.sin(az)*np.sin(el),np.cos(el),np.cos(az)*np.sin(el)]])
p2=p3@cam.T
ax=fig.add_axes([.56,.075,.39,.85])
ax.set_axis_off()
ax.set_aspect("equal")
ax.set_facecolor("none")
for i,j in e:
    temporal = v[i,3]!=v[j,3]
    c=GOLD if temporal else ("#E89ABD" if v[i,3]>0 else "#9F8AC7")
    ax.plot(p2[[i,j],0],p2[[i,j],1], color=c, lw=2 if temporal else 1.55, alpha=.92)
ax.scatter(p2[:,0],p2[:,1],s=12,c="#FDE4F0",zorder=4)
ax.margins(.13)
fig.text(.76,.035,"16 vertices  •  32 edges",color="#ECC781",fontsize=9.4,ha="center")
fig.savefig(HERE/"banner.png",dpi=160,facecolor=DEEP)
plt.close(fig)

# 02. Pipeline diagram. Logical architecture, not a performance claim.
fig,ax=plt.subplots(figsize=(10,3.15))
ax.set_xlim(0,1)
ax.set_ylim(0,1)
ax.axis("off")
ax.text(.045,.91,"From video to an explorable 4D asset",fontsize=20,weight="bold")
ax.text(.046,.805,"Model-dependent inference  →  deterministic representation  →  interactive inspection", fontsize=10.8,color=MUTED)
nodes=[
    ("01","SOURCE","Short clip\nDecoded times",.045,"#FCE0EB"),
    ("02","INFERENCE","TAPIR tracks\nRelative depth",.235,"#F7DCEB"),
    ("03","EMBED","Filter & scale\n(x, y, z, t)",.425,"#F3DEEF"),
    ("04","EXPORT","Canonical .4dv\nMetadata / review",.615,"#F6E5CB"),
    ("05","EXPLORE","4D rotations\nProject & slice",.805,"#E7DDEF"),
]
for no,head,body,x,fill in nodes:
    ax.add_patch(FancyBboxPatch((x,.28),.15,.405,boxstyle="round,pad=0.012,rounding_size=0.019",edgecolor="#D2BACB",facecolor=fill,linewidth=1))
    ax.text(x+.014,.62,no,fontsize=9,color=ROSE,weight="bold")
    ax.text(x+.014,.53,head,fontsize=10.2,weight="bold")
    ax.text(x+.014,.405,body,fontsize=8.5,linespacing=1.5,va="center")
for x in [.204,.394,.584,.774]:
    ax.add_patch(FancyArrowPatch((x,.48),(x+.025,.48),arrowstyle="-|>",mutation_scale=12,color=ROSE,lw=1.4))
ax.text(.046,.15,"Validation precedes acceptance: synthetic truth → numerical tests → human review of real video.",fontsize=10.3,weight="bold",color=ROSE)
ax.text(.046,.065,"The viewer consumes canonical data independently of the tracking and depth backends.",fontsize=9.7,color=MUTED)
save(fig,"pipeline.png")

# 03. Analytical ground truth, from committed CSV files.
fig,axs=plt.subplots(1,3,figsize=(10,3.55),sharex=True,sharey=True)
fig.subplots_adjust(left=.085,right=.97,bottom=.23,top=.69,wspace=.14)
fig.text(.055,.91,"First, validate motion we already understand.",fontsize=19,weight="bold")
fig.text(.055,.82,"Three canonical synthetic fixtures  •  101 observations each  •  normalized coordinates",fontsize=10,color=MUTED)
fixtures=[("stationary-point","Stationary","x = 0.25",ROSE),
          ("constant-velocity-x","Constant velocity","x = 0.60t",LAVENDER),
          ("constant-acceleration-x","Constant acceleration","x = −0.10 + 0.15t + 0.275t²","#A87723")]
for ax,(name,title,formula,c) in zip(axs,fixtures):
    with (ROOT/"examples/synthetic"/name/"scene.csv").open() as f:
        rows=list(csv.DictReader(f))
    x=np.array([float(r["x"]) for r in rows])
    t=np.array([float(r["t"]) for r in rows])
    assert len(x)==101
    ax.plot(t,x,color=c,lw=2.7)
    ax.scatter(t[::10],x[::10],s=14,c=c,zorder=3)
    ax.set_title(title,fontsize=12,weight="bold",pad=12)
    ax.grid(color="#E5D6E0",lw=.65)
    ax.set(xlim=(-1.05,1.05),ylim=(-.75,.75),xticks=[-1,0,1],yticks=[-.5,0,.5])
    ax.set_xlabel("Normalized time t",fontsize=10)
    ax.text(.5,.91,formula,transform=ax.transAxes,ha="center",va="top",fontsize=8.7,color=MUTED)
axs[0].set_ylabel("Normalized position x",fontsize=10)
fig.text(.055,.048,"Actual committed fixture values; curves are not generated by depth inference.",fontsize=9.2,color=MUTED)
save(fig,"synthetic-trajectories.png")

# 04. Inspect actual archived samples with a common XT transform and projection.
asset = read_asset(ROOT/"viewer/public/examples/grundig")
coords=np.array([s[:4] for s in asset.samples])
assert len(coords)==22408
r=project_orthographic(apply_rotation(coords,rotation_xt(np.deg2rad(44))))
fig,axs=plt.subplots(1,3,figsize=(10,4.0),sharex=True,sharey=True)
fig.subplots_adjust(left=.08,right=.89,top=.69,bottom=.24,wspace=.12)
fig.text(.055,.915,"A real video's temporal cross-sections",fontsize=19,weight="bold")
fig.text(.055,.84,"Grundig archived asset  •  XT rotation +44°  •  orthographic x′–y′ view",fontsize=10,color=MUTED)
cm=LinearSegmentedColormap.from_list("depth",["#7964A7","#CE5E93","#D9A441"])
norm=Normalize(vmin=coords[:,2].min(),vmax=coords[:,2].max())
for ax,tau in zip(axs,[-.70,0,.70]):
    mask=source_time_mask(coords,tau,.12)
    sc=ax.scatter(r[mask,0],r[mask,1],c=r[mask,2],cmap=cm,norm=norm,s=5.0,alpha=.72,linewidths=0)
    ax.set_title(f"τ = {tau:+.2f}\n{int(mask.sum()):,} samples",fontsize=11,weight="bold",pad=8)
    ax.set_xlim(-1.05,1.05)
    ax.set_ylim(-.9,.9)
    ax.set_aspect("equal","box")
    ax.grid(color="#E5D6E0",lw=.65,alpha=.7)
    ax.set_xlabel("x′",fontsize=10)
    ax.set_xticks([-1,0,1])
    ax.set_yticks([-.5,0,.5])
axs[0].set_ylabel("y′",fontsize=10)
cax=fig.add_axes([.91,.28,.013,.37])
cb=fig.colorbar(sc,cax=cax)
cb.set_label("Normalized relative depth z′",fontsize=9)
cb.ax.tick_params(labelsize=8)
cb.outline.set_visible(False)
fig.text(.055,.065,"Source-time half-width δ = 0.12; all panels share axes and depth scale.",fontsize=9.4,color=MUTED)
fig.text(.055,.025,"Computed from stored .4dv samples; illustrative projection, not a metric reconstruction.",fontsize=9.1,color=MUTED)
save(fig,"grundig-time-slices.png")
