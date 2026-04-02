# Pomodoro Web App - Features

## 1. Fonctionnalités de base Pomodoro
- UI principale avec cercle de progression, minuterie centrale, labels de mode.
- Boutons : Démarrer, Pause, Réinitialiser.
- Modes de session : Travail, Petite Pause, Grande Pause.
- Durées par défaut : 25 min / 5 min / 15 min (configurables).
- Logique timer côté client : tick, démarrage, pause, reset.
- Transitions automatiques : work -> short break -> work -> long break.
- État local : `mode`, `remaining`, `running`, `cycleCount`.

## 2. Backend API Flask
- `GET /` : page principale.
- `GET /api/state` : état du timer + statistiques du jour.
- `POST /api/session` : enregistre session terminée (type, durée, timestamp).
- `GET /api/history` : récupère historique des sessions.
- `POST /api/settings` : sauvegarde paramètres utilisateur (durée, mode fiesta, etc.).

## 3. Gestion des données
- Stockage de base : session (start, end, mode, duration, completed).
- Statistiques journalières : nombre de sessions, minutes focus.
- Historique des sessions (7 derniers, 1 mois, etc.).
- Calculs backend : `get_today_stats()`, `get_history()`.
- Support de stockage : repository abstrait + SQLite pour prod / mémoire pour tests.

## 4. Testabilité
- Séparer logique métier dans un module `pomodoro/core.py`.
- Classes/fonctions testables : `PomodoroTimer`, `State`, `SessionTracker`, `StatsCalculator`.
- Fixture pytest pour timer et repository mémoire.
- Tests d’API Flask avec client de test.
- Tests JS avec fonctions pures (`calculateNextMode`, `formatTime`, etc.).

## 5. Fonctionnalités "twist" musicale
- Déclencheur aléatoire de chanson étrange (ex. 10% à la fin d’une session, ou tous les 3 cycles).
- Lecture audio dans UI (`static/audio/strange_song.mp3`).
- Indicateur visuel : toast + animation du cercle.
- Option utilisateur : Activer / désactiver musique étrange.
- Cooldown : une chanson max par heure.
- Stockage du compteur de triggers dans l’historique si souhaité.

## 6. Fonctionnalités sombero
- Ajout d’un sombrero visuel au-dessus du timer.
- Animation du sombrero pour mode fiesta / chanson étrange.
- Option “mode fiesta” pour activer le sombrero et les effets.

## 7. UX / UI / Accessibilité
- Style responsive (mobile + desktop).
- Polices et couleurs conformes à la maquette.
- Support du dark mode en option.
- Notifications Web pour fin de session / pause.

## 8. Améliorations futures
- Authentification (Flask-Login) et multi-utilisateur.
- Visualisation avancée avec graphiques (Chart.js).
- Synchronisation multi-onglets / appareil (WebSocket, localStorage).
- Export CSV de l’historique.
- Ajout de profils de temps alternatifs (Pomodoro, 52/17, etc.).
