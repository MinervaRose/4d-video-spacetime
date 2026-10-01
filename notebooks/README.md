# Reproducibility notebooks

WO-005 adds [a focused Colab workbench](wo-005-real-video-feasibility.ipynb)
for the committed metronome source. It pins the official TAPIR and Video Depth
Anything Small repositories, records checkpoint checksums at runtime, and
separates model inference from deterministic project transformations.

The notebook has not been executed in this repository. Its figures and scene
package become evidence only after an actual Colab GPU run and human review of
stationary-reference and pendulum-associated tracks.

The Python package uses a standard `src/` layout and can be installed from the
repository with pip. This development branch must be present in Colab as a
working tree until it is published; the notebook documents that prerequisite.
