# Esse script é meu, não faz parte do material do professor.
# Na aula ele muda o relógio do computador para mostrar o horário de verão, mas eu não quis mexer no relógio da minha máquina.
# Então fiz esse script, que calcula as próximas execuções do DAG nas mesmas datas e mostra a hora em UTC e a hora local de Paris.
# O resultado mostra o mesmo efeito da aula: o DAG em UTC "escorrega" uma hora depois do horário de verão, e o DAG com fuso não.
# Para rodar, dentro do container, com o sandbox ativo: python /tmp/tz_horarios_aula.py
import pendulum
from datetime import timedelta
from airflow.timetables.interval import CronDataIntervalTimetable, DeltaDataIntervalTimetable
from airflow.timetables.base import TimeRestriction

paris = pendulum.timezone("Europe/Paris") #fuso local usado na aula

def proximas(tt, inicio, n=5):
    saida, last = [], None
    for _ in range(n):
        info = tt.next_dagrun_info(last_automated_data_interval=last, restriction=TimeRestriction(earliest=inicio, latest=None, catchup=True))
        saida.append(info.run_after)
        last = info.data_interval
    return saida

def mostra(titulo, tt, inicio):
    print(titulo)
    for r in proximas(tt, inicio):
        print("  roda em UTC:", r.in_timezone("UTC").format("YYYY-MM-DD HH:mm"), "| hora local de Paris:", r.in_timezone(paris).format("YYYY-MM-DD HH:mm"))

mostra("A) DAG em UTC: cron 0 1 * * * (antes da correção)", CronDataIntervalTimetable("0 1 * * *", timezone="UTC"), pendulum.datetime(2019, 3, 28, 1, tz="UTC"))
mostra("B) DAG com fuso de Paris: cron 0 2 * * * (depois da correção)", CronDataIntervalTimetable("0 2 * * *", timezone=paris), pendulum.datetime(2019, 3, 28, 2, tz=paris))
mostra("C) timedelta de 24 horas (variante citada pelo professor)", DeltaDataIntervalTimetable(timedelta(hours=24)), pendulum.datetime(2019, 3, 28, 1, tz="UTC"))
