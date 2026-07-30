from dags.extractors.dxf_extractor import convert_dwg_to_dxf, extract_data_from_dxf
from unittest.mock import MagicMock
import subprocess
from pathlib import Path
import os
import pytest
import math


def test_convert_dwg_to_dxf(tmp_path, monkeypatch, project_name):
    dwg_folder = tmp_path / 'input'
    dwg_folder.mkdir()
    (dwg_folder / f"{project_name} - BOQ.dwg").write_bytes(b"not a real dwg, doesn't matter")

    workdir = tmp_path / 'work'

    monkeypatch.setattr("dags.extractors.dxf_extractor.get_current_context", lambda: {"run_id": "test_run"})
    monkeypatch.setattr("dags.extractors.dxf_extractor.get_input_folder", lambda: str(dwg_folder))
    monkeypatch.setattr("dags.extractors.dxf_extractor.get_workdir", lambda: str(workdir))
    monkeypatch.setattr("dags.extractors.dxf_extractor.ODA_EXE", "/fake/oda/path")
    monkeypatch.setattr("shutil.which", lambda name: "/usr/bin/xvfb-run")

    def fake_subprocess_run(cmd, **kwargs):
        out_dir = os.path.join(str(workdir), project_name, "test_run", 'out')
        (Path(out_dir) / f"{project_name} - BOQ.dxf").write_bytes(b"fake dxf output")
        return MagicMock(returncode=0, stdout="", stderr="")

    monkeypatch.setattr("subprocess.run", fake_subprocess_run)

    result = convert_dwg_to_dxf(project_name)
    assert os.path.exists(result)
    assert result.endswith(f"{project_name} - BOQ.dxf")


def test_convert_dwg_to_dxf_no_file(tmp_path, monkeypatch, project_name):
    dwg_folder = tmp_path / 'input'

    workdir = tmp_path / 'work'

    monkeypatch.setattr("dags.extractors.dxf_extractor.get_current_context", lambda: {"run_id": "test_run"})
    monkeypatch.setattr("dags.extractors.dxf_extractor.get_input_folder", lambda: str(dwg_folder))
    monkeypatch.setattr("dags.extractors.dxf_extractor.get_workdir", lambda: str(workdir))
    monkeypatch.setattr("dags.extractors.dxf_extractor.ODA_EXE", "/fake/oda/path")

    with pytest.raises(FileNotFoundError, match='DWG file not found'):
        convert_dwg_to_dxf(project_name)


def test_convert_dwg_to_dxf_ODA_fail(tmp_path, monkeypatch, project_name):
    dwg_folder = tmp_path / 'input'
    dwg_folder.mkdir()
    (dwg_folder / f"{project_name} - BOQ.dwg").write_bytes(b"not a real dwg, doesn't matter")

    workdir = tmp_path / 'work'

    monkeypatch.setattr("dags.extractors.dxf_extractor.get_current_context", lambda: {"run_id": "test_run"})
    monkeypatch.setattr("dags.extractors.dxf_extractor.get_input_folder", lambda: str(dwg_folder))
    monkeypatch.setattr("dags.extractors.dxf_extractor.get_workdir", lambda: str(workdir))
    monkeypatch.setattr("dags.extractors.dxf_extractor.ODA_EXE", "/fake/oda/path")
    monkeypatch.setattr("shutil.which", lambda name: "/usr/bin/xvfb-run")

    monkeypatch.setattr("subprocess.run", lambda *args, **kwargs: MagicMock(returncode=1, stdout="", stderr=""))

    with pytest.raises(RuntimeError, match='ODA File Converter failed'):
        convert_dwg_to_dxf(project_name)

