FROM python:3.11-slim
WORKDIR /app
RUN pip install --no-cache-dir pandas scikit-learn joblib fastapi \
    "uvicorn[standard]" prometheus-client prometheus-fastapi-instrumentator
COPY app.py .
COPY model ./model
EXPOSE 8000
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
