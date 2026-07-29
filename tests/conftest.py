import os
import sys

AIRFLOW_ROOT = os.path.expanduser("~/airflow")
if AIRFLOW_ROOT not in sys.path:
    sys.path.insert(0, AIRFLOW_ROOT)