# o curso usa o airflow antigo (1.10), então tive que mudar a estrutura do arquivo pro 3.4.0, mantendo a mesma ideia da aula
# DummyOperator virou EmptyOperator (agora vem de airflow.providers.standard.operators.empty)
# schedule_interval virou schedule, e usei o CronDataIntervalTimetable pra manter o comportamento da aula
# dag.get_run_dates e dag._schedule_interval não existem mais, então tirei essas linhas e adaptei os prints
# timezone.is_naive também não existe mais, troquei por tzinfo (um datetime é naive quando o tzinfo é None)
import pendulum
from airflow.sdk import DAG
from airflow.utils import timezone
from airflow.providers.standard.operators.empty import EmptyOperator
from airflow.timetables.interval import CronDataIntervalTimetable

from datetime import timedelta, datetime

local_tz = pendulum.timezone("Europe/Paris") #fuso local usado na aula

default_args = {
    'start_date': datetime(2019, 3, 29, 1), #sem fuso, então o Airflow considera UTC
    'owner': 'Airflow',
    'email': ['owner@test.com'], #o teste da aula 16 exige esse email em todos os dags
    'retries': 3, #o teste da aula 16 também exige retries
    'retry_delay': timedelta(minutes=5) #e o retry_delay (5 minutos)
}
# aula 7 (DAG com fuso): troque a linha da start_date por
# 'start_date': datetime(2019, 3, 29, 1, tzinfo=local_tz),
# e o timezone do timetable de "UTC" para local_tz

with DAG(dag_id='tz_dag', schedule=CronDataIntervalTimetable("0 1 * * *", timezone="UTC"), default_args=default_args) as dag:
    dummy_task = EmptyOperator(task_id='dummy_task')

    # Descomente para usar o DAG, comente quando não estiver usando
    """print('datetime from Python is Naive: {0}'.format(datetime(2019, 9, 19).tzinfo is None))
    print('datetime from Airflow is Aware: {0}'.format(timezone.datetime(2019, 9, 19).tzinfo is not None))
    print('[DAG:tz_dag] timezone: {0} - start_date: {1} - schedule: {2}'.format(
        dag.timezone,
        dag.default_args['start_date'],
        dag.timetable.summary
        ))"""
