import unittest
import pytest
from tests import BaseTestCase


@pytest.mark.unit
class MonitoringRoutesTestCases(BaseTestCase):

    def test_monitoring_route(self):
        with self.test_client as tc:
            response = tc.get("/healthz")
        self.assert_status(200, response.status_code)
        self.assertEqual({"message": "Healthy!"}, response.json())


if __name__ == "__main__":
    unittest.main()
