import pendulum
from datetime import datetime, timedelta
import os
from common.database import load_to_duckdb
from extractors.dxf_extractor import convert_dwg_to_dxf, extract_data_from_dxf
from transformations.cables import boq_transformations_cables
from transformations.structures import boq_transformations_structures
from transformations.excel import load_to_excel


from airflow.providers.standard.operators.hitl import ApprovalOperator, HITLOperator
from airflow.sdk import BaseNotifier, Context, dag, task, get_current_context, Variable



class LocalLogNotifier(BaseNotifier):
    """Simple notifier to demonstrate HITL notification without setup any connection."""

    template_fields = ("message",)

    def __init__(self, message: str) -> None:
        self.message = message

    def notify(self, context: Context) -> None:
        url = HITLOperator.generate_link_to_ui_from_context(
            context=context,
            base_url="http://localhost:28080",
        )
        self.log.info(self.message)
        self.log.info("Url to respond %s", url)

hitl_request_callback = LocalLogNotifier(
    message="""
[HITL]
Subject: {{ task.subject }}
Body: {{ task.body }}
Options: {{ task.options }}
Is Multiple Option: {{ task.multiple }}
Default Options: {{ task.defaults }}
Params: {{ task.params }}
"""
)
hitl_success_callback = LocalLogNotifier(
    message="{% set task_id = task.task_id -%}{{ ti.xcom_pull(task_ids=task_id) }}"
)
hitl_failure_callback = LocalLogNotifier(message="Request to response to '{{ task.subject }}' failed")

@dag(
    dag_id='BOQ_DAG',
    start_date=pendulum.datetime(2026, 7, 21),
    schedule=None,
    catchup=False,
    tags=['BOQ'],
    max_active_runs=1,
)
def bill_of_quantities():
    """ DAG for extracting BOQ data from .dwg file. """
    wait_for_input = ApprovalOperator(
        task_id="wait_for_input",
        subject="Please confirm the project name: (detected: {{ dag_run.conf.get('detected_project_name', 'none') }})",
        notifiers=[hitl_request_callback],
        on_success_callback=hitl_success_callback,
        on_failure_callback=hitl_failure_callback,
    )

    @task
    def process_user_input(hitl_output=None):
        """ Uses the project name detected by the watcher, once a human has approved it"""
        context = get_current_context()
        project_name = context['dag_run'].conf.get("detected_project_name")

        if not project_name:
            raise ValueError(
                "No detected_project_name in dag_run.conf. Trigger this DAG with "
                'conf={"detected_project_name": "..."} (either via the watcher, or '
                "manually through the Airflow UI's trigger-with-config option)."
            )

        print(f"Approved. Using project: {project_name}")

        return project_name


    @task
    def converting_dwg_to_dxf(project_name):
        return convert_dwg_to_dxf(project_name)

    @task
    def extracting_data_from_dxf(dxf_path):
        return extract_data_from_dxf(dxf_path)

    @task
    def loading_to_duckdb(data, project_name, rewrite=True):
        return load_to_duckdb(data, project_name, rewrite=rewrite)

    @task
    def transforming_structure_data(project_name):
        return boq_transformations_structures(project_name)

    @task
    def transforming_cable_data(project_name):
        return boq_transformations_cables(project_name)

    @task
    def loading_to_excel(number_of_structures, processed_cable_data, project_name):
        return load_to_excel(number_of_structures, processed_cable_data, project_name)

    # Create task instances with their dependencies
    project_name = process_user_input(wait_for_input.output)
    dxf_file = converting_dwg_to_dxf(project_name)
    dwg_data = extracting_data_from_dxf(dxf_file)
    data_loaded = loading_to_duckdb(dwg_data, project_name)

    # Set the chain
    wait_for_input >> project_name >> dxf_file >> dwg_data >> data_loaded

    # Create downstream tasks
    structures = transforming_structure_data(project_name)
    cables = transforming_cable_data(project_name)
    final = loading_to_excel(structures, cables, project_name)

    # Set dependencies
    data_loaded >> [structures, cables] >> final

BOQ_DAG = bill_of_quantities()