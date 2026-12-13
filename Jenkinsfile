pipeline {
  agent any
  options { timestamps(); disableConcurrentBuilds() }
  triggers { pollSCM('H/2 * * * *') }          // har ~2 min GitHub check
  environment {
    DH = credentials('dockerhub')              // DH_USR, DH_PSW
    MLFLOW_TRACKING_URI = 'http://mlflow:5000'
  }
  stages {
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
          IMAGE="$DH_USR/fraud-api:$BUILD_NUMBER"
          docker build -t $IMAGE .
          echo "$DH_PSW" | docker login -u "$DH_USR" --password-stdin
          docker push $IMAGE
        '''
      }
    }
    stage('Deploy to Kubernetes') {
      steps {
        sh '''
          IMAGE="$DH_USR/fraud-api:$BUILD_NUMBER"
          sed -i "s|IMAGE_PLACEHOLDER|$IMAGE|" k8s/deployment.yaml
          kubectl apply -f k8s/deployment.yaml -f k8s/servicemonitor.yaml -f k8s/grafana-dashboard.yaml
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
