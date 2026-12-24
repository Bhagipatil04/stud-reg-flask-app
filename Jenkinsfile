pipeline {
    agent any

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Deploy Flask App') {
            steps {
                sh 'chmod +x deploy.sh && ./deploy.sh'
            }
        }
    }

    post {
        success {
            echo 'Flask Student Registration App deployed successfully.'
        }
        failure {
            echo 'Deployment failed. Check app.log in the Jenkins workspace.'
        }
    }
}
