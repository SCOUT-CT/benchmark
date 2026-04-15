ARG UID=1000
FROM ghcr.io/ya-cttool/ya-cttool-prod:latest
ARG UID
RUN useradd -u ${UID} -m cttbench
USER cttbench
WORKDIR /home/cttbench