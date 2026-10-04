# WO-006 — Synchronized source-reference viewer

## Status

Completed. The locked implementation contract and acceptance scope below are
preserved as originally approved; the outcome is recorded in the result and
acceptance review at the end of this document.

## Purpose

Improve interpretation of the reviewed Grundig 4D result by showing the exact
source derivative beside the existing 4D visualization and synchronizing the
displayed source reference with the normalized source-time `tau` control.
The source reference helps a user relate the constructed representation to its
input video. It does not imply metric 3D reconstruction or physical spacetime.

## Locked scope

### Scene and viewer behaviour

- Scene `grundig` displays a compact, responsive source-reference panel beside
  the existing 4D visualization. The 4D viewer remains primary.
- Synthetic fixture scenes continue to work unchanged and show no
  source-reference panel.
- The source reference is paused by default. Seeking is driven by `tau` only;
  video playback does not drive `tau`. Do not add an independent animation clock
  or a synchronized play mode in this work order.
- Handle video-load and seek failures gracefully without breaking the 4D viewer.
- Prevent stale asynchronous scene loads from restoring the Grundig panel after
  the user has selected another scene.

### Exact reviewed media and attribution

Use `examples/real/grundig/source.webm` as the sole tracked source video. Its
SHA-256 is:

```text
eeed18c4fc74520b7b54759edccfa340743b27aff49660895416d1f5b12ad64a
```

Import this canonical WebM through Vite with a URL import so development and
static production builds can serve it. Do not add a tracked copy under
`viewer/public` and do not substitute the Commons original. The emitted build
asset is the necessary production copy; verify that its bytes have the same
SHA-256 as the canonical source.

Keep visible attribution in the panel: creator **Maximilian Schönherr**, a link
to the [Commons source](https://commons.wikimedia.org/wiki/File:Grundig_Tele_Pilot_Fernsehfernbedienung.webm),
identification of this video as a trimmed and re-encoded derivative with audio
removed, and a link to the [CC BY-SA 4.0 license](https://creativecommons.org/licenses/by-sa/4.0/).
The repository's MIT software license does not relicense this media.

### Synchronization contract

- `tau` remains the existing normalized source-time slice centre in `[-1, 1]`.
  Keep the current source-time slicing mathematics and semantics unchanged.
- Read the ordered decoded frame timestamps from the loaded Grundig asset's
  `frameIndex` and `sourceTimeSeconds` records. Validate that repeated records
  for a frame agree on its timestamp and that the resulting frame sequence is
  usable and ordered.
- The reviewed decoded range is **0.042 s through 2.961 s**. Invert the
  documented normalization to obtain the target source time, a continuous
  value mapped from `tau`:

  ```text
  target_seconds = source_min_seconds
                 + (tau - target_min)
                   * (source_max_seconds - source_min_seconds)
                   / (target_max - target_min)
  ```

  For this scene, `target_min = -1`, `target_max = +1`,
  `source_min_seconds = 0.042`, and `source_max_seconds = 2.961`.
- Select the decoded frame whose source-frame timestamp is nearest to the
  target source time. The selected source-frame timestamp is the timestamp of
  that nearest decoded frame. On an exact tie, select the **earlier** frame.
  `tau = -1` selects the first decoded frame; `tau = +1` selects the last.
- Seek the paused video to the selected source-frame timestamp when Grundig
  loads, `tau` changes, or the viewer is reset. Display the **selected decoded
  source-frame timestamp** in the UI, clearly labelled as such. Browser seeking
  alone does not prove which decoded frame was actually displayed; do not label
  the value as an observed displayed-frame timestamp.
- Do not use the **3.003 s container duration** as the scientific time range.

## Implementation boundary

Expected files:

| File | Intended change |
| --- | --- |
| `viewer/src/main.ts` | Panel, scene lifecycle, tau/reset seeking, attribution and error state |
| `viewer/src/style.css` | Compact responsive layout keeping the 4D visualization primary |
| `viewer/src/source-reference.ts` (new) | Pure metadata, inverse-time and nearest-frame helpers |
| `viewer/src/source-reference.test.ts` (new) | Focused contract tests |

No Vite configuration or package change is expected. If implementation proves
one strictly necessary, stop and report the reason before expanding this file
list.

Do not change TAPIR, depth inference, the `.4dv` format, the reviewed Grundig
asset, reconstruction, normalization, 4D rotations, projection, or source-time
slicing mathematics. New real-video experiments, depth correction, animation
redesign, and unrelated viewer features are outside this work order.

## Verification

- Test the inverse `tau`/source-time mapping at endpoints and representative
  interior values.
- Test nearest-frame selection, both endpoints, and the earlier-frame tie rule.
- Test source-reference metadata validation, including absent or inconsistent
  timing and frame records.
- Check the canonical source-file SHA-256 against the value above.
- Keep existing viewer tests passing and produce a successful static production
  build.
- Verify that the emitted WebM asset has the canonical source SHA-256.
- Manually check in a browser that Grundig shows the panel; tau changes update
  the paused reference image and selected timestamp; reset seeks again; and
  synthetic fixtures show no panel.
- Check media error handling and a rapid Grundig-to-synthetic scene switch.

## Acceptance criteria

1. Selecting Grundig immediately gives the user a visible, attributed reference
   to the exact reviewed source scene beside the 4D visualization.
2. Moving `tau` selects and seeks to a corresponding decoded source-frame
   timestamp without changing the 4D data or slicing semantics.
3. The reviewed media is reproducibly available in development and the static
   build, with no second tracked copy.
4. Synthetic viewer behaviour is unaffected.

## Result and acceptance review

WO-006 was implemented on branch `dev/wo-006-source-reference-viewer`.
Scene `grundig` now displays a compact source-reference panel beside the 4D
visualization. The panel uses the exact reviewed derivative,
`examples/real/grundig/source.webm`, whose canonical SHA-256 is
`eeed18c4fc74520b7b54759edccfa340743b27aff49660895416d1f5b12ad64a`.
The production build emitted WebM bytes with the same SHA-256. No second
tracked source-video copy was added under `viewer/public`.

`tau` continues to control the existing normalized source-time slice. The
source-reference panel selects the nearest decoded source-frame timestamp.
Browser acceptance checks verified these selected timestamps:

| `tau` | Selected decoded source-frame timestamp |
| --- | --- |
| -1.00 | 0.042 s |
| 0.00 | 1.502 s |
| +1.00 | 2.961 s |

The visible source image changed appropriately at those positions. Reset
returned `tau` to 0.00 and the source reference to 1.502 s. Switching to a
synthetic fixture hid the source-reference panel; switching back to Grundig
restored it correctly. Narrow-browser responsive behavior remained usable,
and synthetic scenes remained unchanged. Video playback does not drive `tau`.
The 4D mathematics, projection, source-time slicing, data, reviewed asset,
and scientific pipeline were not changed by WO-006.

Verification completed: 21 viewer tests passed, the production build passed,
`git diff --check` passed, and manual browser acceptance checks passed.

### Presentation-only follow-up within the same branch

- The temporary "WO-005 feasibility viewer" identity was replaced by
  "INTERACTIVE 4D VIEWER"; "Video as Spacetime" remains the main title.
- "Sabrina Palis · 2026" is visibly credited.
- The viewer received a stronger purple-to-navy visual identity; controls and
  source-reference presentation were restyled, and the tesseract chamber
  stroke was made more visible.
- Amber trajectory semantics were preserved. These presentation changes did
  not alter mathematical or behavioral logic.

**Final decision:** WO-006 passes its acceptance criteria.
