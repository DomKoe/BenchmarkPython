FROM python:3.12-slim
COPY requirements.txt /tmp/requirements.txt
COPY verify/requirements.txt /tmp/verify-requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt -r /tmp/verify-requirements.txt
