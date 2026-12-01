# o curso usa o airflow antigo (1.10), então tive que mudar a estrutura do arquivo pro 3.4.0, mantendo a mesma ideia da aula
# DummyOperator virou EmptyOperator e o PythonOperator agora vem de airflow.providers.standard.operators.python
# schedule_interval virou schedule, e usei o CronDataIntervalTimetable pra manter o comportamento da aula
# mudei a start_date de 2019 pra uma data recente
from airflow.sdk import DAG
from airflow.providers.standard.operators.empty import EmptyOperator
from airflow.providers.standard.operators.python import PythonOperator
from airflow.timetables.interval import CronDataIntervalTimetable

from datetime import datetime, timedelta

default_args = {
    'start_date': datetime(2026, 11, 24), #antes era 2019, mudei pra uma data recente
    'email': ['owner@test.com'], #o teste da aula 16 exige esse email em todos os dags
    'retries': 3, #o teste da aula 16 também exige retries
    'retry_delay': timedelta(minutes=5) #e o retry_delay (5 minutos)
}

def process():
    return 'process'

with DAG(dag_id='tst_dag', schedule=CronDataIntervalTimetable("0 0 * * *", timezone="UTC"), default_args=default_args, catchup=False) as dag:

    task_1 = EmptyOperator(task_id='task_1')

    task_2 = PythonOperator(task_id='task_2', python_callable=process)

    # Tasks dynamically generated
    tasks = [EmptyOperator(task_id='task_{0}'.format(t)) for t in range(3, 6)]

    task_6 = EmptyOperator(task_id='task_6')

    task_1 >> task_2 >> tasks >> task_6
