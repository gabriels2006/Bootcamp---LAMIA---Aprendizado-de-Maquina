# o curso usa o airflow antigo (1.10), então tive que mudar a estrutura do arquivo pro 3.4.0, mantendo a mesma ideia da aula
# BashOperator agora vem de airflow.providers.standard.operators.bash (antes era airflow.operators)
# schedule_interval virou schedule, e usei o CronDataIntervalTimetable pra manter o comportamento da aula
# mudei a start_date de 2019 pra uma data recente, senão com catchup=True ia criar milhares de execuções
# os parâmetros de email (email, email_on_failure) ainda funcionam, mas o airflow avisa que estão ultrapassados (o novo é o SmtpNotifier)
from airflow.sdk import DAG
from airflow.providers.standard.operators.bash import BashOperator
from airflow.timetables.interval import CronDataIntervalTimetable

from datetime import datetime, timedelta

# callbacks do dag: rodam quando a execução inteira dá certo ou falha
def on_success_dag(context):
    print("on_success_dag")
    print(context) #o context traz todas as informações da execução

def on_failure_dag(context):
    print("on_failure_dag")
    print(context)

# callbacks da task: rodam quando a tarefa dá certo ou falha (aqui entram no default_args, como o exercício da aula)
def on_success_task(context):
    print("on_success_task")
    print(context)

def on_failure_task(context):
    print("on_failure_task")
    print(context)

default_args = {
    'start_date': datetime(2026, 11, 27), #antes era 2019, mudei pra uma data recente
    'owner': 'Airflow',
    'retries': 3, #tenta mais 3 vezes se a tarefa falhar
    'retry_delay': timedelta(seconds=60), #espera 60 segundos entre cada tentativa
    'email': ['owner@test.com'], #na aula ele fala "emails", mas o nome certo do parâmetro é email
    'email_on_failure': True, #só avisa por email quando falha (o email_on_retry fica de fora)
    'on_failure_callback': on_failure_task,
    'on_success_callback': on_success_task,
    'execution_timeout': timedelta(seconds=60) #tempo máximo de cada tarefa (o professor diz que o melhor é colocar direto na tarefa)
}

with DAG(dag_id='alert_dag', schedule=CronDataIntervalTimetable("0 0 * * *", timezone="UTC"), default_args=default_args, catchup=True,
         dagrun_timeout=timedelta(seconds=75), #tempo máximo da execução inteira: ele testou 75 s (passa) e 25 s (falha)
         on_success_callback=on_success_dag,
         on_failure_callback=on_failure_dag) as dag:

    # Task 1
    t1 = BashOperator(task_id='t1', bash_command="exit 1") #exit 1 faz o airflow achar que a tarefa falhou, pra testar o retry

    # Task 2
    t2 = BashOperator(task_id='t2', bash_command="echo 'second task'")

    t1 >> t2
