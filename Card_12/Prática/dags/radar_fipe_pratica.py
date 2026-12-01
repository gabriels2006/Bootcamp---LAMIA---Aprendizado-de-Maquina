from airflow.sdk import DAG
from airflow.providers.http.sensors.http import HttpSensor
from airflow.timetables.interval import CronDataIntervalTimetable
from airflow.providers.standard.operators.python import PythonOperator
from airflow.providers.smtp.hooks.smtp import SmtpHook

import json
import os
import requests

from datetime import datetime, timedelta

def on_failure(context): #o airflow chama essa função quando uma tarefa falha, e entrega o context
    print("on_failure: a tarefa %s falhou" % context["task_instance"].task_id)

default_args = {
    'start_date': datetime(2026, 10, 1), #o primeiro período vai de 01/10 até 01/11
    'owner': 'gabriel',
    'email': ['gabriel@test.com'], #o teste da aula 16 exige email, retries e retry_delay, aqui coloco também
    'retries': 3, #numero de tentativas que vai fazer
    'retry_delay': timedelta(minutes=5), #de quanto em quanto tempo vai fazer essas tentativas
    'on_failure_callback': on_failure  # chama a função acima se a tarefa falhar de vez
}
#dicionário base para ter resultados
URL_FIPE = "https://fipe.parallelum.com.br/api/v2"
PASTA_DADOS = "/usr/local/airflow/airflow/dados_fipe" #fica fora da pasta dags, pra o airflow não tentar ler como dag

MESES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto", "setembro", "outubro", "novembro", "dezembro"]

CARROS = [
    {"nome": "Hyundai ix35", "marca": 26, "modelo": 5931, "ano": "2012-5"},
    {"nome": "Peugeot 2008", "marca": 44, "modelo": 7201, "ano": "2015-5"},
    {"nome": "Fiat Pulse", "marca": 21, "modelo": 9646, "ano": "2023-5"},
]
#o arquivo precisa de função de baixar o preço pela internet, valor do carro.
def baixar_precos(logical_date): #o airflow entrega a logical_date da execução
    mes = "%s/%d" % (MESES[logical_date.month - 1], logical_date.year) #ex: novembro/2026
    referencias = requests.get(URL_FIPE + "/references", timeout=20)
    referencias.raise_for_status() #se der erro a tarefa falha e o airflow tenta de novo
    codigo = next((r["code"] for r in referencias.json() if r["month"] == mes), None)
    if codigo is None:
        raise ValueError("mês %s não encontrado na FIPE" % mes)

    resultado = []
    for carro in CARROS:
        url = "%s/cars/brands/%d/models/%d/years/%s" % (URL_FIPE, carro["marca"], carro["modelo"], carro["ano"])
        resposta = requests.get(url, params={"reference": codigo}, timeout=20)
        resposta.raise_for_status()
        dados = resposta.json()
        resultado.append({ #apendice do dicionário
            "carro": carro["nome"],
            "modelo": dados["model"],
            "ano": dados["modelYear"],
            "preco": float(dados["price"].replace("R$ ", "").replace(".", "").replace(",", ".")), #de "R$ 63.206,00" para 63206.0
            "mes_referencia": dados["referenceMonth"],
        })

    os.makedirs(PASTA_DADOS, exist_ok=True)
    arquivo = os.path.join(PASTA_DADOS, "fipe_%s.json" % logical_date.strftime("%Y-%m")) #um arquivo por mês, rodar de novo sobrescreve e não duplica
    with open(arquivo, "w") as f:
        json.dump(resultado, f, ensure_ascii=False, indent=2)

