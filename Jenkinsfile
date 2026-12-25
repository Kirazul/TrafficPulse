// Même pipeline que GitHub Actions, exécuté par notre serveur Jenkins
pipeline {
    agent any

    options {
        timestamps()                  // horodater chaque ligne du journal
        disableConcurrentBuilds()     // jamais deux builds simultanés par branche
    }

    stages {
        stage('Installer') {
            steps {
                sh 'python3 -m venv venv'
                sh 'venv/bin/pip install -r requirements.txt -r requirements-dev.txt'
            }
        }

        stage('Entrainer') {
            steps {
                sh 'venv/bin/python ci/entrainer_ci.py'
            }
        }

        stage('Tests') {
            steps {
                sh 'venv/bin/pytest -v --junitxml=rapport.xml'
            }
            post {
                // publier le rapport même si un test a échoué
                always { junit 'rapport.xml' }
            }
        }

        stage('Image Docker') {
            steps {
                // BUILD_NUMBER : numéro du build, fourni par Jenkins
                sh 'docker build -f docker/Dockerfile -t trafic-api:$BUILD_NUMBER .'
            }
        }

        stage('Publier sur GHCR') {
            when { branch 'develop' }
            steps {
                // withCredentials : injecte le jeton « github-pat » sans l'afficher
                withCredentials([usernamePassword(credentialsId: 'github-pat',
                                                  usernameVariable: 'GH_USER',
                                                  passwordVariable: 'GH_TOKEN')]) {
                    sh '''
                        echo "$GH_TOKEN" | docker login ghcr.io -u "$GH_USER" --password-stdin
                        IMAGE=ghcr.io/$(echo "$GH_USER" | tr A-Z a-z)/trafic-api:jenkins-$BUILD_NUMBER
                        docker tag trafic-api:$BUILD_NUMBER $IMAGE
                        docker push $IMAGE
                    '''
                }
            }
            post {
                always { sh 'docker logout ghcr.io' }
            }
        }
    }

    post {
        success { echo 'Pipeline termine avec succes' }
        failure { echo "Pipeline en echec : ouvrez le journal de l'etape en rouge" }
    }
}
