import math
import unittest

from projectile_sim import SimulationParameters, simulate


class ProjectileSimulationTests(unittest.TestCase):
    def test_vacuum_solution_matches_analytic_range_and_height(self):
        trajectory = simulate(
            SimulationParameters(
                speed_m_s=10,
                angle_degrees=45,
                gravity_m_s2=10,
                drag_coefficient=0,
            )
        )

        self.assertAlmostEqual(trajectory.range_m, 10)
        self.assertAlmostEqual(trajectory.flight_time_s, math.sqrt(2))
        self.assertAlmostEqual(trajectory.max_height_m, 2.5)
        self.assertEqual(trajectory.points[-1].y_m, 0)

    def test_quadratic_drag_reduces_range_and_height(self):
        vacuum = simulate(
            SimulationParameters(speed_m_s=30, angle_degrees=45, drag_coefficient=0)
        )
        with_drag = simulate(
            SimulationParameters(speed_m_s=30, angle_degrees=45, drag_coefficient=0.47)
        )

        self.assertLess(with_drag.range_m, vacuum.range_m)
        self.assertLess(with_drag.max_height_m, vacuum.max_height_m)
        self.assertGreater(with_drag.flight_time_s, 0)
        self.assertEqual(with_drag.points[-1].y_m, 0)

    def test_zero_drag_uses_the_same_closed_form_as_expected(self):
        trajectory = simulate(
            SimulationParameters(
                speed_m_s=20,
                angle_degrees=30,
                gravity_m_s2=9.81,
                drag_coefficient=0,
            )
        )
        expected_range = 20**2 * math.sin(math.radians(60)) / 9.81

        self.assertAlmostEqual(trajectory.range_m, expected_range)

    def test_rejects_non_physical_parameters(self):
        with self.assertRaisesRegex(ValueError, "angle_degrees"):
            simulate(SimulationParameters(angle_degrees=90))
        with self.assertRaisesRegex(ValueError, "mass"):
            simulate(SimulationParameters(mass_kg=0))

    def test_rejects_an_unbounded_number_of_integration_steps(self):
        with self.assertRaisesRegex(ValueError, "integration steps"):
            simulate(SimulationParameters(time_step_s=0.000001))


if __name__ == "__main__":
    unittest.main()
