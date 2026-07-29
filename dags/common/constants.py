from airflow.sdk import Variable
import os

def get_workdir():
    return Variable.get("BOQ_WORKDIR")
def get_dwg_folder():
    return Variable.get("BOQ_INPUT_FOLDER")
def get_main_dest_folder():
    return Variable.get("BOQ_OUTPUT_FOLDER")
def get_manifest_path():
    return os.path.expanduser(Variable.get("WATCHER_MANIFEST"))
def get_input_folder():
    return Variable.get("BOQ_INPUT_FOLDER")

ODA_EXE = os.environ.get("ODA_FILE_CONVERTER_PATH")
