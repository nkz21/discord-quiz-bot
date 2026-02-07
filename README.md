# Discord Quiz Battle Royale Bot 🎮

Bot Discord de quiz en mode Battle Royale avec génération de questions par IA (Llama).

## 🚀 Fonctionnalités

- **Mode Battle Royale** : Les joueurs s'affrontent jusqu'à ce qu'il ne reste qu'un seul gagnant
- **Questions générées par IA** : Utilisation de Llama pour créer des questions de culture générale
- **Interface interactive** : Système de boutons Discord pour rejoindre et répondre
- **Éliminations en temps réel** : Les mauvaises réponses éliminent immédiatement
- **Persistance** : Sauvegarde des parties dans PostgreSQL

## 📋 Prérequis

- Python 3.11+
- Docker & Docker Compose
- Ollama avec modèle Llama installé (local ou distant)
- Bot Discord (token depuis [Discord Developer Portal](https://discord.com/developers/applications))

## 🛠️ Installation

####### 1. Cloner le projet #######
```bash
git clone https://github.com/TON_USERNAME/discord-quiz-bot.git
cd discord-quiz-bot



####### 2. Configuration #######
# Infrastructure complète (bot + PostgreSQL + Redis)
docker-compose up -d

# Voir les logs
docker-compose logs -f bot



####### 3. Lancer avec Docker #######
# Infrastructure complète (bot + PostgreSQL + Redis)
docker-compose up -d

# Voir les logs
docker-compose logs -f bot



####### 4. Installation en mode développement #######
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Lancer uniquement la DB
docker-compose up -d postgres redis

# Lancer le bot en local
python src/main.py




####### Utilisation #######
Commandes du Maître du Jeu
/quiz_start : Crée un lobby et attend les joueurs

/quiz_begin : Lance la partie (minimum 2 joueurs)

/quiz_stop : Annule la partie en cours

Déroulement d'une Partie
Le maître du jeu lance /quiz_start

Les joueurs cliquent sur "✅ Rejoindre"

Le maître lance /quiz_begin

Chaque round affiche une question avec 4 réponses (A/B/C/D)

Les joueurs cliquent sur leur réponse

Les mauvaises réponses éliminent les joueurs

Le dernier joueur restant gagne 🏆


####### Architecture #######
src/
├── main.py              # Point d'entrée
├── config/              # Configuration et constantes
├── core/                # Database et bot core
├── services/            # Logique métier (game, llama, players)
├── commands/            # Slash commands Discord
├── views/               # Interfaces avec boutons
├── models/              # Modèles de données
└── utils/               # Outils (logger, embed builder)



####### Cofiguration Avnacée #######

Variables d'environnement
Variable	         Description	                         Défaut
DISCORD_TOKEN	         Token du bot Discord	                 -
DISCORD_GUILD_ID	 ID du serveur Discord	                 -
DATABASE_URL	         URL PostgreSQL	                         postgresql://...
REDIS_URL	         URL Redis	                         redis://redis:6379/0
OLLAMA_HOST	         Hôte Ollama	                         http://localhost:11434
LLAMA_MODEL	         Modèle Llama	                         llama3.2
QUESTION_TIMEOUT	 Temps pour répondre (sec)	         30
MAX_PLAYERS	         Nombre max de joueurs	                 50


####### Ollama Configuration #######

# Installer Ollama (si pas déjà fait)
curl -fsSL https://ollama.com/install.sh | sh

# Télécharger le modèle
ollama pull llama3.2

# Vérifier que Ollama tourne
curl http://localhost:11434/api/tags


####### Monitoring #######

Les logs sont disponibles dans logs/bot.log avec rotation automatique.

# Voir les logs en temps réel
tail -f logs/bot.log

# Logs Docker
docker-compose logs -f


####### Tests #######

# Installer les dépendances de test
pip install pytest pytest-asyncio pytest-cov

# Lancer les tests
pytest tests/ -v

# Avec couverture
pytest --cov=src tests/


#######################


🤝 Contribution
Les contributions sont les bienvenues ! N'hésite pas à ouvrir une issue ou une pull request.

📝 License
MIT License - Voir le fichier LICENSE pour plus de détails.

👨‍💻 Auteur
Créé avec ❤️ pour la communauté Discord

🐛 Bugs Connus
 À documenter au fur et à mesure du développement

📅 Roadmap
 Architecture de base

 Intégration Llama

 Système de lobby

 Logique Battle Royale

 Tests unitaires

 CI/CD GitHub Actions

 Mode multijoueur cross-serveurs

 Classement global

 Thèmes de questions personnalisables




## Commandes Git pour Push

```bash
# 1. Initialiser le repo Git
cd discord-quiz-bot
git init

# 2. Créer les fichiers .gitignore et README.md (ci-dessus)

# 3. Premier commit
git add .
git commit -m "🎮 Initial commit - Discord Quiz Battle Royale Bot

- Structure du projet avec architecture modulaire
- Configuration Docker (PostgreSQL + Redis)
- Fichiers de base (main.py, settings, constants, logger)
- Schema SQL pour la base de données
- Documentation complète dans README"

# 4. Créer le repo sur GitHub
# Va sur https://github.com/new
# Nom du repo : discord-quiz-bot
# Description : Bot Discord de quiz Battle Royale avec IA (Llama)
# Public ou Private selon ton choix
# NE PAS initialiser avec README/gitignore (on a déjà tout)

# 5. Lier et push
git branch -M main
git remote add origin https://github.com/TON_USERNAME/discord-quiz-bot.git
git push -u origin main

# 6. Push futurs (après modifications)
git add .
git commit -m "✨ feat: description de ta modification"
git push


#########

# Types de commits
git commit -m "✨ feat: nouvelle fonctionnalité"
git commit -m "🐛 fix: correction de bug"
git commit -m "📝 docs: mise à jour documentation"
git commit -m "♻️ refactor: refactoring du code"
git commit -m "🎨 style: formatage du code"
git commit -m "✅ test: ajout de tests"
git commit -m "🚀 deploy: déploiement"
git commit -m "🔧 chore: configuration"

# discord-quiz-bot
