FROM python:3.14.10-slim-bookworm
ENV TZ=Europe/Warsaw
ENV INFLUX_HOST=
ENV INFLUX_PORT=
ENV INFLUX_ORG=
ENV INFLUX_TOKEN=
ENV INFLUX_BUCKET=
ENV RADKIT_HOST=
ENV RADKIT_USER=
ENV RADKIT_PASS=
RUN apt update
RUN python3 -m pip install -U pip
RUN pip install --upgrade pip
WORKDIR /radkit/wheels
COPY cisco_radkit_2.0.15_pip_linux_x86.tgz .
RUN tar zxvf cisco_radkit_2.0.15_pip_linux_x86.tgz
RUN python3 -m pip install -f . cisco_radkit_client
WORKDIR /radkit
COPY wncd-radkit.py .
CMD ["wncd-radkit.py"]
ENTRYPOINT ["python3", "-u"]
HEALTHCHECK NONE
