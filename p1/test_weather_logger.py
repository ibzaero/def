"""Unit tests for the ground weather logger."""
import unittest
from datetime import datetime

import weather_logger


class WeatherLoggerTests(unittest.TestCase):
    def setUp(self):
        self.sample = {
            "temperature_c": 10.5,
            "humidity_pct": 60,
            "pressure_hpa": 1013.2,
            "wind_speed_m_s": 2.0,
            "wind_direction_deg": 180,
        }

    def test_valid_record_has_utc_timestamp_and_source(self):
        row = weather_logger.validate(self.sample, "TEST")
        parsed = datetime.fromisoformat(row["timestamp_utc"])
        self.assertIsNotNone(parsed.tzinfo)
        self.assertEqual(row["source"], "TEST")
        self.assertEqual(row["temperature_c"], 10.5)

    def test_wind_fields_may_be_missing(self):
        sample = dict(self.sample)
        sample.pop("wind_speed_m_s")
        sample.pop("wind_direction_deg")
        row = weather_logger.validate(sample, "TEST")
        self.assertEqual(row["wind_speed_m_s"], "")
        self.assertEqual(row["wind_direction_deg"], "")

    def test_out_of_range_humidity_is_rejected(self):
        sample = dict(self.sample, humidity_pct=140)
        with self.assertRaises(ValueError):
            weather_logger.validate(sample, "TEST")

    def test_boolean_is_not_accepted_as_a_measurement(self):
        sample = dict(self.sample, temperature_c=True)
        with self.assertRaises(ValueError):
            weather_logger.validate(sample, "TEST")


if __name__ == "__main__":
    unittest.main()
