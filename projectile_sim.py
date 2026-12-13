"""Two-dimensional projectile motion with optional quadratic air resistance."""

from dataclasses import dataclass
from math import ceil, cos, hypot, isfinite, pi, sin

AIR_DENSITY_KG_M3 = 1.225
MAX_STEPS = 1_000_000


@dataclass(frozen=True)
class SimulationParameters:
    speed_m_s: float = 35.0
    angle_degrees: float = 45.0
    gravity_m_s2: float = 9.81
    mass_kg: float = 1.2
    drag_coefficient: float = 0.47
    area_m2: float = 0.01
    time_step_s: float = 0.02
    max_time_s: float = 200.0


@dataclass(frozen=True)
class Point:
    time_s: float
    x_m: float
    y_m: float
    vx_m_s: float
    vy_m_s: float


@dataclass(frozen=True)
class Trajectory:
    points: tuple[Point, ...]
    flight_time_s: float
    range_m: float
    max_height_m: float


def _validate(parameters: SimulationParameters) -> None:
    values = (
        parameters.speed_m_s,
        parameters.angle_degrees,
        parameters.gravity_m_s2,
        parameters.mass_kg,
        parameters.drag_coefficient,
        parameters.area_m2,
        parameters.time_step_s,
        parameters.max_time_s,
    )
    if not all(isfinite(value) for value in values):
        raise ValueError("All simulation parameters must be finite.")
    if parameters.speed_m_s <= 0:
        raise ValueError("speed_m_s must be greater than zero.")
    if not 0 < parameters.angle_degrees < 90:
        raise ValueError("angle_degrees must be between 0 and 90.")
    if parameters.gravity_m_s2 <= 0 or parameters.mass_kg <= 0:
        raise ValueError("Gravity and mass must be greater than zero.")
    if parameters.drag_coefficient < 0 or parameters.area_m2 <= 0:
        raise ValueError("Drag must be non-negative and area must be positive.")
    if parameters.time_step_s <= 0 or parameters.max_time_s <= 0:
        raise ValueError("time_step_s and max_time_s must be greater than zero.")
    if parameters.max_time_s / parameters.time_step_s > MAX_STEPS:
        raise ValueError(f"The simulation is limited to {MAX_STEPS} integration steps.")


def _vacuum_trajectory(parameters: SimulationParameters) -> Trajectory:
    angle = parameters.angle_degrees * pi / 180
    vx = parameters.speed_m_s * cos(angle)
    vy = parameters.speed_m_s * sin(angle)
    flight_time = 2 * vy / parameters.gravity_m_s2
    range_m = vx * flight_time
    max_height = vy**2 / (2 * parameters.gravity_m_s2)
    steps = max(1, ceil(flight_time / parameters.time_step_s))

    points = []
    for index in range(steps):
        time_s = index * parameters.time_step_s
        points.append(
            Point(
                time_s=time_s,
                x_m=vx * time_s,
                y_m=vy * time_s - 0.5 * parameters.gravity_m_s2 * time_s**2,
                vx_m_s=vx,
                vy_m_s=vy - parameters.gravity_m_s2 * time_s,
            )
        )
    points.append(Point(flight_time, range_m, 0.0, vx, -vy))
    return Trajectory(tuple(points), flight_time, range_m, max_height)


def _derivative(
    state: tuple[float, float, float, float],
    parameters: SimulationParameters,
) -> tuple[float, float, float, float]:
    _, _, vx, vy = state
    relative_speed = hypot(vx, vy)
    drag_scale = (
        0.5
        * AIR_DENSITY_KG_M3
        * parameters.drag_coefficient
        * parameters.area_m2
        / parameters.mass_kg
    )
    return (
        vx,
        vy,
        -drag_scale * relative_speed * vx,
        -parameters.gravity_m_s2 - drag_scale * relative_speed * vy,
    )


def _rk4_step(
    state: tuple[float, float, float, float],
    time_step_s: float,
    parameters: SimulationParameters,
) -> tuple[float, float, float, float]:
    def offset(
        values: tuple[float, float, float, float],
        derivative: tuple[float, float, float, float],
        scale: float,
    ) -> tuple[float, float, float, float]:
        return tuple(value + scale * change for value, change in zip(values, derivative))

    k1 = _derivative(state, parameters)
    k2 = _derivative(offset(state, k1, time_step_s / 2), parameters)
    k3 = _derivative(offset(state, k2, time_step_s / 2), parameters)
    k4 = _derivative(offset(state, k3, time_step_s), parameters)
    return tuple(
        value + time_step_s * (a + 2 * b + 2 * c + d) / 6
        for value, a, b, c, d in zip(state, k1, k2, k3, k4)
    )


def _drag_trajectory(parameters: SimulationParameters) -> Trajectory:
    angle = parameters.angle_degrees * pi / 180
    state = (
        0.0,
        0.0,
        parameters.speed_m_s * cos(angle),
        parameters.speed_m_s * sin(angle),
    )
    points = [Point(0.0, *state)]
    previous = points[0]
    max_height = 0.0
    step_count = ceil(parameters.max_time_s / parameters.time_step_s)

    for index in range(1, step_count + 1):
        time_s = min(index * parameters.time_step_s, parameters.max_time_s)
        actual_step = time_s - previous.time_s
        state = _rk4_step(state, actual_step, parameters)
        current = Point(time_s, *state)

        if current.y_m <= 0:
            fraction = previous.y_m / (previous.y_m - current.y_m)
            landing = Point(
                previous.time_s + fraction * actual_step,
                previous.x_m + fraction * (current.x_m - previous.x_m),
                0.0,
                previous.vx_m_s + fraction * (current.vx_m_s - previous.vx_m_s),
                previous.vy_m_s + fraction * (current.vy_m_s - previous.vy_m_s),
            )
            points.append(landing)
            return Trajectory(
                tuple(points),
                landing.time_s,
                landing.x_m,
                max_height,
            )

        points.append(current)
        max_height = max(max_height, current.y_m)
        previous = current

    raise RuntimeError("The projectile did not reach the ground before max_time_s.")


def simulate(parameters: SimulationParameters = SimulationParameters()) -> Trajectory:
    """Return a sampled trajectory, using an analytic solution when drag is zero."""
    _validate(parameters)
    if parameters.drag_coefficient == 0:
        return _vacuum_trajectory(parameters)
    return _drag_trajectory(parameters)
