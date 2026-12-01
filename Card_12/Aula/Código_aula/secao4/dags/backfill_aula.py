# o curso usa o airflow antigo (1.10), então tive que mudar a estrutura do arquivo pro 3.4.0, mantendo a mesma ideia da aula
# BashOperator agora vem de airflow.providers.standard.operators.bash
# schedule_interval virou schedule, e usei o CronDataIntervalTimetable pra manter o comportamento da aula
# mudei a start_date de 2019 pra uma data recente, senão com catchup=True ia criar umas 2.900 execuções
from airflow.sdk import DAG
from airflow.providers.standard.operators.bash import BashOperator
from airflow.timetables.interval import CronDataIntervalTimetable

from datetime import datetime, timedelta

default_args = {
    'start_date': datetime(2026, 11, 24), #antes era 2019, mudei pra uma data recente
    'owner': 'Airflow',
    'email': ['owner@test.com'], #o teste da aula 16 exige esse email em todos os dags
    'retries': 3, #o teste da aula 16 também exige retries
    'retry_delay': timedelta(minutes=5) #e o retry_delay (5 minutos)
}

with DAG(dag_id='backfill', schedule=CronDataIntervalTimetable("0 0 * * *", timezone="UTC"), default_args=default_args, catchup=False) as dag:

    # Task 1
    bash_task_1 = BashOperator(task_id='bash_task_1', bash_command="echo 'first task'")

    # Task 2
    bash_task_2 = BashOperator(task_id='bash_task_2', bash_command="echo 'second task'")

    bash_task_1 >> bash_task_2
