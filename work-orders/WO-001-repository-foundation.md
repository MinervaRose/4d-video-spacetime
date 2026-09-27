# WO-001 — Repository Foundation

**Project:** `4d-video-spacetime`  
**Work order:** `WO-001`  
**Status:** Ready for implementation  
**Purpose:** Establish a clean, reproducible repository foundation before any 4D mathematics, viewer logic, reconstruction pipeline, or visual experimentation is implemented.

---

## 1. Objective

Create the repository structure, development environment, reproducibility scaffolding, baseline tests, and canonical documentation required for the project.

This work order is intentionally infrastructural.

It must **not** implement:

- 4D rotations;
- tesseract rendering;
- synthetic trajectory generation;
- video reconstruction;
- tracking;
- temporal slicing;
- hero visual effects.

Those belong to later work orders.

---

## 2. Canonical documents to read first

Before modifying anything, read these files in full:

```text
PROJECT-RESEARCH-BIBLE.md
docs/4d-math-spec.md
docs/4d-asset-spec.md
```

If any instruction in this work order conflicts with a canonical document:

1. stop;
2. report the conflict clearly;
3. do not silently choose one interpretation.

Do not modify the canonical documents unless explicitly instructed.

---

## 3. Pre-implementation inspection

Before making changes:

1. inspect the repository tree;
2. inspect the current Git branch;
3. inspect `git status`;
4. identify any existing project files, environments, dependencies, or configuration;
5. report conflicts, missing prerequisites, or ambiguous existing structure.

Do not delete or overwrite user-authored files without explicit justification.

Work on a development branch rather than directly on `main`.

Recommended branch name:

```text
dev/wo-001-repository-foundation
```

---

## 4. Target repository structure

Create a minimal structure approximately equivalent to:

```text
4d-video-spacetime/
├── README.md
├── LICENSE
├── CITATION.cff
├── .gitignore
├── .editorconfig
├── pyproject.toml
├── package.json
├── package-lock.json
├── PROJECT-RESEARCH-BIBLE.md
│
├── docs/
│   ├── 4d-math-spec.md
│   └── 4d-asset-spec.md
│
├── src/
│   └── fourd_video/
│       └── __init__.py
│
├── tests/
│   └── test_smoke.py
│
├── viewer/
│   ├── package.json
│   ├── tsconfig.json
│   ├── index.html
│   └── src/
│       └── main.ts
│
├── notebooks/
│   └── README.md
│
├── examples/
│   ├── synthetic/
│   └── real/
│
├── scripts/
│
└── work-orders/
    └── WO-001-repository-foundation.md
```

Minor structural adjustments are acceptable if they improve clarity without changing the architecture.

Do not create large empty hierarchies speculatively.

---

## 5. Python environment

Use modern Python tooling through `pyproject.toml`.

Target:

```text
Python >= 3.11
```

The first work order should include only lightweight baseline dependencies.

Do **not** install heavy ML packages yet unless already required by the existing repository.

Suggested development dependencies:

```text
pytest
ruff
```

Optional:

```text
mypy
```

if it can be added without unnecessary complexity.

The package name should avoid invalid Python identifiers.

Recommended import package:

```text
fourd_video
```

Repository name remains:

```text
4d-video-spacetime
```

---

## 6. JavaScript / TypeScript environment

Create the viewer as an isolated frontend workspace under:

```text
viewer/
```

Use:

```text
TypeScript
Vite
```

Do not add Three.js or WebGPU-specific implementation in this work order unless needed only to prove the build toolchain.

The goal is simply:

```text
npm install
npm run build
```

must succeed.

Use a minimal browser page proving that the viewer workspace builds and runs.

Avoid framework dependencies unless clearly justified.

For v1 foundation, prefer plain TypeScript over React unless the repository already contains a reason to use React.

---

## 7. Root package metadata

If a root `package.json` is useful for orchestration, keep it minimal.

It may provide convenience scripts such as:

```text
npm run viewer:build
npm run viewer:dev
```

Do not duplicate dependency ownership unnecessarily between root and `viewer/`.

---

## 8. Git ignore rules

Create a `.gitignore` appropriate for:

- Python;
- Node;
- Vite;
- Jupyter;
- Colab-generated temporary files;
- operating-system noise;
- local virtual environments;
- build artefacts;
- caches;
- local model checkpoints;
- large temporary video outputs.

Do not ignore canonical example assets merely because they are binary.

Later work orders may intentionally version small `.4dv` fixtures.

---

## 9. Editor configuration

Create `.editorconfig` with simple cross-platform defaults.

Use:

```text
UTF-8
LF line endings
final newline
spaces
```

Reasonable indentation:

```text
4 spaces for Python
2 spaces for JSON / TypeScript / web files
```

Do not introduce elaborate editor-specific configuration.

---

## 10. README

Create a concise root `README.md`.

It should include:

- project title;
- one-paragraph project description;
- current status;
- research question;
- clear statement that this is a tesseract-style `(x,y,z,t)` project;
- distinction from stacked video in a conventional cube;
- high-level architecture;
- current development phase;
- basic setup commands;
- licence;
- citation status.

Do not overpromise unfinished functionality.

Do not claim that video reconstruction already works.

A short architecture diagram in Markdown is acceptable.

---

## 11. Citation metadata

Create `CITATION.cff`.

Use placeholders only where information is genuinely not yet known.

It should identify:

```text
title: Video as Spacetime
repository: 4d-video-spacetime
```

