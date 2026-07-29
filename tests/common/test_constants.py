from dags.common.constants import get_manifest_path
import os

def test_get_manifest_path_expands_home_dir(monkeypatch):
    monkeypatch.setattr("dags.common.constants.Variable.get", lambda key: "~/some/path")
    assert get_manifest_path() == os.path.expanduser("~/some/path")