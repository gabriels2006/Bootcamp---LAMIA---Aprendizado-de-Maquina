# cópia do backfill da aula 11 (DagBag), só mudei o dag_id; já está na versão do airflow 3.4.0
from airflow.sdk import DAG
from airflow.providers.standard.operators.bash import BashOperator
from airflow.timetables.interval import CronDataIntervalTimetable

from datetime import datetime, timedelta

default_args = {
    'start_date': datetime(2026, 11, 24), #antes era 2019, mudei para uma data recente
    'owner': 'Airflow'
}

with DAG(dag_id='project_a', schedule=CronDataIntervalTimetable("0 0 * * *", timezone="UTC"), default_args=default_args, catchup=False) as dag:

    # Task 1
    bash_task_1 = BashOperator(task_id='bash_task_1', bash_command="echo 'first task'")

    # Task 2
    bash_task_2 = BashOperator(task_id='bash_task_2', bash_command="echo 'second task'")

    bash_task_1 >> bash_task_2
