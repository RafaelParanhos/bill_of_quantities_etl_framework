import pandas as pd
import json
from transformations.excel import load_to_excel
import pytest
from datetime import datetime
from unittest.mock import MagicMock
import os

@pytest.fixture
def number_of_structures():
    return [{'Number of Structures': 1}]

@pytest.fixture
def cable_data():
    return {
        'AC Cables': [
            {'layer': 'EMF_bt_vala_btca_1xC', 'total_length': 10.1},
            {'layer': 'EMF_bt_vala_btca_2xC', 'total_length': 10.0}
        ],
        'DC Cables': [
            {'layer': 'EMF_cabo_solar_negativo', 'total_length': 30.1},
            {'layer': 'EMF_cabo_solar_positivo', 'total_length': 20.0}
        ],
        'DC Ducts': [
            {'layer': 'EMF_bt_eletroduto_1S', 'total_length': 50.1},
            {'layer': 'EMF_bt_eletroduto_2S', 'total_length': 30.0}
        ],
        'DC Trenches': [
            {'layer': 'EMF_vala_CC_1C', 'total_length': 70.1},
            {'layer': 'EMF_vala_CC_2C', 'total_length': 40.0}
        ],
        'Longest DC Cables': [
            {'layer': 'EMF_cabo_solar_positivo', 'start_x': 16.0, 'start_y': 17.0, 'end_x': 18.0, 'end_y': 19.0, 'length': 20.0},
            {'layer': 'EMF_cabo_solar_negativo', 'start_x': 11.1, 'start_y': 12.1, 'end_x': 13.1, 'end_y': 14.1, 'length': 15.1},
            {'layer': 'EMF_cabo_solar_negativo', 'start_x': 11.0, 'start_y': 12.0, 'end_x': 13.0, 'end_y': 14.0, 'length': 15.0}
        ],
        'Qtd. DC Ducts': [
            {'layer': 'EMF_bt_eletroduto_1S', 'count': 2},
            {'layer': 'EMF_bt_eletroduto_2S', 'count': 1}
        ],
        'AC Crossings': [
            {'layer': 'EMF_bt_watercourse_ductbank_01xC', 'start_x': 21.0, 'start_y': 22.0, 'end_x': 23.0, 'end_y': 24.0, 'length': 25.0},
            {'layer': 'EMF_bt_watercourse_ductbank_01xC', 'start_x': 26.0, 'start_y': 27.0, 'end_x': 28.0, 'end_y': 29.0, 'length': 30.0},
            {'layer': 'EMF_bt_access_ductbank_04xC', 'start_x': 31.0, 'start_y': 32.0, 'end_x': 33.0, 'end_y': 34.0, 'length': 35.0}
        ]
    }


def test_load_to_excel(tmp_path, monkeypatch, project_name, number_of_structures, cable_data, assert_row_matches):
    workdir = tmp_path / "workdir"
    dest_folder = tmp_path / "dest_folder"

    monkeypatch.setattr("transformations.excel.get_workdir", lambda: str(workdir))
    monkeypatch.setattr("transformations.excel.get_main_dest_folder", lambda: str(dest_folder))
    monkeypatch.setattr("transformations.excel.get_current_context", lambda: {"dag_run": MagicMock(conf={})})

    load_to_excel(number_of_structures, cable_data, project_name)

    date = datetime.now().strftime("%d.%m.%Y")
    filename = f"{project_name} - BOQ - {date}.xlsx"

    test_xlsx_path = os.path.join(dest_folder, project_name, filename)

    AC_cables = pd.read_excel(test_xlsx_path, sheet_name="AC Cables (m)").to_dict(orient="records")
    DC_cables = pd.read_excel(test_xlsx_path, sheet_name="DC Cables (m)").to_dict(orient="records")
    longest_DC_cables = pd.read_excel(test_xlsx_path, sheet_name="Longest DC Cables (m)").to_dict(orient="records")
    DC_ducts = pd.read_excel(test_xlsx_path, sheet_name="DC Ducts (m)").to_dict(orient="records")
    DC_ducts_count = pd.read_excel(test_xlsx_path, sheet_name="DC Ducts (un.)").to_dict(orient="records")
    DC_trenches = pd.read_excel(test_xlsx_path, sheet_name="DC Trenches (m)").to_dict(orient="records")
    number_of_structures_dict = pd.read_excel(test_xlsx_path, sheet_name="Number of Structures").to_dict(orient="records")
    AC_crossings = pd.read_excel(test_xlsx_path, sheet_name="AC Crossings (m)").to_dict(orient="records")

    for i in range(len(cable_data['AC Cables'])):
        assert_row_matches(cable_data['AC Cables'][i], AC_cables[i])
    assert len(AC_cables) == 2

    for i in range(len(cable_data['DC Cables'])):
        assert_row_matches(cable_data['DC Cables'][i], DC_cables[i])
    assert len(DC_cables) == 2

    for i in range(len(cable_data['Longest DC Cables'])):
        assert_row_matches(cable_data['Longest DC Cables'][i], longest_DC_cables[i])
    assert len(longest_DC_cables) == 3

    for i in range(len(cable_data['DC Ducts'])):
        assert_row_matches(cable_data['DC Ducts'][i], DC_ducts[i])
    assert len(DC_ducts) == 2

    for i in range(len(cable_data['Qtd. DC Ducts'])):
        assert_row_matches(cable_data['Qtd. DC Ducts'][i], DC_ducts_count[i])
    assert len(DC_ducts_count) == 2

    for i in range(len(cable_data['DC Trenches'])):
        assert_row_matches(cable_data['DC Trenches'][i], DC_trenches[i])
    assert len(DC_trenches) == 2

    assert_row_matches(number_of_structures[0], number_of_structures_dict[0])

    for i in range(len(cable_data['AC Crossings'])):
        assert_row_matches(cable_data['AC Crossings'][i], DC_trenches[i])
    assert len(DC_trenches) == 2


def test_load_to_excel_manifest(tmp_path, monkeypatch, project_name, number_of_structures, cable_data):
    workdir = tmp_path / "workdir"
    dest_folder = tmp_path / "dest_folder"
    manifest_path = tmp_path / "manifest.json"

    filename = str(project_name) + " - BOQ.dwg"

    monkeypatch.setattr("transformations.excel.get_workdir", lambda: str(workdir))
    monkeypatch.setattr("transformations.excel.get_main_dest_folder", lambda: str(dest_folder))
    monkeypatch.setattr("transformations.excel.get_current_context", lambda: {"dag_run": MagicMock(conf={"filename": filename})})
    monkeypatch.setattr("transformations.excel.get_manifest_path", lambda: str(manifest_path))

    load_to_excel(number_of_structures, cable_data, project_name)

    with open(manifest_path) as f:
        seen = json.load(f)

    assert filename in seen