def test_convert_dwg_to_dxf_no_dxf_file(tmp_path, monkeypatch, project_name):
    dwg_folder = tmp_path / 'input'
    dwg_folder.mkdir()
    (dwg_folder / f"{project_name} - BOQ.dwg").write_bytes(b"not a real dwg, doesn't matter")

    workdir = tmp_path / 'work'

    monkeypatch.setattr("dags.extractors.dxf_extractor.get_current_context", lambda: {"run_id": "test_run"})
    monkeypatch.setattr("dags.extractors.dxf_extractor.get_input_folder", lambda: str(dwg_folder))
    monkeypatch.setattr("dags.extractors.dxf_extractor.get_workdir", lambda: str(workdir))
    monkeypatch.setattr("shutil.which", lambda name: "/usr/bin/xvfb-run")
    monkeypatch.setattr("dags.extractors.dxf_extractor.ODA_EXE", "/fake/oda/path")

    monkeypatch.setattr("subprocess.run", lambda *args, **kwargs: MagicMock(returncode=0, stdout="", stderr=""))

    with pytest.raises(RuntimeError, match='Conversion produced no output file.'):
        convert_dwg_to_dxf(project_name)

def test_extract_data_from_dxf(tmp_path, monkeypatch):
    test_dxf_path = tmp_path / 'input'
    test_dxf_path.write_bytes(b"fake content")

    entity1 = MagicMock()
    entity2 = MagicMock()
    test_doc = MagicMock()

    entity1.dxf.handle = 'test_handle1'
    entity2.dxf.handle = 'test_handle2'
    entity1.dxftype.return_value = 'LINE'
    entity2.dxftype.return_value = 'CIRCLE'
    entity1.dxf.layer = 'test_layer1'
    entity2.dxf.layer = 'test_layer2'

    test_modelspace = [entity1, entity2]
    test_doc.modelspace.return_value = test_modelspace

    monkeypatch.setattr("ezdxf.readfile", lambda filename: test_doc)

    data = extract_data_from_dxf(test_dxf_path)
    assert len(data) == 2

def test_extract_data_from_dxf_lines(tmp_path, monkeypatch, assert_row_matches):
    test_dxf_path = tmp_path / 'input'
    test_dxf_path.write_bytes(b"fake content")

    entity1 = MagicMock()
    test_doc = MagicMock()

    entity1_dict = {
        'handle': 'test_handle1',
        'type': 'LINE',
        'layer': 'test_layer1',
        'start_x': 1,
        'start_y': 2,
        'end_x': 3,
        'end_y': 4,
        'length': math.sqrt(8)
    }

    entity1.dxf.handle = entity1_dict['handle']
    entity1.dxftype.return_value = entity1_dict['type']
    entity1.dxf.layer = entity1_dict['layer']
    entity1.dxf.start.x = entity1_dict['start_x']
    entity1.dxf.start.y = entity1_dict['start_y']
    entity1.dxf.end.x = entity1_dict['end_x']
    entity1.dxf.end.y = entity1_dict['end_y']

    test_modelspace = [entity1]
    test_doc.modelspace.return_value = test_modelspace

    monkeypatch.setattr("ezdxf.readfile", lambda filename: test_doc)

    data = extract_data_from_dxf(test_dxf_path)

    assert_row_matches(entity1_dict, data[0])
    assert len(data) == 1

def test_extract_data_from_dxf_circles(tmp_path, monkeypatch, assert_row_matches):
        test_dxf_path = tmp_path / 'input'
        test_dxf_path.write_bytes(b"fake content")

        entity1 = MagicMock()
        test_doc = MagicMock()

        entity1_dict = {
            'handle': 'test_handle1',
            'type': 'CIRCLE',
            'layer': 'test_layer1',
            'center_x': 1,
            'center_y': 2,
            'radius': 3,
        }

        entity1.dxf.handle = entity1_dict['handle']
        entity1.dxftype.return_value = entity1_dict['type']
        entity1.dxf.layer = entity1_dict['layer']
        entity1.dxf.center.x = entity1_dict['center_x']
        entity1.dxf.center.y = entity1_dict['center_y']
        entity1.dxf.radius = entity1_dict['radius']

        test_modelspace = [entity1]
        test_doc.modelspace.return_value = test_modelspace

        monkeypatch.setattr("ezdxf.readfile", lambda filename: test_doc)

        data = extract_data_from_dxf(test_dxf_path)

        assert_row_matches(entity1_dict, data[0])
        assert len(data) == 1


