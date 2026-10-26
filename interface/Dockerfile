# Interface de consultation (plan docs/plans/2026-10-27-interface.md). Contexte de construction : ce dossier
# seulement, pour que .env et le reste du dépôt n'entrent jamais dans l'image.
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY requirements.txt /app/interface/requirements.txt
RUN pip install --no-cache-dir -r /app/interface/requirements.txt
COPY . /app/interface

USER nobody
EXPOSE 8000
CMD ["uvicorn", "interface.app:app", "--host", "0.0.0.0", "--port", "8000", "--no-server-header"]
