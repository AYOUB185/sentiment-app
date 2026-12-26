# sentiment-app : dépôt du binôme

Application fil rouge du cours *Développement et déploiement d'applications intelligentes*.
Ce dépôt grandit chaque semaine ; la semaine 1 met en place le cadrage et l'environnement.

## Installation (3 commandes)

```bash
python -m venv .venv
source .venv/bin/activate        # Windows PowerShell : .venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Vérifier son installation

```bash
python scripts/check_setup.py    # diagnostic lisible : versions, dossiers, Git
pytest -q                        # mêmes vérifications sous forme de tests
```

La démarche complète de test, étape par étape, est dans `TESTS.md`.

## TP6 : Docker Compose

Utilisez Docker Desktop en mode conteneurs Linux. Dans PowerShell, depuis la
racine du dépôt :

```powershell
Copy-Item .env.example .env
docker compose config
docker compose up -d --build --wait
docker compose ps
python scripts\smoke_test.py
```

Compose construit l'API FastAPI et l'interface Streamlit. Le service ponctuel
`model-init` entraîne le modèle de démonstration dans `models\sentiment.joblib`;
l'API le monte ensuite en lecture seule. L'API écoute sur `0.0.0.0:8000` dans
son conteneur et l'interface l'appelle par `http://api:8000`.

- Interface : `http://localhost:8501`
- API et documentation : `http://localhost:8000` et `/docs`
- Santé : `http://localhost:8000/health`
- MLflow facultatif : `docker compose --profile tracking up -d mlflow`

Le Dockerfile utilise une étape `builder` pour installer les dépendances, puis
des images d'exécution distinctes pour l'API et l'interface. Le processus de
chaque conteneur tourne sous l'utilisateur `appuser` (UID 10001).

Arrêt normal : `docker compose down`. Pour retirer aussi les données Chroma,
Ollama et MLflow : `docker compose down -v`.

## TP7 : RAG local

Le service indexe les fichiers `.md` et `.txt` de `data/knowledge` dans
ChromaDB. Ollama fournit localement les embeddings et les réponses. Activez le
profil RAG et téléchargez les deux modèles une première fois :

```powershell
docker compose --profile rag up -d --build --wait
docker compose exec ollama ollama pull nomic-embed-text
docker compose exec ollama ollama pull llama3.2
Invoke-RestMethod -Method Post http://localhost:8000/rag/index
```

Interrogez le corpus avec :

```powershell
Invoke-RestMethod -Method Post -Uri http://localhost:8000/rag/ask `
  -ContentType 'application/json' `
  -Body '{"question":"Quel endpoint permet de classifier un avis ?"}'
```

Le service ne contacte que l'Ollama du réseau Compose. Il renvoie les sources
des passages retrouvés et vérifie que chaque identifiant de citation existe
parmi ces passages. Pour évaluer les questions d'exemple, indexez le corpus,
puis lancez `python scripts\evaluate_rag.py`.

Le guide de commandes, les contrôles et les questions de compte rendu sont dans
[`docs/TP6_TP7.md`](docs/TP6_TP7.md). Les résultats de mesures sont à remplir
depuis votre poste ; les valeurs de référence du cours ne sont pas vos mesures.

## Structure

```text
sentiment-app/
├── README.md
├── TP1-ENONCE.md    # énoncé du TP de la semaine 1
├── TESTS.md         # démarche à suivre pour le test
├── requirements.txt
├── .gitignore
├── data/            # jeux de données (versionnés par DVC à partir de la semaine 7)
├── models/          # modèles entraînés (jamais dans Git)
├── app/             # API FastAPI (semaine 3)
├── ui/              # Streamlit (semaine 5)
├── tests/           # pytest (semaine 1 : tests d'environnement)
├── scripts/         # utilitaires (check_setup, nouveau cas de cadrage)
└── docs/cadrage/    # fiches de cadrage du TP1
```

## Membres du binôme

| Rôle | Nom | Identifiant GitHub | Travail de la semaine 1 |
| --- | --- | --- | --- |
| Membre A | Ayoub Fariat | @AYOUB185 | Cadrage des cas, environnement Python 3.11, vérifications |
| Membre B | *En attente de binôme* | *À compléter* | *Contrôle binôme bloqué (travail individuel)* |
