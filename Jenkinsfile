pipeline {
  agent any
  options { timestamps(); disableConcurrentBuilds(); timeout(time: 40, unit: 'MINUTES') }
  triggers { pollSCM('H/2 * * * *') }          // har ~2 min GitHub check
  environment {
    DH = credentials('dockerhub')              // DH_USR, DH_PSW
    MLFLOW_TRACKING_URI = 'http://mlflow:5000'
  }
  stages {
    stage('Validate Credentials') {            // fail fast: training se pehle hi check
      steps {
        sh '''
          if ! printf '%s' "$DH_USR" | grep -Eq '^[a-z0-9][a-z0-9_.-]{3,29}$'; then
            echo "ERROR: Jenkins credential 'dockerhub' ka Username galat hai: '$DH_USR'"
            echo "Docker Hub ka asli username (lowercase, no spaces) daalo."
            exit 1
          fi
          [ -n "$DH_PSW" ] || { echo "ERROR: 'dockerhub' credential ka password/token khali hai"; exit 1; }
        '''
      }
    }
    stage('Setup') {
      steps {
        sh 'python3 -m venv .venv && . .venv/bin/activate && pip install -q -r requirements.txt'
      }
    }
    stage('Download Data') {
      steps { sh '. .venv/bin/activate && python scripts/download_data.py' }
    }
    stage('Train Model (MLflow)') {
      steps { sh '. .venv/bin/activate && python train.py' }
    }
    stage('Test') {
      steps { sh '. .venv/bin/activate && pytest -q' }
    }
    stage('Docker Build & Push') {
      steps {
        sh '''
          set -e
          IMAGE="$DH_USR/fraud-api:$BUILD_NUMBER"
          . .venv/bin/activate

          # venv ka Python version -> Docker image ke liye same version
          PYV=$(python -c 'import sys; print("%d.%d" % sys.version_info[:2])')
          echo "Venv Python = $PYV"

          # venv ke exact versions API image ke liye pin karo
          pip freeze | grep -iE '^(pandas|scikit-learn|joblib|fastapi|uvicorn|prometheus[-_]client|prometheus[-_]fastapi[-_]instrumentator)==' > requirements-api.txt
          cat requirements-api.txt

          # 7 packages hone chahiye warna fail
          test "$(wc -l < requirements-api.txt)" -ge 7 || { echo "ERROR: requirements-api.txt incomplete"; exit 1; }

          echo "$DH_PSW" | docker login -u "$DH_USR" --password-stdin
          for i in 1 2 3; do docker pull python:$PYV-slim && break || sleep 5; done

          docker build --build-arg PY_VERSION=$PYV -t "$IMAGE" .
          docker push "$IMAGE"
        '''
      }
    }
    stage('Deploy to Kubernetes') {
      steps {
        sh '''
          IMAGE="$DH_USR/fraud-api:$BUILD_NUMBER"
          sed "s|IMAGE_PLACEHOLDER|$IMAGE|" k8s/deployment.yaml > k8s/deployment.rendered.yaml
          kubectl apply -f k8s/deployment.rendered.yaml -f k8s/servicemonitor.yaml -f k8s/grafana-dashboard.yaml
          kubectl rollout status deployment/fraud-api -n fraud --timeout=300s
          kubectl get pods -n fraud
        '''
      }
    }
  }
  post {
    always { sh 'docker logout || true' }
  }
}
