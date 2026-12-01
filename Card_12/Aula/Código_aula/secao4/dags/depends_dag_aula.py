# o curso usa o airflow antigo (1.10), então tive que mudar a estrutura do arquivo pro 3.4.0, mantendo a mesma ideia da aula
# BashOperator e PythonOperator agora vêm de airflow.providers.standard.operators (antes era airflow.operators)
# schedule_interval virou schedule, e usei o CronDataIntervalTimetable pra manter o comportamento da aula
# tirei o DummyOperator do import porque não era usado
from airflow.sdk import DAG
from airflow.providers.standard.operators.bash import BashOperator
from airflow.providers.standard.operators.python import PythonOperator
from airflow.timetables.interval import CronDataIntervalTimetable

from datetime import datetime, timedelta

default_args = {
    'start_date': datetime(2026, 11, 24), #antes era 2019, mudei pra uma data recente
    'owner': 'Airflow',
    'email': ['owner@test.com'], #o teste da aula 16 exige esse email em todos os dags
    'retries': 3, #o teste da aula 16 também exige retries
    'retry_delay': timedelta(minutes=5) #e o retry_delay (5 minutos)
}

def second_task(**context):
    print('Hello from second_task')
    #no vídeo ele liga e desliga o raise na mão; aqui falha só no dia 27 para eu ver tudo de uma vez
    if context['logical_date'].strftime('%Y-%m-%d') == '2026-11-27':
        raise ValueError('This will turns the python task in failed state')

def third_task():
    print('Hello from third_task')
    #raise ValueError('This will turns the python task in failed state')

with DAG(dag_id='depends_task', schedule=CronDataIntervalTimetable("0 0 * * *", timezone="UTC"), default_args=default_args) as dag:

    # Task 1
    bash_task_1 = BashOperator(task_id='bash_task_1', bash_command="echo 'first task'")

    # Task 2
    python_task_2 = PythonOperator(task_id='python_task_2', python_callable=second_task, depends_on_past=True)
    
    # Task 3
    python_task_3 = PythonOperator(task_id='python_task_3', python_callable=third_task)

    bash_task_1 >> python_task_2 >> python_task_3
