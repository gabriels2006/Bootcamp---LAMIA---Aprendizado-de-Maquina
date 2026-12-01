# O curso usa a versão antiga do Airflow (1.10), por isso toda a estrutura do arquivo foi alterada, novamente
# Atualizei agora para o Airflow 3.4.0, mantendo a mesma ideia da aula (start_date + schedule_interval).
# - DummyOperator virou EmptyOperator
# - schedule_interval virou schedule, usando o timetable de intervalo (CronDataIntervalTimetable) para manter o comportamento da aula
# - os prints do final foram removidos, porque usavam funções que não existem mais (dag.get_run_dates e dag._schedule_interval)
from airflow.sdk import DAG
from airflow.providers.standard.operators.empty import EmptyOperator
from airflow.timetables.interval import CronDataIntervalTimetable, DeltaDataIntervalTimetable

from datetime import datetime, timedelta

default_args = {
    'start_date': datetime(2019, 3, 29, 1), #data de inicio, em UTC
    'owner': 'Airflow',
    'email': ['owner@test.com'], #o teste da aula 16 exige esse email em todos os dags
    'retries': 3, #o teste da aula 16 também exige retries
    'retry_delay': timedelta(minutes=5) #e o retry_delay (5 minutos)
}

with DAG(dag_id='start_and_schedule_dag', schedule=CronDataIntervalTimetable("0 * * * *", timezone="UTC"), default_args=default_args) as dag: #cron: roda a cada hora

    # Task 1
    dummy_task_1 = EmptyOperator(task_id='dummy_task_1') #antes era DummyOperator

    # Task 2
    dummy_task_2 = EmptyOperator(task_id='dummy_task_2') #antes era DummyOperator

    dummy_task_1 >> dummy_task_2

# variante da aula: troca o cron por um timedelta de 1 hora (substitui o "with DAG" de cima, as tarefas ficam iguais)
# with DAG(dag_id='start_and_schedule_dag', schedule=DeltaDataIntervalTimetable(timedelta(hours=1)), default_args=default_args) as dag:
