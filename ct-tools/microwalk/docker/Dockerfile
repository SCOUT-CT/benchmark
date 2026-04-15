ARG UID=1000
ARG MW_VERSION="3.2.0"
FROM ghcr.io/microwalk-project/microwalk:${MW_VERSION}-pin
RUN apt-get update && apt-get install -y --no-install-recommends \
    time && \
    rm -rf /var/lib/apt/lists/*
ARG UID
RUN useradd -u ${UID} mw
RUN chown -R mw:mw /mw
WORKDIR /home/mw
USER mw