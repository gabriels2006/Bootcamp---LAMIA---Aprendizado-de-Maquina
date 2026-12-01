# o curso usa o airflow antigo (1.10), então tive que mudar a estrutura do arquivo pro 3.4.0, mantendo a mesma ideia da aula
# o DagBag agora vem de airflow.models.dagbag
# no airflow 3 o jeito recomendado de ter várias pastas de dags são os dag bundles (config [dag_processor] dag_bundle_config_list), mas o script abaixo ainda mostra a ideia da aula
# Script to add new DAGs folders using
# the class DagBag
# Paths must be absolute
"""import os
from airflow.models.dagbag import DagBag
dags_dirs = [
                '/usr/local/airflow/project_a',
                '/usr/local/airflow/project_b'
            ]

for dir in dags_dirs:
   dag_bag = DagBag(os.path.expanduser(dir))

   if dag_bag:
      for dag_id, dag in dag_bag.dags.items():
         globals()[dag_id] = dag"""
