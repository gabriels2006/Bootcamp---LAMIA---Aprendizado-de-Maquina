# o curso usa o airflow antigo (1.10), então tive que mudar a estrutura do arquivo pro 3.4.0, mantendo a mesma ideia da aula
# PythonOperator agora vem de airflow.providers.standard.operators.python
# as três funções foram pro functions/helpers_aula.py (aula 11) e o dag importa de lá
# schedule_interval virou schedule, e usei o CronDataIntervalTimetable pra manter o comportamento da aula
from airflow.sdk import DAG
from airflow.providers.standard.operators.python import PythonOperator
from airflow.timetables.interval import CronDataIntervalTimetable

from datetime import datetime, timedelta

from functions.helpers_aula import first_task, second_task, third_task #as funções agora ficam em functions/helpers_aula.py

default_args = {
    'start_date': datetime(2026, 11, 24), #antes era 2019, mudei pra uma data recente
    'owner': 'Airflow',
    'email': ['owner@test.com'], #o teste da aula 16 exige esse email em todos os dags
    'retries': 3, #o teste da aula 16 também exige retries
    'retry_delay': timedelta(minutes=5) #e o retry_delay (5 minutos)
}

with DAG(dag_id='packaged_dag', schedule=CronDataIntervalTimetable("0 0 * * *", timezone="UTC"), default_args=default_args) as dag:

    # Task 1
    python_task_1 = PythonOperator(task_id='python_task_1', python_callable=first_task)

    # Task 2
    python_task_2 = PythonOperator(task_id='python_task_2', python_callable=second_task)

    # Task 3
    python_task_3 = PythonOperator(task_id='python_task_3', python_callable=third_task)

    python_task_1 >> python_task_2 >> python_task_3