Do not invent:

- DOI;
- publication date;
- journal;
- paper citation;
- Zenodo record.

These will be added later.

---

## 12. Licence

If no licence has already been selected in the repository, use:

```text
MIT
```

for software.

Do not assign licences to future datasets, videos, or visual assets in this work order.

Document that data/media licensing will be handled separately.

If an existing licence is already present, preserve it and report any conflict rather than replacing it.

---

## 13. Python smoke test

Create at least one minimal test proving that:

- the Python package imports;
- the test runner is configured correctly.

Example intent:

```text
import fourd_video
```

Do not implement fake 4D functions merely to create tests.

The goal is infrastructure validation only.

---

## 14. Viewer smoke test

The viewer must have a minimal entry point that:

- loads successfully;
- displays a simple project title or placeholder;
- builds without TypeScript errors.

Do not implement:

- canvas rendering;
- 3D scenes;
- tesseract geometry;
- animation;
- shader code.

The placeholder should make clear that the interactive viewer has not yet been implemented.

---

## 15. Notebook directory

Create:

```text
notebooks/README.md
```

It should explain that the project will later contain a compact Colab-compatible reproducibility notebook.

Do not create the main notebook yet.

Do not add placeholder notebook files with no content.

---

## 16. Example-data directories

Create:

```text
examples/synthetic/
examples/real/
```

Include a short README where helpful.

Do not add arbitrary demo media.

Real source video must later be:

- openly licensed;
- self-created;
- or otherwise redistributable.

Synthetic fixtures belong to `WO-002`.

---

## 17. Scripts directory

Create:

```text
scripts/
```

only if it contains at least one useful lightweight helper.

Do not create speculative empty scripts.

A simple environment/check helper is acceptable if it materially improves reproducibility.

---

## 18. Development commands

Document a minimal local workflow.

Python:

```text
python -m venv .venv
```

Activation instructions may be shown for common systems.

Then:

```text
pip install -e ".[dev]"
pytest
ruff check .
```

Viewer:

```text
cd viewer
npm install
npm run build
```

Because the user commonly works on Windows, commands should remain compatible with Windows where practical.

Do not require Unix-only shell tooling for core setup.

---

## 19. Colab compatibility principle

No Colab notebook is required in WO-001.

However, repository structure and Python imports must be compatible with later execution in Google Colab.

Avoid assumptions about:

- local GPU drivers;
- CUDA installation on the user's machine;
- machine-specific absolute paths;
- local-only secrets.

Heavy compute will be introduced later.

---

## 20. Reproducibility principle

The foundation must support later archival.

Prefer:

- explicit dependency declarations;
- deterministic tests;
- relative paths;
- small committed fixtures;
- documented commands;
- no hidden local state.

Do not commit:

- credentials;
- model access tokens;
- private paths;
- large downloaded checkpoints;
- environment-specific secrets.

---

## 21. Code quality

Configure lightweight code-quality tooling.

Python:

```text
ruff
pytest
```

TypeScript:

Use the standard Vite/TypeScript compiler checks available through the viewer build.

Do not introduce a large formatting/linting stack unless necessary.

The goal is low maintenance.

---

## 22. Explicit non-goals

WO-001 must not:

- choose or integrate a reconstruction model;
- choose or integrate a tracking model;
- implement `.4dv` serialization;
- implement synthetic motion fixtures;
- implement 4D matrices;
- implement 4D projection;
- implement a tesseract;
- implement Three.js rendering;
- implement WebGPU shaders;
- create the research notebook;
- create validation metrics;
- optimize performance;
- design the hero experience.

If tempted to implement these, stop.

---

## 23. Required checks before completion

Run and report the result of:

```text
git status
```

Python checks:

```text
pytest
ruff check .
```

Viewer checks:

```text
npm run build
```

If the repository uses different equivalent commands because of justified existing tooling, report them.

All checks should pass before this work order is considered complete.

---

## 24. Deliverables

WO-001 is complete when the repository contains:

```text
README.md
LICENSE
CITATION.cff
.gitignore
.editorconfig
pyproject.toml
src/fourd_video/
tests/
viewer/
notebooks/
examples/
docs/
work-orders/
```

with:

- installable Python package scaffolding;
- passing Python smoke test;
- passing lint check;
- buildable TypeScript/Vite viewer shell;
- canonical docs preserved;
- basic reproducibility instructions.

---

## 25. Acceptance criteria

All of the following must be true:

- repository structure is clean and minimal;
- project imports successfully in Python;
- `pytest` passes;
- `ruff check .` passes;
- viewer dependencies install;
- viewer production build succeeds;
- README accurately describes the current project state;
- no scientific functionality is falsely represented as implemented;
- no heavy ML dependencies are introduced;
- no secrets or machine-specific paths are committed;
- canonical specifications remain unchanged unless explicitly required;
- work is isolated on a development branch.

---

## 26. Stop condition

After the acceptance criteria pass:

**STOP.**

Do not continue into WO-002.

Do not generate synthetic trajectories.

Do not implement 4D mathematics.

Do not begin the viewer.

Report:

1. files created or changed;
2. commands run;
3. test/build results;
4. any deviations from this work order;
5. any issues that should be considered before WO-002.

Wait for review before continuing.

---

## 27. Guiding rule

**Build the runway, not the aircraft.**

WO-001 exists only to make the next work orders clean, reproducible, and difficult to misinterpret.
