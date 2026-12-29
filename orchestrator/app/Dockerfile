FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY main.py research.py modular.py audit.py graph.py library.py packs.py packmodel.py packcalc.py packfill.py packdata.py stagecheck.py acceptance.py knowledge.py pathways.py articles.py articlecheck.py ./
COPY accalc ./accalc

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
