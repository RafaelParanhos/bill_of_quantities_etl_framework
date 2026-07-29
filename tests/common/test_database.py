import pytest
from dags.common.database import get_db_connection, load_to_duckdb
from unittest.mock import MagicMock
import duckdb
import os

@pytest.fixture
def data1():
    return {
            'type': 'type1',
            'layer': 'layer1',
            'handle': 'handle1',
            'name': 'name1',
            'start_x': 1.1,
            'start_y': 1.2,
            'end_x': 1.3,
            'end_y': 1.4,
            'length': 1.5,
            'center_x': 1.6,
            'center_y': 1.7,
            'radius': 1.8,
            'major_radius': 1.9,
            'X': 1.11,
            'Y': 1.12,
            'rotation': 1.13,
            'PRK': 'PRK1',
            'UFV': 'UFV1',
            'PST': 'PST1',
            'INV': 'INV1',
            'EFX': 'EFX1',
            'STR': 'STR1',
            'GRP': 'GRP1',
            'QBT': 'QBT1',
            'DSJ': 'DSJ1',
            'PVM': 'PVM1',
            'color': 'color1'
        }

@pytest.fixture
def data2():
    return {
            'type': 'type2',
            'layer': 'layer2',
            'handle': 'handle2',
            'name': 'name2',
            'start_x': 2.1,
            'start_y': 2.2,
            'end_x': 2.3,
            'end_y': 2.4,
            'length': 2.5,
            'center_x': 2.6,
            'center_y': 2.7,
            'radius': 2.8,
            'major_radius': 2.9,
            'X': 2.11,
            'Y': 2.12,
            'rotation': 2.13,
            'PRK': 'PRK2',
            'UFV': 'UFV2',
            'PST': 'PST2',
            'INV': 'INV2',
            'EFX': 'EFX2',
            'STR': 'STR2',
            'GRP': 'GRP2',
            'QBT': 'QBT2',
            'DSJ': 'DSJ2',
            'PVM': 'PVM2',
            'color': 'color2'
        }

@pytest.fixture
def data3():
    return {
            'type': 'type3',
            'layer': 'layer3',
            'handle': 'handle3',
            'name': 'name3',
            'start_x': 3.1,
            'start_y': 3.2,
            'end_x': 3.3,
            'end_y': 3.4,
            'length': 3.5,
            'center_x': 3.6,
            'center_y': 3.7,
            'radius': 3.8,
            'major_radius': 3.9,
            'X': 3.11,
            'Y': 3.12,
            'rotation': 3.13,
            'PRK': 'PRK3',
            'UFV': 'UFV3',
            'PST': 'PST3',
            'INV': 'INV3',
            'EFX': 'EFX3',
            'STR': 'STR3',
            'GRP': 'GRP3',
            'QBT': 'QBT3',
            'DSJ': 'DSJ3',
            'PVM': 'PVM3',
            'color': 'color3'
        }

@pytest.fixture
def project_name():
    return 'test_project'

def assert_row_matches(expected, actual):
    for key, expected_value in expected.items():
        actual_value = actual[key]
        if isinstance(expected_value, float):
            assert actual_value == pytest.approx(expected_value, abs=1e-4)
        else:
            assert actual_value == expected_value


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

def test_load_to_duckdb_schema_creation(tmp_path, monkeypatch):
    monkeypatch.setattr("dags.common.database.BaseHook.get_connection", lambda conn_id: MagicMock(host=str(tmp_path)))

    result = load_to_duckdb([],'test_project')

    conn = get_db_connection(read_only=True)
    column_names = conn.sql("SELECT column_name FROM information_schema.columns WHERE table_name = 'cad_entities'")
    column_names = column_names.fetchdf()

    all_columns = [
        'project_name', 'type', 'layer', 'handle', 'name',
        'start_x', 'start_y', 'end_x', 'end_y', 'length',
        'center_x', 'center_y', 'radius', 'major_radius',
        'X', 'Y', 'rotation',
        'PRK', 'UFV', 'PST', 'INV', 'EFX', 'STR', 'GRP',
        'QBT', 'DSJ', 'PVM',
        'ingestion_timestamp',
        'color'
    ]

    conn.close()

    assert set(column_names['column_name']) == set(all_columns)
    assert result == 0

def test_load_to_duckdb_row_insertion(tmp_path, monkeypatch, data1, data2, project_name):
    monkeypatch.setattr("dags.common.database.BaseHook.get_connection", lambda conn_id: MagicMock(host=str(tmp_path)))

    data = [data1, data2]
    result = load_to_duckdb(data,project_name)

    conn = get_db_connection(read_only=True)
    test_table = conn.sql("SELECT * FROM cad_entities ORDER BY handle")
    test_table_df = test_table.fetchdf().to_dict(orient='records')

    conn.close()

    assert_row_matches(data1, test_table_df[0])
    assert_row_matches(data2, test_table_df[1])

    assert test_table_df[0]['project_name'] == test_table_df[1]['project_name'] == project_name
    assert result == 0
    assert len(test_table_df) == 2

def test_load_to_duckdb_rewriting_tables(tmp_path, monkeypatch, data1, data2, data3, project_name):
    monkeypatch.setattr("dags.common.database.BaseHook.get_connection", lambda conn_id: MagicMock(host=str(tmp_path)))

    data = [data1, data2]
    result = load_to_duckdb(data, project_name)
    assert result == 0

    result2 = load_to_duckdb([data3], project_name, rewrite=True)
    assert result2 == 0

    conn = get_db_connection(read_only=True)
    test_table = conn.sql("SELECT * FROM cad_entities ORDER BY handle")
    test_table_df = test_table.fetchdf().to_dict(orient='records')

    conn.close()

    assert_row_matches(data3, test_table_df[0])

    assert len(test_table_df) == 1
    assert test_table_df[0]['project_name'] == project_name

def test_load_to_duckdb_not_rewriting_tables(tmp_path, monkeypatch, data1, data2, data3, project_name):
    monkeypatch.setattr("dags.common.database.BaseHook.get_connection", lambda conn_id: MagicMock(host=str(tmp_path)))

    data = [data1, data2]
    result = load_to_duckdb(data, project_name)
    assert result == 0

    result2 = load_to_duckdb([data3], project_name, rewrite=False)
    assert result2 == 0

    conn = get_db_connection(read_only=True)
    test_table = conn.sql("SELECT * FROM cad_entities ORDER BY handle")
    test_table_df = test_table.fetchdf().to_dict(orient='records')

    conn.close()

    assert_row_matches(data1, test_table_df[0])
    assert_row_matches(data2, test_table_df[1])
    assert_row_matches(data3, test_table_df[2])

    assert len(test_table_df) == 3
    assert test_table_df[0]['project_name'] == test_table_df[1]['project_name'] == test_table_df[2]['project_name'] == project_name


