# Guide de réalisation des TP6 et TP7

Ce guide décrit l'application du dépôt et les commandes PowerShell pour la
réaliser. Les sorties et durées doivent être relevées sur le poste qui exécute
le TP. Les exemples du cours ne sont pas des mesures de votre poste.

## Préparer l'environnement

Depuis la racine du dépôt, avec Python 3.11 et Docker Desktop en mode Linux :

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python --version
pip install -r requirements-runtime.txt -r requirements-dev.txt
Copy-Item .env.example .env
docker run --rm hello-world
docker compose version
```

`models\sentiment.joblib` est produit au premier `docker compose up` par le
service ponctuel `model-init`. Pour lancer l'API directement avec Python :

```powershell
python src\make_demo.py
python src\train.py
python -m uvicorn api.main:app --reload
```

## TP6 : image et services Compose

```powershell
docker compose config
docker compose up -d --build --wait
docker compose ps
docker compose logs api
python scripts\smoke_test.py
python -m pytest -q
```

`model-init` entraîne le modèle dans le dossier local `models`. Le service API
monte ce dossier sur `/models` en lecture seule. Le Dockerfile sépare
l'installation des paquets (`builder`) des images d'exécution (`api` et `ui`),
épingle l'image Python, utilise l'UID 10001, configure un `HEALTHCHECK` et
écoute sur `0.0.0.0`. L'interface utilise `http://api:8000` dans le réseau
Compose.

Mesures à noter dans le compte rendu : versions de Docker/Compose, durée du
premier build et d'un rebuild, taille des images, état `healthy`, résultat du
test de réception et dernière ligne de pytest. Ne jamais copier `.env` dans le
rapport.

MLflow est facultatif :

```powershell
docker compose --profile tracking up -d mlflow
docker compose --profile tracking ps
docker compose --profile tracking down
```

Pour arrêter l'application, exécuter `docker compose down`. Ajouter `-v` retire
aussi les volumes nommés et leurs données.

## TP7 : RAG local

Lancer Ollama et l'application, puis télécharger les modèles dans le conteneur
Ollama une seule fois :

```powershell
docker compose --profile rag up -d --build --wait
docker compose exec ollama ollama pull nomic-embed-text
docker compose exec ollama ollama pull llama3.2
Invoke-RestMethod -Method Post http://localhost:8000/rag/index
```

Interroger l'API :

```powershell
$body = @{ question = 'Quel endpoint classe un avis ?' } | ConvertTo-Json
Invoke-RestMethod -Uri http://localhost:8000/rag/ask `
  -Method Post -ContentType 'application/json' -Body $body
```

Les documents Markdown et texte sont lus depuis `data\knowledge`, découpés en
passages puis stockés dans ChromaDB. Ollama produit les vecteurs et la réponse.
Le prompt traite le corpus comme une donnée non fiable. Le serveur conserve
uniquement les identifiants de citation présents dans les passages retrouvés.
Après modification, ajout ou suppression d'un document, relancer
`POST /rag/index`.

Lancer l'évaluation fournie après l'indexation :

```powershell
python scripts\evaluate_rag.py
```

Ce jeu d'exemple mesure la présence des mots-clés attendus et le taux de
réponses avec citations vérifiées. Il s'agit d'un exercice de démonstration,
pas d'une mesure de vérité générale ou d'une garantie d'absence d'hallucination.

## Questions de compréhension

1. **Où tourne le modèle de langage ?** Dans le service Ollama du profil `rag`.
   Les requêtes RAG de l'API sont envoyées au nom Compose `ollama`; aucune clé
   de fournisseur hébergé n'est nécessaire.
2. **Que vérifie la validation ?** Pydantic vérifie la forme de la requête et
   de la réponse HTTP. La vérification des citations contrôle que l'identifiant
   cité vient d'un passage récupéré. Cela ne prouve pas à lui seul que chaque
   phrase de la réponse est vraie.
3. **À quoi sert le seuil d'abstention du classifieur ?** Le classifieur renvoie
   `INDETERMINE` sous le seuil de confiance de 0,60 ; le RAG actuel n'a pas de
   seuil de similarité configuré et ne doit pas être présenté comme s'il en
   avait un.
4. **Que protège le prompt contre une injection ?** Il demande explicitement
   de traiter les documents comme des données et d'ignorer les instructions
   qu'ils contiennent. Il faut aussi contrôler qui peut ajouter des fichiers au
   corpus ; le prompt seul ne neutralise pas toutes les injections.
5. **Quelles données restent locales ?** Le code envoie la question et les
   passages à Ollama via le réseau privé Docker, et ChromaDB conserve l'index
   dans un volume local. Pour une garantie réseau stricte, il faut aussi
   restreindre les sorties réseau au niveau de l'hôte.
