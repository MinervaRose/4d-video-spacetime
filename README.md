# Video as Spacetime

`4d-video-spacetime` is a research project exploring how a short monocular video
can become an interpretable `(x, y, z, t)` representation. The planned visual
experience is tesseract-style: genuine rotations mixing space and time inside a
projected 4D hypercube, distinct from stacked video frames in a conventional cube.

**Research question:** Can a short monocular video be reproducibly transformed
into an interpretable 4D spatiotemporal representation, and how faithfully are
simple motion structures preserved?

## Current status

WO-001 establishes the repository foundation. WO-002 adds three deterministic
[synthetic fixtures](examples/synthetic/README.md) and canonical v1 asset I/O.
WO-003 validates the Python 4D mathematics. WO-004 adds an experimental browser
viewer for those synthetic assets, with a canonical tesseract, six 4D rotations,
projection modes, and source-time slicing. WO-005 has a deterministic real-video
transformation module and a Colab workbench. The metronome pilot was rejected
at human review. The Grundig Colab run was completed, and its real-video
candidate was inspected in the browser viewer. WO-005 passed the real-video
feasibility gate with documented limitations, including relative-depth temporal
drift and local tracking/depth failures. This camera-relative representation
does not establish metric 3D, world-space reconstruction, or physical spacetime.
See the [Grundig human review](examples/real/grundig/HUMAN-REVIEW.md) for the
detailed decision.

## Architecture

The planned pipeline is:

```text
short video → reconstruction / tracking → (x, y, z, t)
    → validation → canonical 4D asset → browser viewer
```

Python research tooling lives in `src/fourd_video/`; the isolated frontend
workspace lives in `viewer/`. Future Colab notebooks belong in `notebooks/`,
and redistributable examples in `examples/`. The viewer consumes the
canonical asset format independently of any reconstruction model.

Canonical documents:

- [Project and research bible](PROJECT-RESEARCH-BIBLE.md)
- [4D mathematics specification](docs/4d-math-spec.md)
- [4D asset specification](docs/4d-asset-spec.md)
- [Repository foundation work order](work-orders/WO-001-repository-foundation.md)

## Python setup

Requires Python 3.11 or newer. Run from the repository root:

```text
python -m venv .venv
```

Activate in Windows PowerShell with `.\.venv\Scripts\Activate.ps1`, in Windows
Command Prompt with `.venv\Scripts\activate.bat`, or in a POSIX shell with
`source .venv/bin/activate`. Then:

```text
pip install -e ".[dev]"
pytest
ruff check .
```

If PowerShell activation is restricted, use the environment directly without
changing execution policy:

```powershell
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe -m ruff check .
```

Python requirements are declared in `pyproject.toml`; no GPU is required for
the current synthetic and mathematical tests.

## Viewer setup

Use Node.js 22.12 or newer in the Node 22 line, or a supported newer LTS release,
with npm. From the repository root:

```text
cd viewer
npm install
npm run build
npm run dev
```

Open the local URL printed by Vite to explore the synthetic viewer. Use the six
sliders to rotate in 4D and drag the scene to orbit the separate 3D camera.
Run `npm run test` for TypeScript parity and asset tests. The build checks
TypeScript and writes generated files to `viewer/dist/`.

The root npm workspace owns the single `package-lock.json`; viewer dependencies
are declared only in `viewer/package.json`. For repeatable installation from the
lockfile, run `npm ci` at the root, followed by `npm run viewer:build`.
`npm run viewer:dev` is also available at the root. On PowerShell systems where
`npm.ps1` is restricted, use `npm.cmd` for these commands.

## Reproducibility and licensing

Keep generated scratch output in `outputs/`, model downloads in `checkpoints/`
or `downloads/`, and temporary video exports in `video-outputs/`; these directories
are ignored. Small canonical binary examples are not globally ignored.
Never commit credentials or local environment paths.

Software is licensed under [MIT](LICENSE). Data, video, and visual asset licensing
will be handled separately with provenance; no future media licence is assigned
by this foundation.

[CITATION.cff](CITATION.cff) identifies the repository for citation. Author details
can be refined before release; no paper, DOI, publication date, or Zenodo record
has been assigned.
