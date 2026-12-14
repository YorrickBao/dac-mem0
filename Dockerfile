FROM python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016

WORKDIR /app

COPY --from=mem0-server requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY --from=mem0-server . ./
COPY start.py /app/dac-start.py
COPY init_db.py /app/dac-init-db.py

EXPOSE 8000
ENV PYTHONUNBUFFERED=1

CMD ["sh", "-c", "python /app/dac-init-db.py && alembic upgrade head && exec python /app/dac-start.py"]
