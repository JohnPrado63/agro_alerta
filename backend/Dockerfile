FROM python:3.13-slim

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends libgomp1 && rm -rf /var/lib/apt/lists/*

COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY backend/app ./app
COPY intelligence/artifacts /intelligence/artifacts

RUN python -c "import pathlib, urllib.request; art = pathlib.Path('/intelligence/artifacts'); base = 'https://media.githubusercontent.com/media/Spec74/agro_alerta/main/intelligence/artifacts'; [urllib.request.urlretrieve(f'{base}/{f.name}', f) for f in art.iterdir() if f.is_file() and f.read_bytes().startswith(b'version https://git-lfs.github.com')]"

EXPOSE 8000

CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]