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

## TP6 — Conteneurs Docker

Docker Compose construit une API FastAPI et une interface Streamlit séparées.
Sous PowerShell, lancez-les avec :

```powershell
docker compose up --build
```

L'interface est disponible sur `http://localhost:8501`, l'API sur
`http://localhost:8000` et sa documentation sur `http://localhost:8000/docs`.
Le modèle de démonstration est produit pendant le build. Pour utiliser un autre
modèle, définissez `MODEL_PATH` vers un fichier accessible par le conteneur API.
Vérifiez le déploiement avec `python scripts\smoke_test.py`.

Le serveur MLflow facultatif s'active avec
`docker compose --profile mlflow up --build`.

## TP7 — RAG local

Le service RAG indexe les fichiers Markdown et texte de `data/knowledge` dans
ChromaDB, puis utilise Ollama pour les embeddings et les réponses. Démarrez
Ollama avec `docker compose --profile rag up --build -d`, puis téléchargez les
modèles requis :

```powershell
docker compose exec ollama ollama pull nomic-embed-text
docker compose exec ollama ollama pull llama3.2
Invoke-RestMethod -Method Post http://localhost:8000/rag/index
```

Posez ensuite une question avec `POST /rag/ask` (JSON : `{"question":"..."}`).
Les citations retournées sont limitées aux identifiants de passages retrouvés.
Le jeu d'évaluation d'exemple est `data/rag_eval.jsonl` ; après indexation,
lancez `python scripts\evaluate_rag.py`.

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
