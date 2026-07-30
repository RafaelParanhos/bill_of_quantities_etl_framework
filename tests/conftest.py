import os
import sys
import pytest

AIRFLOW_ROOT = os.path.expanduser("~/airflow")
if AIRFLOW_ROOT not in sys.path:
    sys.path.insert(0, AIRFLOW_ROOT)

@pytest.fixture
def project_name():
    return 'test_project'

@pytest.fixture
def assert_row_matches():
    def _assert_row_matches(expected, actual):
        for key, expected_value in expected.items():
            actual_value = actual[key]
            if isinstance(expected_value, float):
                assert actual_value == pytest.approx(expected_value, abs=1e-4)
            else:
                assert actual_value == expected_value
    return _assert_row_matches