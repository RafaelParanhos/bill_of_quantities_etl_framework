import pandas as pd
from datetime import datetime
from common.constants import get_workdir, get_main_dest_folder, get_manifest_path
import os
import json
from airflow.sdk import get_current_context, Variable

def load_to_excel(number_of_structures, processed_cable_data, project_name):
    """ Loads the cable dictionary and the number of structures into a single excel for external use. """
    import shutil
    import time

    WORKDIR = get_workdir()
    MAIN_DEST_FOLDER = get_main_dest_folder()

    ac_cables_group = pd.DataFrame(processed_cable_data['AC Cables'])
    dc_cables_group = pd.DataFrame(processed_cable_data['DC Cables'])
    longest_DC_cables = pd.DataFrame(processed_cable_data['Longest DC Cables'])
    dc_ducts_group = pd.DataFrame(processed_cable_data['DC Ducts'])
    dc_ducts_count = pd.DataFrame(processed_cable_data['Qtd. DC Ducts'])
    dc_trenches_group = pd.DataFrame(processed_cable_data['DC Trenches'])
    crossings_group = pd.DataFrame(processed_cable_data['AC Crossings'])

    date = datetime.now().strftime("%d.%m.%Y")
    filename = f"{project_name} - BOQ - {date}.xlsx"

    work_dir = os.path.join(WORKDIR, project_name)
    os.makedirs(work_dir, exist_ok=True)
    local_xlsx_path = os.path.join(work_dir, filename)

    with pd.ExcelWriter(local_xlsx_path) as writer:
        ac_cables_group.to_excel(writer, sheet_name='AC Cables (m)', index=False)
        crossings_group.to_excel(writer, sheet_name='AC Crossings (m)', index=False)
        dc_cables_group.to_excel(writer, sheet_name='DC Cables (m)', index=False)
        longest_DC_cables.to_excel(writer, sheet_name='Longest DC Cables (m)', index=False)
        dc_ducts_group.to_excel(writer, sheet_name='DC Ducts (m)', index=False)
        dc_ducts_count.to_excel(writer, sheet_name='DC Ducts (un.)', index=False)
        dc_trenches_group.to_excel(writer, sheet_name='DC Trenches (m)', index=False)
        pd.DataFrame(number_of_structures).to_excel(writer, sheet_name='Number of Structures', index=False)

    dest_folder = os.path.join(MAIN_DEST_FOLDER, project_name)
    os.makedirs(dest_folder, exist_ok=True)
    dest_xlsx_path = os.path.join(dest_folder, filename)
    shutil.copy2(local_xlsx_path, dest_xlsx_path)

    time.sleep(1)
    local_size = os.path.getsize(local_xlsx_path)
    if not os.path.exists(dest_xlsx_path) or os.path.getsize(dest_xlsx_path) != local_size:
        raise RuntimeError(
            f"Report vanished or was altered after copying to '{dest_xlsx_path}' — same "
            f"silent-deletion behavior seen earlier with the DXF conversion output on this "
            f"Windows path. The report is safe at: {local_xlsx_path}"
        )

    print(f"Report saved to {dest_xlsx_path}")

    # Only reached once the whole pipeline has succeeded - marking this file as processed.
    context = get_current_context()
    filename = context['dag_run'].conf.get("filename")
    if filename:
        manifest_path = get_manifest_path()
        seen = set()
        if os.path.exists(manifest_path):
            with open(manifest_path) as f:
                seen = set(json.load(f))
        seen.add(filename)
        with open(manifest_path, "w") as f:
            json.dump(sorted(seen), f)
        print(f"Marked {filename} as seen")