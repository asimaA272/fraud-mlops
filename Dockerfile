ARG PY_VERSION=3.12
FROM python:${PY_VERSION}-slim
WORKDIR /app
# Slow/unstable internet ke liye:
#  - naya pip (--resume-retries: tootne par download wahin se resume hota hai)
#  - ye layer tab tak cache rehti hai jab tak requirements-api.txt same hai
ARG PIP_INDEX_URL=https://pypi.org/simple
ENV PIP_INDEX_URL=${PIP_INDEX_URL}
COPY requirements-api.txt .
RUN for i in 1 2 3 4 5; do \
      pip install --no-cache-dir --default-timeout=60 --upgrade pip && break || sleep 5; \
    done \
 && for i in 1 2 3 4 5 6; do \
      pip install --no-cache-dir --default-timeout=60 --retries 10 --resume-retries 20 \
        -r requirements-api.txt && exit 0; \
      echo "pip attempt $i failed, retrying..."; sleep 10; \
    done; exit 1
COPY app.py .
COPY model ./model
EXPOSE 8000
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
