# The Benchmark application, which is deliberately vulnerable. Start it with
# runContainer.sh, which sets the limits that an image cannot set for itself.
FROM python:3.12-slim@sha256:d348349087e79cfc52b4a3eda389c62ff9cee8f71f01cafb9e0f4e3e7eb70c14
WORKDIR /app
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
# Each path is named, because the legacy builder ignores Dockerfile.dockerignore.
COPY app.py app_fastapi.py ./
COPY scripts/relay.py ./
COPY helpers helpers/
COPY templates templates/
COPY testcode testcode/
COPY testcode_experimental testcode_experimental/
COPY testcode_fastapi testcode_fastapi/
COPY testfiles testfiles/
# The code stays owned by root; only the files the test cases use are writable.
RUN chown -R 10001:10001 testfiles
USER 10001:10001
# 0.0.0.0 is the container's own interface; runContainer.sh decides what reaches it.
CMD ["flask", "--app", "app.py", "run", "--host=0.0.0.0", "--port=8443", "--cert=adhoc"]
