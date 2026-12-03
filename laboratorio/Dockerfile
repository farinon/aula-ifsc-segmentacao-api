FROM python:3.13-slim

# Não gera arquivos .pyc e mostra os prints no log na hora, sem buffer.
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /opt/aula
COPY requirements.txt .
RUN python -m pip install --no-cache-dir -r requirements.txt
COPY api.py probe.py ./

# Roda a API como um usuário comum, e não como root: se a aplicação for
# comprometida, o invasor herda menos privilégios dentro do contêiner.
USER 10001:10001

EXPOSE 3000

# O contêiner só é considerado pronto quando /reservas responde,
# o que confirma que a API também consegue ler o banco.
HEALTHCHECK --interval=2s --timeout=6s --retries=30 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:3000/reservas', timeout=5)"

CMD ["python", "api.py"]
