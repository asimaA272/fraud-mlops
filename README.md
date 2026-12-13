# Real-Time Fraud Detection System using MLOps

Random Forest + MLflow + FastAPI + Streamlit GUI + Docker + Kubernetes + Terraform + Jenkins + Prometheus + Grafana

```
GitHub push -> Jenkins -> data download -> train (MLflow) -> test -> Docker build/push -> Kubernetes (3 pods)
                                                                                    |
                                                         Prometheus -> Grafana <----+
```

## Folder structure
```
fraud-mlops/
├── app.py                  FastAPI (/predict, /predict_batch, /health, /metrics)
├── gui.py                  Streamlit GUI
├── train.py                Model training + MLflow logging
├── scripts/download_data.py  Dataset download
├── tests/test_api.py       Pytest
├── Dockerfile              API image
├── Jenkinsfile             CI/CD pipeline
├── jenkins/Dockerfile      Jenkins + docker + kubectl
├── mlflow-server/Dockerfile  MLflow tracking server
├── k8s/                    Deployment(ReplicaSet), Service, ServiceMonitor, Grafana dashboard
└── terraform/main.tf       Namespaces + Prometheus/Grafana (IaC)
```
Poore steps chat mein / neeche diye gaye hain: dekhein "Setup Steps" section.
