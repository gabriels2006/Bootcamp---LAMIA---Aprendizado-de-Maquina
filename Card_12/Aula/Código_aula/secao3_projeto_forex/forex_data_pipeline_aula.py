from airflow.sdk import DAG
from airflow.providers.http.sensors.http import HttpSensor
from datetime import datetime, timedelta
from airflow.providers.standard.sensors.filesystem import FileSensor
from airflow.providers.standard.operators.python import PythonOperator
from datetime import datetime, timedelta
from airflow.providers.standard.operators.bash import BashOperator
from airflow.providers.apache.hive.operators.hive import HiveOperator
from airflow.providers.apache.spark.operators.spark_submit import SparkSubmitOperator
from airflow.providers.smtp.operators.smtp import EmailOperator
from airflow.providers.slack.operators.slack import SlackAPIPostOperator

import csv
import requests
import json

default_args = {
    "owner": "airflow", #as tasks vão ser executadas unicamente pelo airflow
    "start_date": datetime(2026, 11, 25),  # data de inicio (ontem)
    "depends_on_past": False, #depende do passado? Nao
    "email_on_failure": False, #notificacao por email
    "email_on_retry": False,#notificacao por email - reforço
    "email": ["owner@test.com"], #email para reforço - mudei pra lista com o email que o teste da aula 16 exige (antes era seu_email@host.com)
    "retries": 1, #tentativas (loop de vezes)
    "retry_delay": timedelta(minutes=5), #a cada quanto tempo ele reenvia? - 5 minutos
}

# baixa as taxas de acordo com as moedas do arquivo forex_currencies_aula.csv
def download_rates():
    indata = requests.get('http://data.fixer.io/api/latest?access_key=a4e15665e2772fe395812c603a0c640b').json() #chave da api
    rates_eur = indata['rates']
    rates_eur['EUR'] = 1 #o euro é a base da api, então vale 1
    with open('/usr/local/airflow/airflow/dags/files/forex_currencies_aula.csv') as forex_currencies:
        reader = csv.DictReader(forex_currencies, delimiter=';')
        for row in reader:
            base = row['base']
            with_pairs = row['with_pairs'].split(' ')
            outdata = {'base': base, 'rates': {}, 'last_update': indata['date']}
            for pair in with_pairs:
                outdata['rates'][pair] = rates_eur[pair] / rates_eur[base] #converte a partir do euro
            with open('/usr/local/airflow/airflow/dags/files/forex_rates.json', 'a') as outfile:
                json.dump(outdata, outfile)
                outfile.write('\n')

with DAG(
    dag_id="forex_data_pipeline", #chave principal
    schedule="@daily",#agenda
    default_args=default_args, #argumentos default
    catchup=False, #o Airflow não executa as execuções que ficaram para trás
) as dag:
    is_forex_rates_available = HttpSensor(
        task_id="is_forex_rates_available", #nome da tarefa
        method="GET", #requisição ao html
        http_conn_id="forex_api", #site para connect id
        endpoint="api/latest",
        request_params={"access_key": "a4e15665e2772fe395812c603a0c640b"},  # chave da api, vai direto aqui
        response_check=lambda response: "rates" in response.text,  # condição: considera ok se a resposta tiver "rates"
        poke_interval=5,#5 segundos
        timeout=20#20 segundos
    )

    is_forex_currencies_file_available = FileSensor(
        task_id="is_forex_currencies_file_available", #nome da tarefa
        fs_conn_id="forex_path", #nome da conexão - connect id
        filepath="forex_currencies_aula.csv", #arquivo dentro da pasta da conexão
        poke_interval=5,#verificação a cada 5 segundos
        timeout=20#20 segundos para desistir
    )

    downloading_rates = PythonOperator(
        task_id="downloading_rates", #nome da tarefa
        python_callable=download_rates #função sem parênteses
    )

    saving_rates = BashOperator(
        task_id="saving_rates", #nome da tarefa
        bash_command="""
            hdfs dfs -mkdir -p /forex && \
            hdfs dfs -put -f /usr/local/airflow/airflow/dags/files/forex_rates.json /forex
        """ #as aspas triplas deixam escrever os comandos em várias linhas
    )
    creating_forex_rates_table = HiveOperator(
        task_id="creating_forex_rates_table", #nome da tarefa
        hive_cli_conn_id="hive_conn", #nome da conexão - connect id
        hql="""
            CREATE EXTERNAL TABLE IF NOT EXISTS forex_rates(
                base STRING,
                last_update DATE,
                eur DOUBLE,
                usd DOUBLE,
                nzd DOUBLE,
                gbp DOUBLE,
                jpy DOUBLE,
                cad DOUBLE
                )
            ROW FORMAT DELIMITED
            FIELDS TERMINATED BY ','
            STORED AS TEXTFILE
        """ #cria a tabela externa com as colunas
    )

    forex_processing = SparkSubmitOperator(
        task_id="forex_processing", #nome da tarefa
        conn_id="spark_conn", #nome da conexão - connect id
        application="/usr/local/airflow/airflow/dags/scripts/forex_processing_aula.py", #caminho absoluto, só vale dentro do container
        verbose=False #evita muitos logs na execução
    )

    sending_email_notification = EmailOperator(
        task_id="sending_email", #nome da tarefa
        to="airflow_course@yopmail.com", #para quem o email vai
        subject="forex_data_pipeline", #assunto do email
        html_content="<h3>forex_data_pipeline succeeded</h3>" #conteúdo do email
    )

    sending_slack_notification = SlackAPIPostOperator(
        task_id="sending_slack", #nome da tarefa
        slack_conn_id="slack_conn", #nome da conexão - connect id (aqui ficava o token) - nomenclatura diferente da anterior
        username="airflow", #quem aparece enviando a mensagem
        text="DAG forex_data_pipeline: DONE", #mensagem
        channel="#airflow-exploit" #canal onde a notificação vai
    )
    #aqui fica a ordem do como serão executadas, gerando a depêndencia
    is_forex_rates_available >> is_forex_currencies_file_available
    is_forex_currencies_file_available >> downloading_rates
    downloading_rates >> saving_rates
    saving_rates >> creating_forex_rates_table
    creating_forex_rates_table >> forex_processing
    forex_processing >> sending_email_notification
    sending_email_notification >> sending_slack_notification