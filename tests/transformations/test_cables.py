from transformations.cables import boq_transformations_cables
from common.database import load_to_duckdb
from unittest.mock import MagicMock
import pytest

@pytest.fixture
def test_cable_data():
    cable_data1 = {
        'layer': 'EMF_bt_vala_btca_1xC',
        'start_x': 1,
        'start_y': 2,
        'end_x': 3,
        'end_y': 4,
        'length': 5,
    }

    cable_data2 = {
        'layer': 'EMF_bt_vala_btca_1xC',
        'start_x': 1.1,
        'start_y': 2.1,
        'end_x': 3.1,
        'end_y': 4.1,
        'length': 5.1,
    }

    cable_data3 = {
        'layer': 'EMF_bt_vala_btca_2xC',
        'start_x': 6,
        'start_y': 7,
        'end_x': 8,
        'end_y': 9,
        'length': 10,
    }

    cable_data4 = {
        'layer': 'EMF_cabo_solar_negativo',
        'start_x': 11,
        'start_y': 12,
        'end_x': 13,
        'end_y': 14,
        'length': 15,
    }

    cable_data5 = {
        'layer': 'EMF_cabo_solar_negativo',
        'start_x': 11.1,
        'start_y': 12.1,
        'end_x': 13.1,
        'end_y': 14.1,
        'length': 15.1,
    }

    cable_data6 = {
        'layer': 'EMF_cabo_solar_positivo',
        'start_x': 16,
        'start_y': 17,
        'end_x': 18,
        'end_y': 19,
        'length': 20,
    }

    cable_data7 = {
        'layer': 'EMF_bt_eletroduto_1S',
        'start_x': 21,
        'start_y': 22,
        'end_x': 23,
        'end_y': 24,
        'length': 25,
    }

    cable_data8 = {
        'layer': 'EMF_bt_eletroduto_1S',
        'start_x': 21.1,
        'start_y': 22.1,
        'end_x': 23.1,
        'end_y': 24.1,
        'length': 25.1,
    }

    cable_data9 = {
        'layer': 'EMF_bt_eletroduto_2S',
        'start_x': 26,
        'start_y': 27,
        'end_x': 28,
        'end_y': 29,
        'length': 30,
    }

    cable_data10 = {
        'layer': 'EMF_vala_CC_1C',
        'start_x': 31,
        'start_y': 32,
        'end_x': 33,
        'end_y': 34,
        'length': 35,
    }

    cable_data11 = {
        'layer': 'EMF_vala_CC_1C',
        'start_x': 31.1,
        'start_y': 32.1,
        'end_x': 33.1,
        'end_y': 34.1,
        'length': 35.1,
    }

    cable_data12 = {
        'layer': 'EMF_vala_CC_2C',
        'start_x': 36,
        'start_y': 37,
        'end_x': 38,
        'end_y': 39,
        'length': 40,
    }

    cable_data13 = {
        'layer': 'EMF_DC_vala',
        'start_x': 36.1,
        'start_y': 37.1,
        'end_x': 38.1,
        'end_y': 39.1,
        'length': 40.1,
    }

    cable_data14 = {
        'layer': 'EMF_bt_watercourse_ductbank_01xC',
        'start_x': 41,
        'start_y': 42,
        'end_x': 43,
        'end_y': 44,
        'length': 45,
    }

    cable_data15 = {
        'layer': 'EMF_bt_watercourse_ductbank_01xC',
        'start_x': 46,
        'start_y': 47,
        'end_x': 48,
        'end_y': 49,
        'length': 50,
    }

    cable_data16 = {
        'layer': 'EMF_bt_access_ductbank_04xC',
        'start_x': 51,
        'start_y': 52,
        'end_x': 53,
        'end_y': 54,
        'length': 55,
    }

    return [cable_data1, cable_data2, cable_data3, cable_data4, cable_data5, cable_data6, cable_data7, cable_data8, cable_data9, cable_data10, cable_data11, cable_data12, cable_data13, cable_data14, cable_data15, cable_data16]

def test_boq_transformations_cables_AC(tmp_path, monkeypatch, project_name, test_cable_data):
    monkeypatch.setattr("common.database.BaseHook.get_connection", lambda conn_id: MagicMock(host=str(tmp_path)))

    for cable in test_cable_data:
        cable['project_name'] = project_name

    result = load_to_duckdb(test_cable_data, project_name)
    assert result == 0

    processed_data = boq_transformations_cables(project_name)
    print(processed_data)

    assert processed_data['AC Cables'][0]['total_length'] == pytest.approx(test_cable_data[0]['length'] + test_cable_data[1]['length'])
    assert processed_data['AC Cables'][1]['total_length'] == pytest.approx(test_cable_data[2]['length'])
    assert len(processed_data['AC Cables']) == 2

