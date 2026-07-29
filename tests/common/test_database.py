import pytest
from dags.common.database import get_db_connection, load_to_duckdb
from unittest.mock import MagicMock
import duckdb
import os


def test_get_db_connection(monkeypatch):
    mock_get_connection = MagicMock(return_value=MagicMock(host="/some/base/path"))
    mock_duckdb_connection = MagicMock(return_value="fake_connection")

    monkeypatch.setattr("dags.common.database.BaseHook.get_connection", mock_get_connection)
    monkeypatch.setattr("dags.common.database.duckdb.connect", mock_duckdb_connection)

    result = get_db_connection(read_only=True)

    mock_get_connection.assert_called_once_with("duckdb_default")
    mock_duckdb_connection.assert_called_once_with(
        os.path.join("/some/base/path", "pv_projects.duckdb"),
        read_only=True,
    )

    assert result == "fake_connection"

def test_get_db_connection_read_only(tmp_path, monkeypatch):
    monkeypatch.setattr("dags.common.database.BaseHook.get_connection", lambda conn_id: MagicMock(host=str(tmp_path)))

    conn = get_db_connection(read_only=False)
    conn.execute("CREATE TABLE t (x INT)")
    conn.close()

    ro_conn = get_db_connection(read_only=True)
    with pytest.raises(duckdb.Error):
        ro_conn.execute("INSERT INTO t VALUES (1)")
    ro_conn.close()

def test_load_to_duckdb():
    pass
