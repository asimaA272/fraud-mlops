terraform {
  required_providers {
    kubernetes = { source = "hashicorp/kubernetes", version = "~> 2.35" }
    helm       = { source = "hashicorp/helm",       version = "~> 2.17" }
  }
}

variable "grafana_password" {
  type    = string
  default = "admin123"
}

provider "kubernetes" {
  config_path = "~/.kube/config"
}

provider "helm" {
  kubernetes {
    config_path = "~/.kube/config"
  }
}

resource "kubernetes_namespace" "fraud" {
  metadata { name = "fraud" }
}

resource "kubernetes_namespace" "monitoring" {
  metadata { name = "monitoring" }
}

# Prometheus + Grafana + Alertmanager ek saath
resource "helm_release" "monitoring" {
  name       = "monitoring"
  namespace  = kubernetes_namespace.monitoring.metadata[0].name
  repository = "https://prometheus-community.github.io/helm-charts"
  chart      = "kube-prometheus-stack"
  timeout    = 900

  set {
    name  = "grafana.adminPassword"
    value = var.grafana_password
  }
  # Har namespace ke ServiceMonitor scrape karo
  set {
    name  = "prometheus.prometheusSpec.serviceMonitorSelectorNilUsesHelmValues"
    value = "false"
  }
  # Grafana dashboards ConfigMap (label grafana_dashboard=1) se load ho
  set {
    name  = "grafana.sidecar.dashboards.searchNamespace"
    value = "ALL"
  }
}
