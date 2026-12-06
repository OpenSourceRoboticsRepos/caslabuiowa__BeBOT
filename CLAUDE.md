# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

BeBOT (Bernstein/Bezier Optimal Trajectories), the toolkit from "BeBOT: Bernstein Polynomial Toolkit
for Trajectory Generation" (IROS 2019). Trajectories are Bernstein polynomials (Bezier curves); an
optimal control problem is transcribed into an NLP over the control points and solved with
`scipy.optimize.minimize(method='SLSQP')`. Constraints (speed, angular rate, obstacle avoidance,
inter-vehicle separation) are enforced on control points of degree-elevated Bernstein polynomials,
which by the convex-hull property bound the continuous-time curve. Pure Python + numba, no ROS.

## Layout / architecture

- `polynomial/base.py` - `Base` class (control points, t0/tf, dim/deg).
- `polynomial/bernstein.py` - `Bernstein`: evaluation (de Casteljau), `diff`, `integrate`, `elev`,
  `split`, arithmetic (`+ - * /`, `/` gives a `RationalBernstein`), `normSquare`, `min`/`max`
  (branch-and-bound on control points), `minDist`/`collCheck` (need the optional openGJK Cython
  extension `openGJK_cython.pygjk`), plotting. numba-jitted helpers at module level.
- `polynomial/rationalbernstein.py` - rational Bernstein polynomials.
- `optimization/` - constraint builders returning control-point vectors: `Speed.speed` (squared
  speed), `AngularRate.angularRate`, `TemporalSeparation.temporalSeparation` (squared distance
  between vehicles), `SpatialSeparation`, `ObstacleAvoidance.obstacleAvoidance`.
- `constants.py` - `DEG_ELEV = 10` default degree elevation.
- `Examples/` - paper examples, each a script with `Parameters`, `initGuess`, `reshape`, `nonlcon`,
  `cost`, `buildTrajList` and a `__main__` that solves and plots: `DubinsCarTimeOptimal.py`,
  `ClutteredEnvironment.py`, `AirTrafficControl.py` (cartopy only for the projection),
  `AirTrafficControlSpatial.py`, `SequentialSwarm.py`, `3D_*`/`HawksLogo*` (100-1000 vehicles,
  slow), `BernsteinProperties.py` (figures of the properties). `utils.saveFigs` writes SVGs with
  `os.mkdir` (needs a `Figures/` dir in the cwd for nested FIG_DIRs).
- `Tests/` - plain scripts (not pytest): `BernsteinTests.py` (`_min`), `TrueMinimum.py`
  (`trueMin` of a rational angular-rate polynomial), `SequentialPlanning.py` (1000 straight 3D trajs).
- `ext/openGJK/` - frozen openGJK (C) with a Cython wrapper in `examples/cython`.

Imports: code uses both `from polynomial.bernstein import ...` and `from BeBOT.polynomial...`, so
the repo directory must be named `BeBOT` and both its parent and itself must be on `PYTHONPATH`.

## Build / run (upstream)

Conda env from `bebotenv.yml` (unpinned: cartopy, matplotlib, numba, numpy, pandas, scipy). Run
examples from `Examples/` with the repo root on `PYTHONPATH`. openGJK: `pip install Cython`, then
`pip install .` in `ext/openGJK/examples/cython` (upstream setup.py does not link `openGJK.c`; see
`docker/setup_opengjk.py`).

## Docker (replication)

- `Dockerfile` - python:3.9-slim-bookworm, numpy 1.23.5, scipy 1.9.3, numba 0.56.4,
  matplotlib 3.6.3, pandas 1.5.3, cartopy 0.22.0, Cython<3, pytest; repo copied to `/opt/BeBOT`,
  `PYTHONPATH=/opt:/opt/BeBOT`; openGJK Cython extension built with `docker/setup_opengjk.py`.
- `docker/run_demo.sh` (default CMD) - 1) `pytest docker/test_bebot.py` (bundled Tests scripts run
  as-is + Bernstein property checks vs dense sampling + openGJK minDist); 2) `docker/demo_eval.py`
  solves the Dubins (degElev 0/30/100/inf), cluttered-environment (3 vehicles, 6 obstacles) and
  air-traffic-control (4 flights) examples, reporting cost, SLSQP status, solve time, min(nonlcon)
  and constraints checked on 2001 samples per curve; 3) runs unmodified `Examples/*.py` headless
  (`docker/headless/sitecustomize.py` makes `plt.show()` save PNGs). Prints `[demo] RESULT: PASS|FAIL`.

```
docker build --progress=plain -t osrr/caslabuiowa__bebot:demo .
docker run --rm --name osrr_bebot -u $(id -u):$(id -g) -v $PWD/bebot_out:/out osrr/caslabuiowa__bebot:demo
```
Env: `DEMO_EXAMPLES="Dubins Cluttered ATC"`, `DEMO_RUN_SCRIPTS=0|1`, `DEMO_SCRIPTS="..."`,
`DEMO_SCRIPT_TIMEOUT=600`. CPU only; ~30 s total.

<!-- osrr-prebuilt-image -->
- Prebuilt image (instead of building): the fork's GitHub Actions workflow (`.github/workflows/osrr-docker.yml`)
  builds this Dockerfile on every push to `osrr-replication` and publishes it as a public package (linux/amd64):
  `docker pull ghcr.io/opensourceroboticsrepos/caslabuiowa__bebot:demo`
  `docker tag ghcr.io/opensourceroboticsrepos/caslabuiowa__bebot:demo osrr/caslabuiowa__bebot:demo`
  then use the same `docker run` command as above. The demo itself still runs locally (data/GPU as noted above).
