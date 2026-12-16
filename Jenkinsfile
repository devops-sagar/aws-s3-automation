pipeline {

    agent any

    options {
        disableConcurrentBuilds()
        timestamps()
        timeout(time: 15, unit: 'MINUTES')
        buildDiscarder(logRotator(numToKeepStr: '10'))
        skipDefaultCheckout(true)
    }

    environment {
        PYTHON = 'python3.13'
        PATH = "/opt/homebrew/bin:${env.PATH}"
        VENV = '.venv-ci'

        APP_ENV = 'dev'
        AWS_REGION = 'us-east-2'
        S3_BUCKET_NAME = 'mock-test-bucket'
        LOG_LEVEL = 'INFO'

        AWS_EC2_METADATA_DISABLED = 'true'
        AWS_ACCESS_KEY_ID = 'testing'
        AWS_SECRET_ACCESS_KEY = 'testing'

        COVERAGE_THRESHOLD = '85'
    }

    stages {

        stage('Prepare Workspace') {
            steps {
                echo 'Preparing Jenkins workspace'

                deleteDir()

                checkout scm
                sh 'mkdir -p reports logs uploads downloads'
            }
        }

        stage('Validate Python') {
            steps {
                echo 'Checking Python installation'

                sh '''
                    "$PYTHON" --version
                '''
            }
        }

        stage('Create Virtual Environment') {
            steps {
                echo 'Creating isolated Python environment'

                sh '''
                    "$PYTHON" -m venv "$VENV"
                    "$VENV/bin/python" --version
                '''
            }
        }

        stage('Install Dependencies') {
            steps {
                echo 'Installing application dependencies'

                sh '''
                    "$VENV/bin/python" -m pip install \
                        -r requirements-dev.txt

                    "$VENV/bin/python" -m pip check
                '''
            }
        }

        stage('Syntax Validation') {
            steps {
                echo 'Validating Python syntax'

                sh '''
                    "$VENV/bin/python" -m py_compile \
                        s3_manager.py settings.py
                '''
            }
        }

        stage('Unit Tests') {
            steps {
                echo 'Executing automated unit tests'

                sh '''
                    "$VENV/bin/python" -m pytest tests/ \
                        -v \
                        --junitxml=reports/test-results.xml \
                        --cov=s3_manager \
                        --cov=settings \
                        --cov-report=term-missing \
                        --cov-report=xml:reports/coverage.xml \
                        --cov-report=html:reports/htmlcov
                '''
            }
        }

        stage('Code Coverage Quality Gate') {
            steps {
                echo 'Enforcing minimum coverage threshold'

                sh '''
                    "$VENV/bin/python" -m coverage report \
                        --fail-under="$COVERAGE_THRESHOLD"
                '''
            }
        }

        stage('Package Application') {
            steps {
                echo 'Packaging application source'

                sh '''
                    tar -czf aws-s3-automation-${BUILD_NUMBER}.tar.gz \
                        s3_manager.py \
                        settings.py \
                        requirements.txt
                '''

                archiveArtifacts(
                    artifacts: 'aws-s3-automation-*.tar.gz',
                    fingerprint: true
                )
            }
        }
    }

    post {

        always {

            junit(
                testResults: 'reports/test-results.xml',
                allowEmptyResults: true
            )

            archiveArtifacts(
                artifacts: 'reports/**/*',
                allowEmptyArchive: true
            )

            publishHTML(target: [
                allowMissing: true,
                alwaysLinkToLastBuild: true,
                keepAll: true,
                reportDir: 'reports/htmlcov',
                reportFiles: 'index.html',
                reportName: 'Python Code Coverage'
            ])
        }

        success {
            echo 'CI pipeline completed successfully!'
        }

        failure {
            echo 'CI pipeline failed. Review console logs.'
        }

        unstable {
            echo 'Pipeline marked unstable.'
        }
    }
}