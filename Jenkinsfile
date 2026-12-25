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

        stage('Tester le conteneur') {
            steps {
                // démarrer l'image et vérifier que l'API répond vraiment avant de publier
                sh '''
                    docker run -d --name essai-$BUILD_NUMBER trafic-api:$BUILD_NUMBER
                    for i in $(seq 30); do
                        docker exec essai-$BUILD_NUMBER python -c "import urllib.request as u; print(u.urlopen('http://localhost:8000/health').read())" && exit 0
                        sleep 2
                    done
                    docker logs essai-$BUILD_NUMBER
                    exit 1
                '''
            }
            post {
                always { sh 'docker rm -f essai-$BUILD_NUMBER' }
            }
        }

        stage('Publier sur GHCR') {
            when { branch 'develop' }
            steps {
                // withCredentials : injecte le jeton « github-pat » sans l'afficher
                withCredentials([usernamePassword(credentialsId: 'github-pat',
                                                  usernameVariable: 'GH_USER',
                                                  passwordVariable: 'GH_TOKEN')]) {
                    // retry : réessayer si la connexion coupe pendant l'envoi
                    retry(3) {
                        sh '''
                            echo "$GH_TOKEN" | docker login ghcr.io -u "$GH_USER" --password-stdin
                            IMAGE=ghcr.io/$(echo "$GH_USER" | tr A-Z a-z)/trafic-api:jenkins-$BUILD_NUMBER
                            docker tag trafic-api:$BUILD_NUMBER $IMAGE
                            docker push $IMAGE
                        '''
                    }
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
