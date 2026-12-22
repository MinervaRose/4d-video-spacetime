# Video as Spacetime

![Video as Spacetime — MinervaRose open research. A projected 4D hypercube, with 16 vertices and 32 edges, illustrated in rose, purple and gold. Sabrina Palis, 2026.](docs/readme-assets/banner.png)

<p align="center">
  <strong>Monocular video · 4D geometry · computer vision · interactive scientific visualisation</strong>
</p>

<p align="center">
  <a href="#explore-the-viewer">Explore the viewer</a> ·
  <a href="#experiments-and-findings">Experiments &amp; findings</a> ·
  <a href="#development-method">Development method</a> ·
  <a href="#reproduce-the-research">Reproduce the research</a> ·
  <a href="#citation-and-archiving">Cite this project</a>
</p>

---

## What if we could explore a video's history as geometry?

A video is usually experienced one frame at a time. **Video as Spacetime** investigates an alternative: representing a short sequence as a collection of four-dimensional observations `(x, y, z, t)`, then exploring their geometry through genuine mathematical rotations that mix spatial and temporal coordinates.

A projected tesseract provides the visual reference. Rather than playing a video inside a cube or stacking its frames, the viewer transforms the four-dimensional coordinates before projecting them into three dimensions. Even a stationary point can reveal an entire line of observations when the time coordinate is rotated into a visible spatial axis.

> **Research question:** Can a short monocular video be reproducibly transformed into an interpretable 4D spatiotemporal representation, and how faithfully are simple motion structures preserved?

This repository documents a completed research feasibility prototype: deterministic synthetic data, a validated 4D mathematics engine, an experimental real-video pipeline, a reviewed representation of a short turntable video, and an interactive browser viewer.

| Research artefact | Current state |
| :--- | :--- |
| Synthetic motion fixtures and canonical asset format | Implemented; deterministic reference data |
| 4D mathematics in Python and TypeScript | Implemented; numerical and parity tests |
| Real-video feasibility | Passed for the reviewed Grundig clip, with documented limitations |
| Source-reference browser viewer | WO-006 accepted; source-frame reference linked to the time slice |
| Archival release | Zenodo deposit and DOI pending |

**Scientific scope.** The coordinates describe a normalized, Euclidean 4D representation. For video, they are constructed from tracked image positions, inferred relative depth and decoded time. This is **not** a metric 3D or world-space reconstruction, a physical measurement of spacetime, or a relativistic simulation.

## Explore the viewer

The browser viewer turns the canonical data into an interactive experiment. No depth-model download or GPU inference is required to explore the included scenes.

```bash
git clone https://github.com/MinervaRose/4d-video-spacetime.git
cd 4d-video-spacetime
npm ci
npm run viewer:dev
```

Open the local address reported by Vite. You will need Node.js 22.12+ in the Node 22 line or a supported newer LTS release, npm and a browser with WebGL support.

<p align="center">
  <img src="artifacts/wo-004/xt-rotation.png" alt="Archived viewer screenshot showing the stationary-point trajectory revealed by a 45-degree XT rotation in a projected tesseract." width="850">
</p>

*Actual development screenshot, WO-004: XT rotation of the stationary-point fixture. The later WO-006 viewer has a revised visual identity and a source-reference panel for the real-video scene.*

- **Select a scene:** stationary point, constant velocity, constant acceleration or Grundig.
- **Rotate in 4D:** six planes, `XY`, `XZ`, `YZ`, `XT`, `YT` and `ZT`.
- **Compare projections:** orthographic or perspective; orbit the 3D camera separately.
- **Explore temporal structure:** choose a source-time slice with centre `tau` and half-width `delta`.
- **Compare with the source:** the Grundig panel selects the nearest decoded source-frame timestamp to the current slice centre and seeks the paused video.

**Try a small experiment:** choose the stationary-point scene, reset all rotations, select orthographic projection and expose the full source-time range. Then slowly rotate `XT` towards 90°. The point's spatial position never changes in the original observations, yet its history becomes a visible line.

## Mathematical representation

The canonical point is `p = (x, y, z, t)`. For an XT rotation through angle `theta`:

