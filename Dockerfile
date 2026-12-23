FROM python:3.12-slim
WORKDIR /opt/causalops
COPY *.py index.html ./
COPY docs/ ./docs/
COPY results.json ./
COPY validation/ ./validation/
COPY experiments/ ./experiments/
COPY multi_runs/ ./multi_runs/
COPY drift_runs/ ./drift_runs/
RUN mkdir /data && chown 65532:65532 /data
USER 65532:65532
ENV LAB_DB=/data/lab.db PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
HEALTHCHECK --interval=5s --timeout=3s --start-period=15s CMD ["python", "-c", "from urllib.request import urlopen; urlopen('http://127.0.0.1:8765/health', timeout=2).close()"]
STOPSIGNAL SIGINT
CMD ["python", "app.py"]
