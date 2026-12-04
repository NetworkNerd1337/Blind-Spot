# ParcelPost services. One image, four commands — the
# service that runs is chosen by the compose file's
# `command:` (python -m web.app, rates.app, and so on).
FROM python:3.13-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
ENV PYTHONUNBUFFERED=1
CMD ["python", "-m", "web.app"]
