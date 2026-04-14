FROM python:3.10 AS base
WORKDIR /opt

RUN apt-get update
RUN apt-get install ffmpeg -y

COPY requirements.txt requirements.txt
RUN pip install --upgrade pip
RUN pip install -r requirements.txt
RUN pip install tqdm
RUN rm -f requirements.txt

COPY SAT/ SAT
COPY Analysis_Workspace/ Analysis_Workspace
COPY entrypoint.py entrypoint.py

ENTRYPOINT ["python3", "-u", "entrypoint.py"]
