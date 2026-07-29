import os
from airflow.sdk import get_current_context, Variable
from dags.common.constants import get_workdir, get_input_folder, ODA_EXE


def convert_dwg_to_dxf(project_name):
    """ Converts the .dwg file to a .dxf file """
    import re
    import glob
    import shutil
    import subprocess

    WORKDIR = get_workdir()
    DWG_FOLDER = get_input_folder()

    context = get_current_context()
    run_id_safe = re.sub(r"[^A-Za-z0-9_.-]", "_", context["run_id"])

    temp_folder = os.path.join(DWG_FOLDER, "temp")
    output_folder = DWG_FOLDER

    dwg_filename = f"{project_name} - BOQ.dwg"
    dwg_file = os.path.join(output_folder, dwg_filename)

    if not os.path.exists(dwg_file):
        raise FileNotFoundError(f'DWG file not found: {dwg_file}')

    work_dir = os.path.join(WORKDIR, project_name, run_id_safe)

    in_dir = os.path.join(work_dir, "in")
    out_dir = os.path.join(work_dir, "out")
    os.makedirs(in_dir, exist_ok=True)
    os.makedirs(out_dir, exist_ok=True)

    staged_input = os.path.join(in_dir, dwg_filename)
    shutil.copy2(dwg_file, staged_input)

    resolved_oda_exe = ODA_EXE

    if not resolved_oda_exe:
        candidates = (
                glob.glob("/usr/bin/ODAFileConverter")
                + glob.glob("/opt/ODA/ODAFileConverter*/ODAFileConverter")
        )
        if not candidates:
            raise FileNotFoundError(
                "ODAFileConverter not found. Install the Linux .deb from "
                "https://www.opendesign.com/guestfiles/oda_file_converter, "
                "or set ODA_FILE_CONVERTER_PATH."
            )
        resolved_oda_exe = candidates[0]

    if shutil.which("xvfb-run") is None:
        raise EnvironmentError(
            "xvfb-run not found. Install it with `sudo apt-get install -y xvfb` "
            "so ODAFileConverter can run without a real display."
        )

    cmd = [
        "xvfb-run", "-a", "--server-args=-screen 0 1024x768x24",
        resolved_oda_exe,
        in_dir, out_dir,
        "ACAD2018", "DXF", "0", "1",
        dwg_filename,
    ]

    result = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
    if result.returncode != 0:
        raise RuntimeError(
            f"ODA File Converter failed (exit {result.returncode}).\n"
            f"stdout: {result.stdout}\nstderr: {result.stderr}"
        )

    converted = os.path.join(out_dir, f"{project_name} - BOQ.dxf")
    if not os.path.exists(converted):
        raise RuntimeError(
            f"Conversion produced no output file.\nstdout: {result.stdout}\nstderr: {result.stderr}"
        )

    dxf_file = os.path.join(work_dir, f"{project_name} - BOQ.dxf")
    shutil.move(converted, dxf_file)
    shutil.rmtree(in_dir, ignore_errors=True)
    shutil.rmtree(out_dir, ignore_errors=True)

    print("Data Loaded")
    return dxf_file

def extract_data_from_dxf(dxf_path):
    """ Extracts data from an .dxf file """
    import math
    import ezdxf
    from ezdxf.math import Vec3

    data = []
    doc = ezdxf.readfile(dxf_path)
    msp = doc.modelspace()

    for entity in msp:
        entity_data = {
            'type': entity.dxftype(),
            'layer': entity.dxf.layer,
            'handle': entity.dxf.handle
        }
        if entity.dxftype() == "LINE":
            entity_data['start_x'] = entity.dxf.start.x
            entity_data['start_y'] = entity.dxf.start.y
            entity_data['end_x'] = entity.dxf.end.x
            entity_data['end_y'] = entity.dxf.end.y
            entity_data['length'] = round(math.sqrt((entity_data['end_x'] - entity_data['start_x']) ** 2 + (
                        entity_data['end_y'] - entity_data['start_y']) ** 2), 4)
        elif entity.dxftype() == "CIRCLE":
            entity_data['center_x'] = entity.dxf.center.x
            entity_data['center_y'] = entity.dxf.center.y
            entity_data['radius'] = entity.dxf.radius
        elif entity.dxftype() == "ELLIPSE":
            entity_data['center_x'] = entity.dxf.center.x
            entity_data['center_y'] = entity.dxf.center.y
            entity_data['major_radius'] = entity.dxf.major_axis.magnitude
        elif entity.dxftype() == "LWPOLYLINE":
            length = 0.0
            points = list(entity.get_points())
            entity_data['start_x'] = points[0][0]
            entity_data['start_y'] = points[0][1]
            entity_data['end_x'] = points[-1][0]
            entity_data['end_y'] = points[-1][1]

            for i in range(len(points)):
                x1, y1, sw1, ew1, bulge1 = points[i]

                if i == len(points) - 1:
                    if not entity.closed:
                        break
                    x2, y2, sw2, ew2, bulge2 = points[0]

                else:
                    x2, y2, sw2, ew2, bulge2 = points[i + 1]

                start = Vec3(x1, y1)
                end = Vec3(x2, y2)

                if bulge1 != 0:
                    chord_length = (end - start).magnitude
                    angle = 4 * math.atan(abs(bulge1))
                    radius = abs(chord_length / (2 * math.sin(angle / 2)))
                    arc_length = radius * angle
                    length += arc_length
                else:
                    length += (end - start).magnitude

            entity_data['length'] = length
        elif entity.dxftype() == "INSERT":
            entity_data['name'] = entity.dxf.name
            entity_data['X'] = entity.dxf.insert.x
            entity_data['Y'] = entity.dxf.insert.y
            entity_data['rotation'] = entity.dxf.rotation
            entity_data['color'] = entity.dxf.color
            for attrib in entity.attribs:
                entity_data[f'{attrib.dxf.tag}'] = attrib.dxf.text

        data.append(entity_data)

    os.remove(dxf_path)

    return data