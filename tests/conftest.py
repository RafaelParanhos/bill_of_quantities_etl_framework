import os
import sys
import pytest

AIRFLOW_ROOT = os.path.expanduser("~/airflow")
if AIRFLOW_ROOT not in sys.path:
    sys.path.insert(0, AIRFLOW_ROOT)

@pytest.fixture
def project_name():
    return 'test_project'