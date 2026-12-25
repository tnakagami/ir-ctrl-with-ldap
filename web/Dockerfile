FROM python:3.12-slim AS builder

ENV POETRY_VIRTUALENVS_CREATE=false \
    PIP_NO_CACHE_DIR=1

LABEL maintainer="tnakagami"
LABEL description="Build the environment of Django application"



COPY ./pyproject.toml /opt/pyproject.toml

RUN apt-get update \
    && apt-get upgrade \
    && apt-get install -y --no-install-recommends \
         build-essential \
         pkg-config \
         libffi-dev \
         libssl-dev \
         python3-dev \
         libpq-dev \
         libldap-dev \
         libsasl2-dev \
         curl \
    && pip install --no-cache-dir --upgrade pip setuptools \
    && pip install poetry \
    && cd /opt \
    && poetry install --no-interaction --no-ansi --only main \
    && rm -rf /var/lib/apt/lists/*


FROM python:3.12-slim AS runtime
ARG UID
ARG GID
ARG USERNAME=user
ARG GROUPNAME=user
ARG TZ=Asia/Tokyo
ENV APP_ROOT_PATH=/opt/app \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

RUN    apt-get update \
    && apt-get install -y --no-install-recommends \
         bash \
         ca-certificates \
         tzdata \
         libpq5 \
         libexpat1 \
         gettext \
         libsasl2-2 \
         libldap-common \
    && ln -snf /usr/share/zoneinfo/${TZ} /etc/localtime \
    && echo ${TZ} > /etc/timezone \
    \
    # Create user
    \
    && groupadd -g ${GID} ${GROUPNAME} \
    && useradd \
         --no-log-init \
         --shell /bin/bash \
         --create-home --home-dir /opt/home \
         --gid ${GID} --uid ${UID} \
         ${USERNAME} \
    && mkdir -p ${APP_ROOT_PATH} \
    && chown -R ${USERNAME}:${GROUPNAME} /opt/home \
    && rm -rf /var/lib/apt/lists/*

COPY --from=builder /usr/local/lib/python3.12/site-packages /usr/local/lib/python3.12/site-packages
COPY --from=builder /usr/local/bin /usr/local/bin

WORKDIR ${APP_ROOT_PATH}
USER ${USERNAME}

EXPOSE 8080

CMD ["uwsgi", "--ini", "/opt/uwsgi.ini"]