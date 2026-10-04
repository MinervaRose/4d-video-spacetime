# WO-005 Grundig source and experiment

`source.webm` is a third-party derivative of [Grundig Tele Pilot Fernsehfernbedienung.webm](https://commons.wikimedia.org/wiki/File:Grundig_Tele_Pilot_Fernsehfernbedienung.webm), created by Maximilian Schönherr on 29 July 2018 as own work. The source describes a turntable video of a Grundig Telepilot 8 television remote, made in Germany by Grundig in 1977.

The derivative is distributed under [Creative Commons Attribution-ShareAlike 4.0 International (CC BY-SA 4.0)](https://creativecommons.org/licenses/by-sa/4.0/). Attribute the creator, link the source and license, and identify this copy as modified. The repository's MIT software license does not relicense this media.

- Original downloaded Commons SHA-256: `BC232F1C41734F30242CCA1D107712790F4255F3AB004982939E8E18C5B67CFA`
- Original downloaded filename: `Grundig_Tele_Pilot_Fernsehfernbedienung.webm`.
- Original media: WebM, VP8, 1920 × 1080.
- Approved derivative SHA-256: `EEED18C4FC74520B7B54759EDCCFA340743B27AFF49660895416D1F5B12AD64A`
- Human-selected original interval: approximately 23 s to 26 s.
- Approved derivative command (PowerShell):

  ```powershell
  $src = "$HOME\Downloads\Grundig_Tele_Pilot_Fernsehfernbedienung.webm"
  $out = "$HOME\Downloads\grundig-wo005-0023-0026.webm"
  ffmpeg -y -i $src -ss 23 -t 3 -an -c:v libvpx-vp9 -crf 15 -b:v 0 $out
  ```
- FFmpeg environment: `9.0.2-full_build-www.gyan.dev`.
- Observed derivative: VP9, 1920 × 1080, average frame rate `24000/1001`, container duration **3.003000 s**.

The derivative was temporally trimmed, intentionally re-encoded to VP9, and had audio removed. An earlier stream-copy seek produced an incorrect 4.670 s derivative because of keyframe alignment; that derivative was rejected. The full original is outside this repository. Decoded first and last frame timestamps must be measured during the experiment rather than inferred from container duration.

## Approved experiment geometry

The human-approved TAPIR query ROI is **`(620, 20, 1160, 980)`** in top-left-origin source pixels. It includes the full remote with margin for turntable rotation and must not be tightened or inferred differently. The default query grid is 21 columns by 31 rows, with endpoints included, for 651 stable row-major query IDs. Query frame 0 is used. The grid is configurable, and any change must be recorded.

The [Colab workbench](../../../notebooks/wo-005-real-video-feasibility.ipynb) verifies the source, reads decoded timestamps, runs the approved model backends, inspects diagnostics, and can export a canonical asset. A generated asset remains a **candidate** until human review confirms coherent remote tracks, stable background/reference tracks, and acceptable relative-depth behaviour. Unit tests and successful export do not establish scientific feasibility.

## Deterministic coordinate choices

The project-owned transformation in `fourd_video.real_video` uses source raster coordinates `(u,v)` and source width `W=1920`, height `H=1080`:

```text
x_image = 2u/W - 1
y_image = 1 - 2v/H
t = 2 * (timestamp - first_retained_timestamp)
    / (last_retained_timestamp - first_retained_timestamp) - 1
```

The one-frame time case maps to zero. Larger numerical relative/inverse depth is interpreted as nearer, matching canonical `+z` toward the viewer. Depth is mapped once from the finite full-sequence minimum and maximum to `[-1,1]`; a constant tensor maps to zero. There is no per-frame depth normalization, clipping, smoothing, or physical distance unit. Source-raster track positions map to depth pixels by pixel centres with bilinear sampling. Missing, nonfinite, invisible, or out-of-source observations are counted and omitted, never interpolated.

Tracks retain their query-grid IDs if at least half the processed frames have valid visible depth observations. Retained observations are mean-centred as one scene and uniformly scaled to a largest absolute coordinate of one. Raw and final ranges, centre, scale, and filtering counts are recorded. This is a camera-relative image-space embedding augmented with relative depth, not metric unprojection, world-space geometry, or physical spacetime.

## Upstream identity and limits

The notebook pins TAPNet at `c2cbab81cc06092b5f05bfe2da7bfec54e2079c9` and Video Depth Anything at `4f5ae23172ba60fd7bc11ef671cca678842c7072`. It names the official `tapir_checkpoint_panning.pt` and `video_depth_anything_vits.pth` files; the latter is pinned to Hugging Face revision `256875362cff76724b920335dfb4b29dd611f66e`. It computes their SHA-256 values after download in Colab and records them. Neither weight file is stored here. GPU inference is not claimed to be bit-for-bit reproducible; any archived result must be checksummed.
