
pipeline {

    agent any

    environment {
        IMAGE = 'python-flask-demo'
        CONTAINER = 'flask-demo'
        GITHUB_REPO = 'git@github.com:Hasan-M12/jenkins-demo.git'
        GITHUB_BRANCH = 'main'
    }

    stages {

        stage("Init") {
            steps {
                echo "Starting Jenkins Pipeline"

                sshagent(credentials: ['github-deploy-key']) {
                    checkout([
                        $class: 'GitSCM',
                        branches: [[name: "*/${GITHUB_BRANCH}"]],
                        userRemoteConfigs: [[
                            url: "${GITHUB_REPO}",
                            credentialsId: 'github-deploy-key'
                        ]]
                    ])
                }

                sh '''
                    mkdir -p reports
                '''
            }
        }

        stage("Security Scan") {
            steps {
                sh '''
                    echo "Trivy Filesystem Scan"

                    trivy fs . \
                      --severity HIGH,CRITICAL \
                      --format json \
                      -o reports/fs-report.json
                '''
            }
        }

        stage('Build') {
            steps {
                sh '''
                    echo "Building Docker Image"

                    docker build -t $IMAGE:$BUILD_NUMBER .

                    echo "Scanning Docker Image"

                    trivy image \
                      --severity HIGH,CRITICAL \
                      --format json \
                      -o reports/image-report.json \
                      $IMAGE:$BUILD_NUMBER
                '''
            }
        }

        stage('Deploy') {
            steps {
                sh '''
                    echo "Starting Docker Container"

                    docker rm -f $CONTAINER || true

                    docker run -d \
                      --name $CONTAINER \
                      -p 5000:5000 \
                      $IMAGE:$BUILD_NUMBER

                    sleep 5

                    echo "Testing Application"

                    curl --fail http://localhost:5000/

                    curl --fail http://localhost:5000/health
                '''
            }
        }

        stage('Execute Tests') {
            steps {
                sh '''
                    echo "Installing Python Dependencies"

                    python3 -m venv .venv

                    .venv/bin/pip install -r reqs.txt

                    echo "Running Unit Tests"

                    .venv/bin/pytest -v \
                      --junitxml=reports/test-results.xml
                '''
            }
        }

        stage('Push') {
            steps {
                withCredentials([
                    usernamePassword(
                        credentialsId: 'dockerhub-creds',
                        usernameVariable: 'DOCKERHUB_USER',
                        passwordVariable: 'DOCKERHUB_TOKEN'
                    )
                ]) {
                    sh '''
                        set +x

                        export DOCKER_CONFIG=$(mktemp -d)

                        trap 'docker logout >/dev/null 2>&1 || true; rm -rf "$DOCKER_CONFIG"' EXIT

                        echo "Logging into DockerHub"

                        echo "$DOCKERHUB_TOKEN" | docker login \
                          -u "$DOCKERHUB_USER" --password-stdin

                        echo "Tagging Image"

                        docker tag $IMAGE:$BUILD_NUMBER \
                          $DOCKERHUB_USER/$IMAGE:$BUILD_NUMBER

                        docker tag $IMAGE:$BUILD_NUMBER \
                          $DOCKERHUB_USER/$IMAGE:latest

                        echo "Pushing Image"

                        docker push $DOCKERHUB_USER/$IMAGE:$BUILD_NUMBER

                        docker push $DOCKERHUB_USER/$IMAGE:latest

                        echo "DockerHub Push Completed"
                    '''
                }
            }
        }
    }

    post {
        always {
            echo "Archiving Scan and Test Reports"

            junit allowEmptyResults: true,
                  testResults: 'reports/test-results.xml'

            archiveArtifacts(
                artifacts: 'reports/*',
                allowEmptyArchive: true
            )

            sh 'docker rm -f $CONTAINER || true'
        }

        success {
            echo "Pipeline completed successfully!"
        }

        failure {
            echo "Pipeline failed. Check Console Output."
        }
    }
}
