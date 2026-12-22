FROM python:3.12-slim

ARG TECTONIC_VERSION=0.15.0
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    XDG_CACHE_HOME=/home/app/.cache

RUN apt-get update \
 && apt-get install -y --no-install-recommends ca-certificates curl libfontconfig1 libgraphite2-3 libharfbuzz0b libssl3 \
 && curl -fsSL "https://github.com/tectonic-typesetting/tectonic/releases/download/tectonic%40${TECTONIC_VERSION}/tectonic-${TECTONIC_VERSION}-x86_64-unknown-linux-musl.tar.gz" \
    | tar -xz -C /usr/local/bin tectonic \
 && apt-get purge -y curl && apt-get autoremove -y && rm -rf /var/lib/apt/lists/*

RUN useradd --create-home app
WORKDIR /srv
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app ./app
COPY warmup.tex .
RUN chown -R app:app /srv

USER app
# Pre-download the LaTeX packages resumes use so the first real build is fast.
RUN mkdir /tmp/warm && cp warmup.tex /tmp/warm/main.tex && cd /tmp/warm \
 && tectonic -X compile --untrusted main.tex && rm -rf /tmp/warm

EXPOSE 8000
CMD ["python", "-m", "app"]
