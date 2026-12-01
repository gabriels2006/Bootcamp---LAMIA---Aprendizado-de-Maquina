FROM python:3.12-slim

# Java (o Spark roda na JVM) e o procps (usado pelos scripts do Spark)
RUN apt-get update && \
    apt-get install -y --no-install-recommends default-jre-headless procps && \
    rm -rf /var/lib/apt/lists/*

# PySpark traz o Spark inteiro (jars, spark-class, spark-submit)
RUN pip install --no-cache-dir pyspark==3.5.10

ENV SPARK_HOME=/usr/local/lib/python3.12/site-packages/pyspark
ENV PATH=${SPARK_HOME}/bin:${PATH}
ENV SPARK_NO_DAEMONIZE=true