def test_extract_data_from_dxf_ellipses(tmp_path, monkeypatch, assert_row_matches):
    test_dxf_path = tmp_path / 'input'
    test_dxf_path.write_bytes(b"fake content")

    entity1 = MagicMock()
    test_doc = MagicMock()

    entity1_dict = {
        'handle': 'test_handle1',
        'type': 'ELLIPSE',
        'layer': 'test_layer1',
        'center_x': 1,
        'center_y': 2,
        'major_radius': 3,
    }

    entity1.dxf.handle = entity1_dict['handle']
    entity1.dxftype.return_value = entity1_dict['type']
    entity1.dxf.layer = entity1_dict['layer']
    entity1.dxf.center.x = entity1_dict['center_x']
    entity1.dxf.center.y = entity1_dict['center_y']
    entity1.dxf.major_axis.magnitude = entity1_dict['major_radius']

    test_modelspace = [entity1]
    test_doc.modelspace.return_value = test_modelspace

    monkeypatch.setattr("ezdxf.readfile", lambda filename: test_doc)

    data = extract_data_from_dxf(test_dxf_path)

    assert_row_matches(entity1_dict, data[0])
    assert len(data) == 1

def test_extract_data_from_dxf_inserts(tmp_path, monkeypatch, assert_row_matches):
    test_dxf_path = tmp_path / 'input'
    test_dxf_path.write_bytes(b"fake content")

    entity1 = MagicMock()
    test_doc = MagicMock()

    attrib1 = MagicMock()
    attrib2 = MagicMock()

    entity1_dict = {
        'handle': 'test_handle1',
        'type': 'INSERT',
        'layer': 'test_layer1',
        'name': 'test_name1',
        'X': 1,
        'Y': 2,
        'rotation': 3,
        'color': 'test_color1',
        'attribute1': 'test_attribute1',
        'attribute2': 'test_attribute2'
    }

    attrib1.dxf.tag =  'attribute1'
    attrib1.dxf.text = entity1_dict['attribute1']

    attrib2.dxf.tag =  'attribute2'
    attrib2.dxf.text = entity1_dict['attribute2']

    entity1.dxf.handle = entity1_dict['handle']
    entity1.dxftype.return_value = entity1_dict['type']
    entity1.dxf.layer = entity1_dict['layer']
    entity1.dxf.insert.x = entity1_dict['X']
    entity1.dxf.insert.y = entity1_dict['Y']
    entity1.dxf.name = entity1_dict['name']
    entity1.dxf.rotation = entity1_dict['rotation']
    entity1.dxf.color = entity1_dict['color']

    entity1.attribs = [attrib1, attrib2]

    test_modelspace = [entity1]
    test_doc.modelspace.return_value = test_modelspace

    monkeypatch.setattr("ezdxf.readfile", lambda filename: test_doc)

    data = extract_data_from_dxf(test_dxf_path)

    assert_row_matches(entity1_dict, data[0])
    assert len(data) == 1

def test_extract_data_from_dxf_pwlines_without_bulge_opened(tmp_path, monkeypatch, assert_row_matches):
    test_dxf_path = tmp_path / 'input'
    test_dxf_path.write_bytes(b"fake content")

    entity1 = MagicMock()
    test_doc = MagicMock()

    entity1_dict = {
        'handle': 'test_handle1',
        'type': 'LWPOLYLINE',
        'layer': 'test_layer1',
        'start_x': 0,
        'start_y': 0,
        'end_x': 1,
        'end_y': 1,
        'length': 2
    }

    start_width = 0 # Is not used in any calculation, but since it needs a value, set as 0
    end_width = 0 # Is not used in any calculation, but since it needs a value, set as 0
    bulge = 0
    test_points = [
        [entity1_dict['start_x'], entity1_dict['start_y'], start_width, end_width, bulge],
        [0, 1, start_width, end_width, bulge],
        [entity1_dict['end_x'], entity1_dict['end_y'], start_width, end_width, bulge]
    ]

    entity1.get_points.return_value = test_points
    entity1.dxf.handle = entity1_dict['handle']
    entity1.dxftype.return_value = entity1_dict['type']
    entity1.dxf.layer = entity1_dict['layer']
    entity1.closed = False

    test_modelspace = [entity1]
    test_doc.modelspace.return_value = test_modelspace

    monkeypatch.setattr("ezdxf.readfile", lambda filename: test_doc)

    data = extract_data_from_dxf(test_dxf_path)

    assert_row_matches(entity1_dict, data[0])
    assert len(data) == 1