```text
x' = x cos(theta) - t sin(theta)
t' = x sin(theta) + t cos(theta)
y' = y
z' = z
```

At +90°, `x' = -t`. Under orthographic projection, the original time variation is therefore visible along the projected x coordinate. The tesseract has 16 vertices and 32 edges, and follows the same transformations as the data.

Perspective projection uses the transformed time coordinate and a safe 4D projection distance `d4`. Source-time slicing is defined on **original** time values, before rotation: `abs(t - tau) <= delta`. Neither operation should be confused with ordinary camera movement.

See the [mathematics specification](docs/4d-math-spec.md), [Python implementation](src/fourd_video/math4d.py) and [TypeScript implementation](viewer/src/math4d.ts).

## Architecture

![Five-stage research pipeline: source and timestamps, TAPIR and relative-depth inference, deterministic embedding, canonical asset and review, 4D visual exploration.](docs/readme-assets/pipeline.png)

The separation between inference, representation and visualisation is deliberate. It allows known synthetic trajectories and real-video observations to enter the same mathematical viewer, without coupling the frontend to an inference model.

| Layer | Implementation |
| :--- | :--- |
| Research and experimental design | [Project & Research Bible](PROJECT-RESEARCH-BIBLE.md), [work orders](work-orders/) |
| Real-video model inference | [Colab workbench](notebooks/wo-005-real-video-feasibility.ipynb): TAPIR and Video Depth Anything Small |
| Deterministic embedding | [Python real-video transformation](src/fourd_video/real_video.py): filtering, timestamps, relative-depth sampling and normalization |
| Interchange | [Canonical v1 asset specification](docs/4d-asset-spec.md): `.4dv` plus JSON metadata; CSV and checksums supported |
| Numerical validation | [Python tests](tests/), [cross-language reference cases](examples/math-parity/reference-cases.json), [viewer tests](viewer/src/wo004.test.ts) |
| Interactive presentation | [TypeScript / Three.js viewer](viewer/) with source-reference integration |

## Experiments and findings

### Experiment A · Synthetic ground truth

Before processing a video, three analytical fixtures establish known behaviour. Each has 101 samples spanning normalized time −1 to +1.

![Plots of actual canonical synthetic fixture values: constant position, linear motion and curved constant-acceleration motion as functions of normalized time.](docs/readme-assets/synthetic-trajectories.png)

These fixtures provide a reference for asset serialization, 4D rotation, projection, source-time slicing and cross-language parity. The curves above are generated from the committed fixture CSV files, not from inference.

[Fixture definitions, regeneration and checksums →](examples/synthetic/README.md)

### Experiment B · Real-video feasibility

The first real-video pilot used a metronome but failed human review: the tracked motion did not establish a defensible periodic pendulum trajectory. This negative result was retained as part of the experimental process rather than obscured by visual presentation.

A subsequent experiment used a roughly three-second video of a vintage Grundig television remote rotating on a turntable. The recorded Colab run combined tracked observations with relative depth and decoded timestamps. The resulting candidate was inspected against stationary references and object motion, then explored through 4D rotation and source-time slicing.

| Recorded run | Value |
| :--- | ---: |
| Clip container duration | 3.003 s |
| Decoded timestamp range | 0.042–2.961 s |
| Decoded frames | 71 |
| Initial tracking queries | 651 |
| Retained tracks | 369 |
| Samples in the reviewed asset | 22,408 |

![Three orthographic x-prime/y-prime projections of actual archived Grundig samples after a 44-degree XT rotation, sliced at source-time centres −0.70, 0.00 and +0.70. Shared axes and a shared relative-depth colour scale.](docs/readme-assets/grundig-time-slices.png)

*Data-derived figure from the stored Grundig `.4dv` asset, using the project mathematics. This is a separate illustrative orthographic plot, not a screenshot of the original perspective viewer review. Video source: Maximilian Schönherr, CC BY-SA 4.0; see licensing below.*

**Observed:** most selected object tracks showed coherent motion; selected stationary references remained sufficiently stable; and different temporal slices exposed organized cross-sections of the constructed representation.

**Limitations:** relative-depth estimates exhibited temporal drift, and local tracking/depth failures remained in the record. No smoothing, detrending or per-frame depth normalization was applied. A successful export or visually appealing output is not, on its own, evidence of scientific validity.