def calcular_variacao(logical_date): #aqui calculo a variação de um mês para o outro
    mes_atual = logical_date.strftime("%Y-%m")
    mes_anterior = (logical_date - timedelta(days=1)).strftime("%Y-%m") #o dia 1 menos 1 dia cai no último dia do mês anterior
    arquivo_atual = os.path.join(PASTA_DADOS, "fipe_%s.json" % mes_atual)
    arquivo_anterior = os.path.join(PASTA_DADOS, "fipe_%s.json" % mes_anterior)

    with open(arquivo_atual) as f:
        atual = json.load(f)

    anterior = {} #começa vazio: no primeiro mês ainda não existe arquivo anterior
    if os.path.exists(arquivo_anterior):
        with open(arquivo_anterior) as f:
            anterior = {c["carro"]: c["preco"] for c in json.load(f)} #carro -> preço do mês anterior

    resultado = []
    for carro in atual:
        preco_antes = anterior.get(carro["carro"])
        if preco_antes is None:
            variacao_reais = None #sem mês anterior não tem como calcular
            variacao_pct = None
        else:
            variacao_reais = round(carro["preco"] - preco_antes, 2)
            variacao_pct = round((carro["preco"] - preco_antes) / preco_antes * 100, 2)
        resultado.append({
            "carro": carro["carro"],
            "preco_atual": carro["preco"],
            "preco_anterior": preco_antes,
            "variacao_reais": variacao_reais,
            "variacao_pct": variacao_pct,
        })

    arquivo = os.path.join(PASTA_DADOS, "variacao_%s.json" % mes_atual) #um por mês, sobrescreve ao rodar de novo
    with open(arquivo, "w") as f:
        json.dump(resultado, f, ensure_ascii=False, indent=2)

LIMITE_ALERTA = 0.8 #em %, acima disso (pra cima ou pra baixo) o carro entra como alerta no email

def enviar_resumo(logical_date):
    mes = logical_date.strftime("%Y-%m")
    with open(os.path.join(PASTA_DADOS, "variacao_%s.json" % mes)) as f:
        carros = json.load(f)

    linhas = ""
    alertas = []
    for c in carros:
        pct = c["variacao_pct"]
        if pct is not None and abs(pct) >= LIMITE_ALERTA:
            alertas.append(c["carro"])
        antes = "sem dado" if c["preco_anterior"] is None else "R$ %.2f" % c["preco_anterior"] #no primeiro mês não tem preço anterior
        variacao = "-" if pct is None else "%.2f%%" % pct
        linhas += "<tr><td>%s</td><td>%s</td><td>R$ %.2f</td><td>%s</td></tr>" % (c["carro"], antes, c["preco_atual"], variacao)

    html = "<h3>Radar FIPE - %s</h3>" % mes
    if alertas:
        html += "<p><b>ALERTA</b>: variação acima de %s%% em %s</p>" % (LIMITE_ALERTA, ", ".join(alertas))
    html += "<table border='1' cellpadding='6'><tr><th>Carro</th><th>Mês anterior</th><th>Mês atual</th><th>Variação</th></tr>" + linhas + "</table>"
    assunto = "Radar FIPE %s%s" % (mes, " - ALERTA" if alertas else "")

    with SmtpHook(smtp_conn_id="smtp_default") as hook: #a conexão smtp_default já aponta pro mailpit
        hook.send_email_smtp(to=default_args["email"], subject=assunto, html_content=html)

with DAG(dag_id='radar_fipe', schedule=CronDataIntervalTimetable("0 0 1 * *", timezone="UTC"), default_args=default_args, catchup=False) as dag: #cron: todo dia 1 à meia-noite, a FIPE só muda uma vez por mês

    is_fipe_api_available = HttpSensor(
        task_id="is_fipe_api_available", #nome da tarefa
        method="GET",#requisição http
        http_conn_id="fipe_api", #nome da conexão criada em Admin > Connections
        endpoint="api/v2/references", #sem barra no começo e sem repetir o host, ele já está na conexão
        response_check=lambda response: "month" in response.text, #a resposta é boa se tiver o campo month
        poke_interval=5,#intervalo do sensor
        timeout=20 #sai depois de 20 segundos automaticamente
    )
    downloading_prices = PythonOperator(
        task_id="downloading_prices", #nome da tarefa
        python_callable=baixar_precos #função sem parênteses
    )

    calculando_variacao = PythonOperator(
        task_id="calculando_variacao",  # nome da tarefa
        python_callable=calcular_variacao
    )
    sending_summary = PythonOperator(
        task_id="sending_summary", #nome da tarefa
        python_callable=enviar_resumo
    )

    is_fipe_api_available >> downloading_prices >> calculando_variacao >> sending_summary #ordem
