
pipeline {
    agent any

    environment {
        APP_IMAGE = 'enterprise-task-api'
        DOCKERHUB_USER = 'sriharshamg'
        IMAGE_TAG = "build-${BUILD_NUMBER}"
        KUBECONFIG = '/var/lib/jenkins/.kube/config'
    }

    stages {

        stage('Git Checkout') {
            steps {
                echo 'Checking out application source code'
                checkout scm
            }
        }

        stage('Install Dependencies') {
            steps {
                echo 'Installing Python dependencies'

                sh '''
                    docker run --rm \
                      -v "$WORKSPACE:/app" \
                      -w /app \
                      python:3.12-slim \
                      sh -c "pip install --no-cache-dir -r requirements.txt"
                '''
            }
        }

        stage('Run Unit Tests') {
            steps {
                echo 'Executing pytest'

                sh '''
                    docker run --rm \
                      -v "$WORKSPACE:/app" \
                      -w /app \
                      python:3.12-slim \
                      sh -c "pip install --no-cache-dir -r requirements.txt && python -m pytest -v"
                '''
            }
        }

        stage('Build Docker Image') {
            steps {
                sh '''
                    docker build \
                      -t ${DOCKERHUB_USER}/${APP_IMAGE}:${IMAGE_TAG} \
                      .
                '''
            }
        }

        stage('Verify Docker Image') {
            steps {
                sh '''
                    docker image inspect \
                      ${DOCKERHUB_USER}/${APP_IMAGE}:${IMAGE_TAG}
                '''
                echo 'Docker image successfully created'
            }
        }

        stage('Push Image to Docker Hub') {
            steps {
                withCredentials([
                    usernamePassword(
                        credentialsId: 'dockerHubCreds',
                        usernameVariable: 'DOCKER_USER',
                        passwordVariable: 'DOCKER_TOKEN'
                    )
                ]) {
                    sh '''
                        set +x
                        echo "$DOCKER_TOKEN" | docker login \
                          --username "$DOCKER_USER" \
                          --password-stdin

                        docker push \
                          ${DOCKERHUB_USER}/${APP_IMAGE}:${IMAGE_TAG}

                        docker logout
                    '''
                }
            }
        }

        stage('Deploy to Kubernetes') {
            steps {
                echo 'Deploying application to Kubernetes DEV namespace'

                sh '''
                    kubectl set image deployment/enterprise-task-api \
                      enterprise-task-api=${DOCKERHUB_USER}/${APP_IMAGE}:${IMAGE_TAG} \
                      -n dev

                    kubectl rollout status \
                      deployment/enterprise-task-api \
                      -n dev \
                      --timeout=180s
                '''
            }
        }

        stage('Verify Kubernetes Deployment') {
            steps {
                echo 'Verifying Kubernetes deployment'

                sh '''
                    kubectl get deployment enterprise-task-api -n dev
                    kubectl get pods -n dev
                    kubectl get service enterprise-task-api-service -n dev
                '''
            }
        }
    }

    post {
        success {
            echo 'CI/CD Pipeline completed successfully!'
            echo 'Application deployed to Kubernetes DEV namespace.'
        }

        failure {
            echo 'Pipeline failed. Check the Console Output.'
        }

        always {
            echo 'Pipeline execution finished.'
        }
    }
}

