FROM ubuntu:22.04

RUN apt-get update
RUN apt-get install python3.10 python3-pip -y
RUN apt-get clean

RUN pip install numpy numba alive-progress texttable

WORKDIR /home/mp3filestructureanalyser

COPY ./src/. /home/mp3filestructureanalyser/.

ENTRYPOINT [ "python3.10", "-u", "./mp3filestructureanalyser.py" ]