def test_boq_transformations_cables_DC_cables(tmp_path, monkeypatch, project_name, test_cable_data):
    monkeypatch.setattr("common.database.BaseHook.get_connection", lambda conn_id: MagicMock(host=str(tmp_path)))

    for cable in test_cable_data:
        cable['project_name'] = project_name

    result = load_to_duckdb(test_cable_data, project_name)
    assert result == 0

    processed_data = boq_transformations_cables(project_name)

    assert processed_data['DC Cables'][0]['total_length'] == pytest.approx(test_cable_data[3]['length'] + test_cable_data[4]['length'])
    assert processed_data['DC Cables'][1]['total_length'] == pytest.approx(test_cable_data[5]['length'])
    assert len(processed_data['DC Cables']) == 2

def test_boq_transformations_cables_DC_ducts(tmp_path, monkeypatch, project_name, test_cable_data):
    monkeypatch.setattr("common.database.BaseHook.get_connection", lambda conn_id: MagicMock(host=str(tmp_path)))

    for cable in test_cable_data:
        cable['project_name'] = project_name

    result = load_to_duckdb(test_cable_data, project_name)
    assert result == 0

    processed_data = boq_transformations_cables(project_name)

    assert processed_data['DC Ducts'][0]['total_length'] == pytest.approx(test_cable_data[6]['length'] + test_cable_data[7]['length'])
    assert processed_data['DC Ducts'][1]['total_length'] == pytest.approx(test_cable_data[8]['length'])
    assert len(processed_data['DC Ducts']) == 2

def test_boq_transformations_cables_DC_trenches(tmp_path, monkeypatch, project_name, test_cable_data):
    monkeypatch.setattr("common.database.BaseHook.get_connection", lambda conn_id: MagicMock(host=str(tmp_path)))

    for cable in test_cable_data:
        cable['project_name'] = project_name

    result = load_to_duckdb(test_cable_data, project_name)
    assert result == 0

    processed_data = boq_transformations_cables(project_name)

    assert processed_data['DC Trenches'][0]['total_length'] == pytest.approx(test_cable_data[12]['length'])
    assert processed_data['DC Trenches'][1]['total_length'] == pytest.approx(test_cable_data[9]['length'] + test_cable_data[10]['length'])
    assert processed_data['DC Trenches'][2]['total_length'] == pytest.approx(test_cable_data[11]['length'])
    assert len(processed_data['DC Trenches']) == 3

def test_boq_transformations_cables_longest_DC_cables(tmp_path, monkeypatch, project_name, test_cable_data):
    monkeypatch.setattr("common.database.BaseHook.get_connection", lambda conn_id: MagicMock(host=str(tmp_path)))

    for cable in test_cable_data:
        cable['project_name'] = project_name

    result = load_to_duckdb(test_cable_data, project_name)
    assert result == 0

    processed_data = boq_transformations_cables(project_name)

    assert processed_data['Longest DC Cables'][0]['length'] == pytest.approx(test_cable_data[5]['length'])
    assert processed_data['Longest DC Cables'][2]['length'] == pytest.approx(test_cable_data[3]['length'])
    assert len(processed_data['Longest DC Cables']) == 3

def test_boq_transformations_cables_qtd_DC_ducts(tmp_path, monkeypatch, project_name, test_cable_data):
    monkeypatch.setattr("common.database.BaseHook.get_connection", lambda conn_id: MagicMock(host=str(tmp_path)))

    for cable in test_cable_data:
        cable['project_name'] = project_name

    result = load_to_duckdb(test_cable_data, project_name)
    assert result == 0

    processed_data = boq_transformations_cables(project_name)

    count1 = 0
    count2 = 0

    for cable in test_cable_data:
        if cable['layer'] == 'EMF_bt_eletroduto_1S':
            count1 += 1
        elif cable['layer'] == 'EMF_bt_eletroduto_2S':
            count2 += 1

    assert processed_data['Qtd. DC Ducts'][0]['count'] == pytest.approx(count1)
    assert processed_data['Qtd. DC Ducts'][1]['count'] == pytest.approx(count2)
    assert len(processed_data['Qtd. DC Ducts']) == 2


def test_boq_transformations_crosings_AC(tmp_path, monkeypatch, project_name, test_cable_data):
    monkeypatch.setattr("common.database.BaseHook.get_connection", lambda conn_id: MagicMock(host=str(tmp_path)))

    for cable in test_cable_data:
        cable['project_name'] = project_name

    result = load_to_duckdb(test_cable_data, project_name)
    assert result == 0

    processed_data = boq_transformations_cables(project_name)
    print(processed_data)

    assert processed_data['AC Crossings'][0]['total_length'] == pytest.approx(test_cable_data[15]['length'])
    assert processed_data['AC Crossings'][1]['total_length'] == pytest.approx(test_cable_data[13]['length'] + test_cable_data[14]['length'])
    assert len(processed_data['AC Crossings']) == 2