def test_extract_data_from_dxf_pwlines_without_bulge_closed(tmp_path, monkeypatch, assert_row_matches):
    test_dxf_path = tmp_path / 'input'
    test_dxf_path.write_bytes(b"fake content")

    entity1 = MagicMock()
    test_doc = MagicMock()

    entity1_dict = {
        'handle': 'test_handle1',
        'type': 'LWPOLYLINE',
        'layer': 'test_layer1',
        'start_x': 0,
        'start_y': 0,
        'end_x': 1,
        'end_y': 0,
        'length': 4
    }

    start_width = 0 # Is not used in any calculation, but since it needs a value, set as 0
    end_width = 0 # Is not used in any calculation, but since it needs a value, set as 0
    bulge = 0
    test_points = [
        [entity1_dict['start_x'], entity1_dict['start_y'], start_width, end_width, bulge],
        [0, 1, start_width, end_width, bulge],
        [1, 1, start_width, end_width, bulge],
        [1, 0, start_width, end_width, bulge],
    ]

    entity1.get_points.return_value = test_points
    entity1.dxf.handle = entity1_dict['handle']
    entity1.dxftype.return_value = entity1_dict['type']
    entity1.dxf.layer = entity1_dict['layer']
    entity1.closed = True

    test_modelspace = [entity1]
    test_doc.modelspace.return_value = test_modelspace

    monkeypatch.setattr("ezdxf.readfile", lambda filename: test_doc)

    data = extract_data_from_dxf(test_dxf_path)

    assert_row_matches(entity1_dict, data[0])
    assert len(data) == 1

def test_extract_data_from_dxf_pwlines_with_bulge(tmp_path, monkeypatch, assert_row_matches):
    test_dxf_path = tmp_path / 'input'
    test_dxf_path.write_bytes(b"fake content")

    entity1 = MagicMock()
    test_doc = MagicMock()

    entity1_dict = {
        'handle': 'test_handle1',
        'type': 'LWPOLYLINE',
        'layer': 'test_layer1',
        'start_x': 0,
        'start_y': 0,
        'end_x': 1,
        'end_y': 1,
        'length': 1 + math.pi * 0.5
    }

    start_width = 0 # Is not used in any calculation, but since it needs a value, set as 0
    end_width = 0 # Is not used in any calculation, but since it needs a value, set as 0
    bulge = 0
    test_points = [
        [entity1_dict['start_x'], entity1_dict['start_y'], start_width, end_width, 1],
        [0, 1, start_width, end_width, bulge],
        [entity1_dict['end_x'], entity1_dict['end_y'], start_width, end_width, bulge]
    ]

    entity1.get_points.return_value = test_points
    entity1.dxf.handle = entity1_dict['handle']
    entity1.dxftype.return_value = entity1_dict['type']
    entity1.dxf.layer = entity1_dict['layer']
    entity1.closed = False

    test_modelspace = [entity1]
    test_doc.modelspace.return_value = test_modelspace

    monkeypatch.setattr("ezdxf.readfile", lambda filename: test_doc)

    data = extract_data_from_dxf(test_dxf_path)

    assert_row_matches(entity1_dict, data[0])
    assert len(data) == 1
