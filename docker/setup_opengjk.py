# Build script for the bundled openGJK Cython wrapper (ext/openGJK/examples/cython).
# The upstream setup.py only compiles the .pyx and never links ../../openGJK.c, so the
# extension would fail to import with an undefined symbol (compute_minimum_distance).
# This copy adds the C source and the include path. Run from ext/openGJK/examples/cython.
from setuptools import Extension, setup
from Cython.Build import cythonize
import numpy as np

exts = Extension(
    "openGJK_cython",
    sources=["openGJK_cython.pyx", "../../openGJK.c"],
    include_dirs=["../../include", "../../include/openGJK", np.get_include()],
    extra_compile_args=["-fopenmp"],
    extra_link_args=["-fopenmp"],
)

setup(name="openGJK-cython-version",
      ext_modules=cythonize([exts], language_level="3"))
