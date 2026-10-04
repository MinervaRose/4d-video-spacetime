# Reproducibility notebooks

WO-005 adds [a focused Colab workbench](wo-005-real-video-feasibility.ipynb)
for the approved Grundig source. It pins the official TAPIR and Video Depth
Anything Small repositories, records checkpoint checksums at runtime, and
separates model inference from deterministic project transformations.

The earlier metronome source was rejected after a Colab pilot. The Grundig
Colab run was completed, and its candidate was inspected in the browser viewer.
WO-005 passed the real-video feasibility gate with documented limitations,
including relative-depth temporal drift and local tracking/depth failures.
The camera-relative result does not establish metric 3D, world-space
reconstruction, or physical spacetime. See the
[Grundig human review](../examples/real/grundig/HUMAN-REVIEW.md) for the
detailed decision.

The Python package uses a standard `src/` layout and can be installed from the
repository with pip. This development branch must be present in Colab as a
working tree until it is published; the notebook documents that prerequisite.
