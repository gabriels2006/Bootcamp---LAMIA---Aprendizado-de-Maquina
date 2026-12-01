# o curso usa o airflow antigo (1.10), então tive que mudar a estrutura do arquivo pro 3.4.0, mantendo a mesma ideia da aula
# o DagBag agora vem de airflow.models.dagbag
# passei a pasta de dags (dag_folder) pra ele não carregar os dags de exemplo do airflow
import pytest
from airflow.models.dagbag import DagBag

@pytest.fixture(scope="session")
def dagbag():
    return DagBag(dag_folder="/usr/local/airflow/airflow/dags")
