FROM apache/spark:3.5.1-python3
USER root
RUN apt-get update && apt-get install -y --no-install-recommends python3-pip \
    && rm -rf /var/lib/apt/lists/*
RUN pip3 install --no-cache-dir numpy pandas pyarrow matplotlib seaborn jupyterlab
WORKDIR /workspace
