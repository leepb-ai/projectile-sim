[![Test projectile model](https://github.com/leepb-ai/projectile-sim/actions/workflows/test.yml/badge.svg)](https://github.com/leepb-ai/projectile-sim/actions/workflows/test.yml)

![Illustration of ideal and drag-affected projectile paths](assets/social-preview.svg)

# Projectile Sim

A small, dependency-free Python model and browser demo for exploring how launch
speed, angle, gravity, and quadratic air resistance shape a projectile's path.

**[Open the interactive simulator](https://leepb-ai.github.io/leepb-ai/projects/projectile-sim.html)**

## Model

The Python module returns sampled positions and velocities, flight time, range,
and maximum height. With zero drag it uses the analytic equations. With drag it
integrates the motion using fourth-order Runge–Kutta:

```text
F_drag = 1/2 * rho * Cd * A * |v| * v
a      = (0, -g) - F_drag / m
```

The browser demo plots both the ideal trajectory and the quadratic-drag model so
their differences are visible at the same launch settings.

## Assumptions and limits

- Two-dimensional motion from level ground; no wind, spin, lift, or collisions.
- Gravity and air density are constant (`1.225 kg/m^3`).
- The drag model uses a fixed reference area (`0.01 m^2`) and a user-selected
  drag coefficient.
- This is an educational approximation, not a validated engineering tool.

## Run locally

Requires Python 3.10+ and Node.js 20+ for tests. The Python model uses only the
standard library.

```bash
python -m unittest discover -s tests -v
python - <<'PY'
from projectile_sim import SimulationParameters, simulate

flight = simulate(SimulationParameters(speed_m_s=35, angle_degrees=45))
print(f"range: {flight.range_m:.1f} m")
print(f"flight time: {flight.flight_time_s:.2f} s")
print(f"max height: {flight.max_height_m:.1f} m")
PY
```

## Repository layout

```text
.
├── assets/social-preview.svg
├── projectile_sim.py
├── practice_test.py
└── tests/test_projectile_sim.py
```

`practice_test.py` keeps the original list, dictionary, and function exercises;
`projectile_sim.py` is the separate motion model.
