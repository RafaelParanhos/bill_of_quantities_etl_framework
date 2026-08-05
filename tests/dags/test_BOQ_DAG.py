import pytest

from airflow.providers.standard.operators.hitl import ApprovalOperator

@pytest.fixture()
def main_dag(dagbag):
    main_dag = dagbag.get_dag(dag_id="BOQ_DAG")
    return main_dag


def test_main_dag_loaded(dagbag, main_dag):
    assert dagbag.import_errors == {}
    assert main_dag is not None
    assert len(main_dag.tasks) == 8

def test_main_dag_task_ids(dagbag, main_dag):
    task_ids = {"wait_for_input",
                "process_user_input",
                "converting_dwg_to_dxf",
                "extracting_data_from_dxf",
                "loading_to_duckdb",
                "transforming_structure_data",
                "transforming_cable_data",
                "loading_to_excel"}
    assert set(main_dag.task_ids) == task_ids


def test_main_dag_structure(dagbag, main_dag):
    data_loaded = main_dag.get_task(task_id="loading_to_duckdb")
    assert data_loaded is not None
    assert set(data_loaded.downstream_task_ids) == {"transforming_structure_data", "transforming_cable_data"}

    final = main_dag.get_task(task_id="loading_to_excel")
    assert final is not None
    assert set(final.upstream_task_ids) == {"transforming_structure_data", "transforming_cable_data", 'process_user_input'}

    assert main_dag.schedule is None

    assert isinstance(main_dag.get_task(task_id="wait_for_input"), ApprovalOperator)

    assert main_dag.max_active_runs == 1