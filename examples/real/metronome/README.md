# WO-005 metronome source and experiment

`source.webm` is a temporal stream-copy derivative of Wikimedia Commons
[Metronome.webm](https://commons.wikimedia.org/wiki/File:Metronome.webm), made by
Daniel Eriksson on 20 August 2020. It shows a Nikko mechanical metronome at
96 beats per minute. The original is 1920 × 1080 WebM. The video is licensed
**Creative Commons Attribution 4.0 International (CC BY 4.0)**. Credit the
creator, link the source and license, and indicate that this copy was trimmed.
The repository's MIT software license does not relicense this media. Audio may
remain in the container; the research pipeline does not use it.

- Original Commons SHA-256: `0B8E92CD7978557AA37250BED98F0C071302F42C42A6C87E92D2D22AC3CE30CD`
- Committed derivative SHA-256: `DC8E1E2C3E15D121E7BA5E47C6D58CCA22E1FE78DBA538372DF7FCD30E63FA63`
- Observed derivative container duration: **4.021 s**, not exactly 4.000 s.
- Trim environment: `FFmpeg 9.0.2-full_build-www.gyan.dev`.
- Recorded trim command: `ffmpeg -i "$HOME\Downloads\Metronome.webm" -t 4 -c copy "$HOME\Downloads\metronome-wo005-0000-0004.webm"`

No video or audio re-encoding was requested in that command. The full original
is outside this repository. Decoded first and last frame timestamps must be
measured during the experiment rather than inferred from container duration.

## Approved experiment geometry

The immutable human-approved TAPIR query ROI is `(620, 80, 1230, 1010)` in
top-left-origin source pixels. It covers the metronome body, pendulum swing,
and limited fixed context. The default query grid is 21 columns by 31 rows,
with endpoints included, for 651 stable row-major query IDs. Query frame 0 is
used. The grid is configurable; changing it changes the experiment and must
be recorded. The ROI itself must not be tightened automatically.

The [Colab workbench](../../../notebooks/wo-005-real-video-feasibility.ipynb)
shows source verification, decoded timing, both upstream model stages,
diagnostics, and canonical asset export. No real `.4dv` scene or scientific
result is present until the approved model run produces one. Do not treat
mock-array unit tests as evidence about tracking or depth quality.

## Deterministic coordinate choices

The project-owned transformation in `fourd_video.real_video` uses source raster
coordinates `(u,v)` and source width `W=1920`, height `H=1080`:

```text
x_image = 2u/W - 1
y_image = 1 - 2v/H
t = 2 * (timestamp - first_retained_timestamp)
    / (last_retained_timestamp - first_retained_timestamp) - 1
```

The one-frame time case maps to zero. The larger numerical **relative/inverse
depth** output is interpreted as nearer, matching canonical `+z` toward the
viewer. It is mapped once from the finite minimum and maximum across the
entire numerical depth tensor to `[-1,1]`; a constant tensor maps to zero.
There is no frame-specific depth normalization, no clipping, and no physical
unit. Track positions in the full source raster map to depth pixels by their
pixel centres, with bilinear sampling. Missing, nonfinite, invisible, or
out-of-source observations are counted and omitted, never interpolated.

Tracks retain their query-grid IDs if at least half the processed frames have
valid visible depth observations. This fraction is configurable and recorded.
The retained observations' `(x_image,y_image,z_relative)` coordinates are
mean-centred as one scene and multiplied by one uniform factor such that the
largest absolute coordinate is one. Raw and final coordinate ranges, the
centre, factor, and filtering counts are diagnostic metadata. This embedding
is camera-relative image geometry augmented with relative depth. It is not
metric unprojection, world-space geometry, or physical spacetime.

## Upstream identity and limits

The notebook pins TAPNet at `c2cbab81cc06092b5f05bfe2da7bfec54e2079c9`
and Video Depth Anything at `4f5ae23172ba60fd7bc11ef671cca678842c7072`.
It names the official `tapir_checkpoint_panning.pt` and
`video_depth_anything_vits.pth` files; the latter is pinned to Hugging Face
revision `256875362cff76724b920335dfb4b29dd611f66e`. It computes their SHA-256 after download
in Colab, and records the resulting checksums. Neither weight file is stored
here. Inference runtime, precision, and software versions must accompany the
scene. GPU model inference is not claimed to regenerate bit-for-bit; the
archived `.4dv` and other output files are checksummed as the specific result.

The run must report stationary body/background stability and pendulum motion
using visually identified track IDs. High relative-depth drift, inadequate
tracks, or uninterpretable geometry are feasibility failures to report, not
signals to switch models or cosmetically smooth the scene.
