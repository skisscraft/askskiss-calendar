FROM python:3.12-slim-bookworm
ENV DEBIAN_FRONTEND=noninteractive PYTHONUNBUFFERED=1 CHROME=chromium
RUN apt-get update && apt-get install -y --no-install-recommends \
      chromium fonts-noto-cjk fonts-noto-cjk-extra fonts-inter fonts-liberation fontconfig \
    && rm -rf /var/lib/apt/lists/* && fc-cache -f
WORKDIR /srv/app
COPY app/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app/ .
ENV JOBS_DIR=/tmp/calendar-jobs MAX_PARALLEL=1 PAGE_WORKERS=1
CMD uvicorn server:app --host 0.0.0.0 --port ${PORT:-10000}
