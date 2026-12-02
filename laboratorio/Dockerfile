FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /opt/aula
COPY requirements.txt .
RUN python -m pip install --no-cache-dir -r requirements.txt
COPY api.py probe.py ./
USER 10001:10001
EXPOSE 3000
CMD ["python", "api.py"]
