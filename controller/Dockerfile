FROM python:3.12-slim
ARG TZ=Asia/Tokyo
ENV APP_ROOT_PATH=/opt/irc \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

LABEL maintainer="tnakagami"
LABEL description="Build the environment of I2C application"

RUN    apt-get update \
    && apt-get upgrade \
    && apt-get install -y --no-install-recommends \
         bash \
         tzdata \
         i2c-tools \
    && ln -snf /usr/share/zoneinfo/${TZ} /etc/localtime \
    && echo ${TZ} > /etc/timezone \
    && pip install --no-cache-dir smbus3 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR ${APP_ROOT_PATH}

CMD ["python", "-u", "irc-server.py"]