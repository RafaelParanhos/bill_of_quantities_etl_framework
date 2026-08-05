import pytest

@pytest.fixture()
def watcher_dag(dagbag):
    watcher_dag = dagbag.get_dag(dag_id="BOQ_Watcher_DAG")
    return watcher_dag

@pytest.fixture()
def main_dag(dagbag):
    main_dag = dagbag.get_dag(dag_id="BOQ_DAG")
    return main_dag


def test_watcher_dag_loaded(dagbag, watcher_dag):
    assert dagbag.import_errors == {}
    assert watcher_dag is not None
    assert len(watcher_dag.tasks) == 2

def test_id_on_trigger_dag(dagbag, watcher_dag, main_dag):
    trigger_task = watcher_dag.get_task(task_id="trigger_main_dag")
    assert main_dag is not None
    assert trigger_task.partial_kwargs['trigger_dag_id'] == main_dag.dag_id

def test_watcher_dag_task_ids(dagbag, watcher_dag):
    task_ids = {"find_new_files", "trigger_main_dag"}
    assert set(watcher_dag.task_ids) == task_ids

def test_watcher_dag_structure(dagbag, watcher_dag):
    find_task = watcher_dag.get_task(task_id="find_new_files")
    assert find_task is not None
    assert set(find_task.downstream_task_ids) == {"trigger_main_dag"}

    assert watcher_dag.max_active_runs == 1