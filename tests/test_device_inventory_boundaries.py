from __future__ import annotations

import unittest

from oplague.device_inventory import _id_values, validate_inventory_timeout


class DeviceInventoryBoundaryTests(unittest.TestCase):
    def test_timeout_accepts_bounded_integer(self) -> None:
        self.assertEqual(validate_inventory_timeout(1), 1)
        self.assertEqual(validate_inventory_timeout(30), 30)
        self.assertEqual(validate_inventory_timeout(300), 300)

    def test_timeout_rejects_bool_float_zero_negative_and_unbounded(self) -> None:
        for value in (True, False, 0, -1, 301, 30.0, "30", None):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    validate_inventory_timeout(value)

    def test_hardware_id_lists_are_normalized_without_inventing_values(self) -> None:
        self.assertEqual(_id_values(None), [])
        self.assertEqual(_id_values(" PCI\\VEN_1234 "), ["PCI\\VEN_1234"])
        self.assertEqual(_id_values([" PCI\\VEN_1234 ", "", None, 12]),
                         ["PCI\\VEN_1234"])


if __name__ == "__main__":
    unittest.main()
