# Pomodoro Web App - Architecture Proposal

## Objectif
Créer une application de minuterie Pomodoro avec Flask en backend et HTML/CSS/JavaScript en frontend, en favorisant la testabilité, la maintenabilité et l’évolutivité.

## Structure de projet
- `1.pomodoro/`
  - `app.py`
  - `requirements.txt`
  - `templates/index.html`
  - `static/css/style.css`
  - `static/js/pomodoro.js`
  - `models.py` (optionnel)
  - `data/pomodoro.db` (SQLite, optionnel)
  - `pomodoro/core.py` (logique métier testable)
  - `storage/sqlite_repo.py`, `storage/memory_repo.py`

## Backend Flask
Routes principales :
- `GET /` : rendu de la page principale
- `GET /api/state` : état de la session + statistiques
- `POST /api/session` : enregistrement d’une session terminée
- `GET /api/history` : historique des sessions
- `POST /api/settings` : mise à jour des durées personnalisées

Architecture recommandée :
- `app.py` : API et endpoints
- `core.py` : `PomodoroTimer`, `State`, `SessionTracker`, `StatsCalculator`
- `repository` abstrait : `SessionRepository` pour découpler stockage
- `sqlite_repo.py` : implémentation réelle, `memory_repo.py` pour tests

## Frontend
- `index.html` : template principal avec structure de la maquette
- `style.css` : design visuel (cercle progressif, boutons, panneau de stats)
- `pomodoro.js` : logique client
  - État local : `mode`, `remaining`, `running`, `cycles`
  - `start()`, `reset()`, `tick()`
  - transitions de session : work → short break / long break
  - affichage dynamique d’un cercle de progression
  - synchronisation avec API (statistiques, historique)
  - fallback localStorage pour robustesse offline

## Testabilité
- logique métier isolée dans `pomodoro/core.py` pour tests unitaires pures
- abstraction du stockage pour mocks/stubs
- tests de l’API via Flask test client (`pytest`) 
- tests du JS splittés en fonctions pures (`calculateNextMode`, `formatTime`, `updateProgress`) et tests éventuels via Jest/playwright

## Session, statistiques et persistance
- `Session` : start, end, mode, duration, completed
- `DailyStat` : date, sessions_completed, focused_minutes
- calculs de stats dans backend : `get_today_stats()` et `get_history()`

## Détails UI fun (sombrero)
- ajouter un élément visuel “sombrero” sur le cercle de timer, par exemple une SVG / icône positionnée au-dessus du compteur
- animation surprise quand la musique étrange se déclenche : sombrero qui tourne ou rebondit
- option “mode fiesta” dans `settings` pour activer/désactiver l’affichage de sombrero

## Améliorations futures
- gestion d’utilisateur (Flask-Login)
- données synchronisées en temps réel (WebSocket)
- comportement mobile + dark mode
- visualisation avancée (graphiques Chart.js)
- notifications système (Web Notifications)
