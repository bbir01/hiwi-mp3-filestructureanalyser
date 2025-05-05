FROM python:3.10-slim

RUN pip install numpy numba alive-progress texttable

WORKDIR /home/mp3filestructureanalyser

COPY ./src/. /home/mp3filestructureanalyser/.

ENTRYPOINT [ "python3.10", "-u", "./mp3filestructureanalyser.py" ]
