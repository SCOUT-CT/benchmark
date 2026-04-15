# ---- build stage ----
ARG UID=1000
FROM ghcr.io/ya-cttool/cttbench-binsec-base:latest
ARG UID

RUN useradd -m -u ${UID} cttbench

USER cttbench
WORKDIR /home/cttbench

RUN python3 -m venv .pyvenv
ENV PATH="/home/cttbench/.pyvenv/bin:${PATH}"
COPY requirements.txt .
RUN pip install -r requirements.txt

# binsec -sse -checkct -checkct-stats-file results/atlas1-report/atlas1-report.toml -checkct-features control-floe memory-access -sse-depth 20000 -sse-script config/checkct/atlas1-report.cfg