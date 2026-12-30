
pipeline {
    agent any

    environment {
        APP_IMAGE = 'enterprise-task-api'
        IMAGE_TAG = 'v1'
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
                echo 'Building application Docker image'

                sh '''
                    docker build \
                      -t ${APP_IMAGE}:${IMAGE_TAG} \
                      .
                '''
            }
        }

        stage('Verify Docker Image') {
            steps {
                sh 'docker image inspect ${APP_IMAGE}:${IMAGE_TAG}'

                echo 'Docker image successfully created'
            }
        }
    }

    post {
        success {
            echo 'CI Pipeline completed successfully!'
        }

        failure {
            echo 'CI Pipeline failed. Check the console output.'
        }

        always {
            echo 'CI Pipeline execution finished.'
        }
    }
}