**Decision:** WO-005 passed the feasibility gate for this example, with qualifications. It does not establish generalization to arbitrary videos or metric reconstruction accuracy. WO-006 subsequently added the linked source-reference panel without changing the scientific asset or mathematics.

- [Source provenance and inference protocol](examples/real/grundig/README.md)
- [Recorded human review, including failures and checksums](examples/real/grundig/HUMAN-REVIEW.md)
- [Archived canonical viewer asset](viewer/public/examples/grundig/)
- [Source-reference viewer acceptance review](work-orders/WO-006-source-reference-viewer.md#result-and-acceptance-review)

## Development method

This project was developed with **OpenAI Codex within a human-directed, work-order-based research workflow**. The design principle was to establish the research intent and acceptance criteria before implementation, then evaluate the evidence at each stage.

The [Project & Research Bible](PROJECT-RESEARCH-BIBLE.md) is the governing document: it records the research question, scope, exclusions, data and architecture decisions, evaluation and intended deliverables. Six bounded work orders translate that shared reference into individual implementation and review stages.

| Work order | Contribution |
| :--- | :--- |
| [WO-001](work-orders/WO-001-repository-foundation.md) | Repository foundation and research constraints |
| [WO-002](work-orders/WO-002-synthetic-4d-fixtures.md) | Deterministic fixtures and canonical v1 asset I/O |
| [WO-003](work-orders/WO-003-4d-math-engine.md) | Validated 4D mathematics |
| [WO-004](work-orders/WO-004-tesseract-viewer.md) | Tesseract-style viewer, mathematical parity and inspection |
| [WO-005](work-orders/WO-005-real-video-feasibility.md) | Model-assisted video representation and human feasibility gate |
| [WO-006](work-orders/WO-006-source-reference-viewer.md) | Source-reference integration and browser acceptance |

The technical and scientific decisions, including the rejection of the metronome pilot, remain subject to human review. See the [development history](https://github.com/MinervaRose/4d-video-spacetime/commits/main/) for the sequence of changes.

## Reproduce the research

### Python: deterministic data and numerical checks

Python 3.11+ is required. From the repository root:

```bash
python -m venv .venv
```

Activate using `source .venv/bin/activate` (POSIX), `.\.venv\Scripts\Activate.ps1` (PowerShell) or `.venv\Scripts\activate.bat` (Windows Command Prompt).

```bash
python -m pip install -e ".[dev]"
python -m pytest
python -m ruff check .
python -m fourd_video.synthetic --reference --output examples/synthetic
```

If PowerShell activation is restricted, use the environment directly without changing execution policy:

```powershell
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe -m ruff check .
```

The Python requirements are declared in [`pyproject.toml`](pyproject.toml). The synthetic data and mathematical tests do not require a GPU. The reference regeneration command fixes the generation timestamp and reproduces the canonical reference bytes.

### Browser viewer: repeatable build and tests

Use the single committed root npm lockfile. From the repository root:

```bash
npm ci
npm run test --workspace viewer
npm run viewer:build
npm run viewer:dev
```

If Windows PowerShell blocks `npm.ps1`, use `npm.cmd` instead. The production build performs TypeScript checks and emits static files into `viewer/dist/`.

The [WO-006 acceptance record](work-orders/WO-006-source-reference-viewer.md#result-and-acceptance-review) documents 21 passing viewer tests, a successful production build and manual browser checks. These are recorded development results, not a newly executed test report for this README.

### Real video: reproduce the protocol or inspect stored results

The [Colab notebook](notebooks/wo-005-real-video-feasibility.ipynb) documents the approved source, region of interest, decoding, pinned upstream revisions and model-checkpoint identities. The project computes checkpoint checksums at runtime. Model weights are not included; real-video inference may require suitable GPU compute and access to upstream dependencies.

GPU inference is not claimed to be bit-for-bit deterministic. The stored result is a fixed reference: its retained `.4dv` file, metadata and source video can be checked against the hashes reported in the [human review](examples/real/grundig/HUMAN-REVIEW.md).

The stored viewer asset can be explored offline after the frontend dependencies have been installed. The original source video is included once, under `examples/real/grundig/`. Scratch outputs, downloaded model weights and temporary exports belong in the ignored `outputs/`, `checkpoints/`, `downloads/` or `video-outputs/` directories. Never commit credentials or local environment paths.

### Repository guide

```text
PROJECT-RESEARCH-BIBLE.md    Research design, scope and evaluation
work-orders/                Bounded development and acceptance stages
docs/                       Mathematics and canonical asset specifications
src/fourd_video/            Python research tooling
tests/                      Numerical, asset and pipeline checks
examples/synthetic/         Ground-truth data, CSV and checksum manifests
examples/real/grundig/      Source media, provenance and human review
examples/math-parity/       Cross-language mathematical reference cases
notebooks/                  Real-video feasibility workbench
viewer/                     Browser viewer and canonical scene data
artifacts/wo-004/           Archived development screenshots
docs/readme-assets/         README illustrations and generation script
```

The new README illustrations are generated from mathematical geometry and committed data. Their [generation script](docs/readme-assets/generate_figures.py) is provided for inspection and regeneration; Matplotlib is an optional dependency for these figures only.

## Learn with MinervaRose Codex Labs

This project also serves as the first practical experiment in **MinervaRose Codex Labs** — an independent educational series exploring scientific and creative questions through Codex-assisted development.

**Mission 01 · Can We See Time? Exploring Four Dimensions with Codex** is a companion step-by-step tutorial prepared for DEV Community (currently in draft). It introduces the viewer, 4D rotation, the project-bible/work-order method and an optional extension using a suitable video of your own.
[Read it here.](https://dev.to/minervarose/can-we-see-time-exploring-four-dimensions-with-codex-2hm4)

## Citation and archiving

**Sabrina Palis · 2026**  
*Video as Spacetime: A Reproducible Pipeline for Interactive 4D Representation of Monocular Video.*

Research software and experimental artefact. Repository: [MinervaRose/4d-video-spacetime](https://github.com/MinervaRose/4d-video-spacetime).

The current package manifests identify version `0.1.0`. Use the specific Git revision or release you consulted when citing this work. Machine-readable citation metadata is provided in [CITATION.cff](CITATION.cff); author and release metadata remain to be finalized before archival publication.

If you use, adapt or build upon this research in an academic publication,
educational resource or derivative project, please cite the original work
and acknowledge Sabrina Palis as its author.

Open science encourages the circulation of knowledge, while attribution
recognises the intellectual and research contributions that made it possible.

**Zenodo:** a deposit is planned. No DOI or publication record has yet been assigned. After a versioned release is archived, this section will link to the verified Zenodo record and version-specific DOI.

## Licensing and acknowledgements

- **Research software:** [MIT License](LICENSE).
- **Original research documentation and illustrations:** © 2026 Sabrina Palis.
  Licensed under the [Creative Commons Attribution 4.0 International
  License (CC BY 4.0)](LICENSE-CC-BY-4.0), where the author holds the
  necessary rights. Reuse and adaptation, including commercial use,
  are permitted with appropriate attribution, a link to the licence,
  and an indication of any modifications. Third-party materials retain
  their respective licences.
- **Grundig source media:** [Grundig Tele Pilot Fernsehfernbedienung.webm](https://commons.wikimedia.org/wiki/File:Grundig_Tele_Pilot_Fernsehfernbedienung.webm), by Maximilian Schönherr (29 July 2018), licensed [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The included clip is a trimmed, re-encoded derivative with audio removed. See the [source documentation](examples/real/grundig/README.md) for exact processing and provenance. The MIT software licence does not relicense third-party media.
- **Model backends:** TAPIR (TAPNet) and Video Depth Anything Small are external inference dependencies. Refer to the upstream terms identified in the [workbench](notebooks/wo-005-real-video-feasibility.ipynb); their checkpoints are not distributed here.
- **AI assistance:** OpenAI Codex assisted implementation under the documented work-order process. ChatGPT assisted the editorial revision of this README and the generation of its data-driven illustrations. Research claims remain grounded in the documented experiments and human review.

---

<p align="center"><em>Curiosity, reproducibility and epistemic humility.</em> ✨</p>
