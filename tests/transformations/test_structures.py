from dags.transformations.structures import boq_transformations_structures
from dags.common.database import load_to_duckdb
from unittest.mock import MagicMock
import pytest

@pytest.fixture
def test_structure_data():
    struct_data1 = {
        'layer': 'layer1',
        'name': 'string',
        'X': 0,
        'Y': 0
    }

    struct_data2 = {
        'layer': 'layer1',
        'name': 'string',
        'X': 0,
        'Y': 1
    }

    struct_data3 = {
        'layer': 'layer2',
        'name': 'string',
        'X': 0,
        'Y': 2
    }

    struct_data4 = {
        'layer': 'layer3',
        'name': 'string',
        'X': 0,
        'Y': 50
    }

    struct_data5 = {
        'layer': 'layer3',
        'name': 'string',
        'X': 0,
        'Y': 87.49
    }

    struct_data6 = {
        'layer': 'layer1',
        'name': 'string',
        'X': 1,
        'Y': 0
    }

    struct_data7 = {
        'layer': 'layer3',
        'name': 'tracker',
        'X': 1,
        'Y': 1
    }

    struct_data8 = {
        'layer': 'cable',
        'start_x': 0,
        'start_y': 0,
        'end_x': 0,
        'end_y': 0
    }

    return [struct_data1, struct_data2, struct_data3, struct_data4, struct_data5, struct_data6, struct_data7, struct_data8]

def test_boq_transformations_structures_break(tmp_path, monkeypatch, project_name, test_structure_data):
    monkeypatch.setattr("dags.common.database.BaseHook.get_connection", lambda conn_id: MagicMock(host=str(tmp_path)))

    test_structure_data = test_structure_data[:5]

    for struct in test_structure_data:
        struct['project_name'] = project_name

    result = load_to_duckdb(test_structure_data, project_name)
    assert result == 0

    number_of_structures = boq_transformations_structures(project_name)

    assert number_of_structures[0]['Number of Structures'] == 2
    assert len(number_of_structures) == 1

def test_boq_transformations_structures_different_lines(tmp_path, monkeypatch, project_name, test_structure_data):
    monkeypatch.setattr("dags.common.database.BaseHook.get_connection", lambda conn_id: MagicMock(host=str(tmp_path)))

    test_structure_data = test_structure_data[3:-1]

    for struct in test_structure_data:
        struct['project_name'] = project_name

    result = load_to_duckdb(test_structure_data, project_name)
    assert result == 0

    number_of_structures = boq_transformations_structures(project_name)

    assert number_of_structures[0]['Number of Structures'] == 2
    assert len(number_of_structures) == 1


def test_boq_transformations_structures(tmp_path, monkeypatch, project_name, test_structure_data):
    monkeypatch.setattr("dags.common.database.BaseHook.get_connection", lambda conn_id: MagicMock(host=str(tmp_path)))

    for struct in test_structure_data:
        struct['project_name'] = project_name

    result = load_to_duckdb(test_structure_data, project_name)
    assert result == 0

    number_of_structures = boq_transformations_structures(project_name)

    assert number_of_structures[0]['Number of Structures'] == 3
    assert len(number_of_structures) == 1

