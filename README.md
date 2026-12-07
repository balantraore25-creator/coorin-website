# Sira Mathlab : plateforme de cours et de quiz (FARM)

React + TypeScript + Chakra UI v3 · FastAPI · MongoDB · Redis · Caddy (HTTPS automatique)

## Architecture

```
Internet ──443──▶ Caddy (conteneur web) ──┬─ /            fichiers du frontend (cache long sur /assets)
                                          └─ /api/*  ──▶ FastAPI (conteneur api, réseau interne)
                                                          ├─ MongoDB  (utilisateur limité à sa base)
                                                          └─ Redis    (sessions, refresh tokens, limitation de débit)
```

Seul Caddy est exposé. L'API, MongoDB et Redis ne sont joignables que depuis le réseau Docker.
Frontend et API partagent le même domaine : pas de CORS, et les cookies `httpOnly` fonctionnent
sans réglage supplémentaire.

```
.
├── backend/
│   ├── app/
│   │   ├── main.py                 fabrique de l'application (docs désactivées en production)
│   │   ├── core/                   config, database, redis, security, permissions, lifespan,
│   │   │                           rate_limit, logging, middleware, errors
│   │   ├── routes/                 auth, users, courses, modules, lessons, quizzes, questions,
│   │   │                           attempts, enrollments, progress, certificates, payments, health
│   │   ├── schemas/                base, auth, user, course, module, lesson, quiz, quiz_attempt,
│   │   │                           question, enrollment, certificate, payment
│   │   └── services/               auth, user, course, module, lesson, quiz, question, quiz_grading,
│   │                               enrollment, progress, lesson_progress, certificate, payment,
│   │                               + access_service (droits), content_cleanup (cascade), grading (note)
│   ├── scripts/                    create_admin, migrate_v1, confirm_payment, check_imports
│   ├── tests/                      tests d'intégration (MongoDB et Redis réels)
│   └── Dockerfile, requirements*.txt, pyproject.toml
├── frontend/
│   ├── src/                        features/ (auth, courses, lessons, quizzes...), components/, app/
│   └── Dockerfile, Caddyfile, vite.config.ts, tsconfig.json, eslint.config.js, package.json
├── deploy/mongo/init-app-user.js   crée l'utilisateur MongoDB de l'API
├── scripts/backup.sh               sauvegarde compressée avec rotation
├── docker-compose.yml              production
├── docker-compose.dev.yml          MongoDB + Redis pour le développement
└── .github/workflows/ci.yml        lint, types, tests, build, images Docker
```

## Développement

```bash
docker compose -f docker-compose.dev.yml up -d          # MongoDB + Redis
cd backend && pip install -r requirements-dev.txt
cp .env.example .env                                    # puis éditer
uvicorn app.main:app --reload                           # http://localhost:8000/api/docs
cd ../frontend && npm ci && npm run dev                 # http://localhost:5173 (proxy /api)
```

Tests : `cd backend && pytest` (MongoDB et Redis doivent tourner) · `cd frontend && npm test`.
Le frontend suppose que `src/components/ui/` (généré par `npx @chakra-ui/cli snippet add`)
est commité dans le dépôt.

## Premier déploiement

Prérequis : un serveur avec Docker, un nom de domaine pointant vers lui, les ports 80 et 443 ouverts.

```bash
cp .env.example .env && nano .env            # remplir TOUTES les valeurs (voir les commentaires)
docker compose build
docker compose up -d mongo redis

# Base existante ? Simulation puis application (e-mails en minuscules, rapport des doublons)
docker compose run --rm api python -m scripts.migrate_v1
docker compose run --rm api python -m scripts.migrate_v1 --apply

docker compose up -d
docker compose exec api python -m scripts.create_admin admin@exemple.com admin
curl -fsS https://VOTRE_DOMAINE/api/health   # {"status":"ok","mongo":true,"redis":true}
```

L'inscription publique ne crée que des étudiants : le premier administrateur se crée avec le
script ci-dessus, puis promeut les formateurs depuis l'interface (Utilisateurs).

L'API refuse de démarrer en production si `COOKIE_SECURE` est désactivé, si `ALLOWED_HOSTS` ou
`CORS_ORIGINS` contient `*`, ou si `REDIS_PASSWORD` est vide.

## Exploitation

| Tâche | Commande |
|---|---|
| Logs de l'API (JSON, un événement par ligne) | `docker compose logs -f api` |
| Mise à jour | `git pull && docker compose build && docker compose up -d` |
| Sauvegarde | `./scripts/backup.sh` (cron conseillé : chaque nuit) |
| Restauration | voir le bas de `scripts/backup.sh` |
| État des services | `docker compose ps` (les healthchecks sont intégrés) |

Chaque requête porte un `X-Request-ID` repris dans les logs : un utilisateur qui signale une erreur
500 peut vous donner cet identifiant. Testez la restauration d'une sauvegarde AVANT d'en avoir besoin.

## Règles métier implémentées côté serveur

- **Cours** : créé en brouillon (inactif) ; le public ne voit que les cours actifs, le formateur voit aussi les siens,
  l'administrateur voit tout. Un formateur ne modifie que ses propres cours, modules, leçons, quiz et questions.
  Un cours qui a des inscrits ne peut pas être supprimé (on le désactive).
- **Contenu** : la liste des leçons n'expose que titres et durées ; le contenu, les quiz et les questions
  sont réservés aux inscrits, au formateur propriétaire et aux administrateurs.
- **Quiz** : correction faite par le serveur (`services/grading.py`), nombre de tentatives limité par
  `max_attempts`, bonnes réponses jamais envoyées aux étudiants.
- **Fin de cours** : toutes les leçons terminées ET tous les quiz actifs réussis, alors l'attestation est
  délivrée automatiquement (numéro `SM-ANNÉE-XXXXXXXX`, vérifiable publiquement sur `/api/certificates/verify/{numéro}`).
- **Comptes** : le dernier administrateur actif ne peut être ni supprimé, ni rétrogradé, ni désactivé ;
  désactiver, supprimer ou changer le rôle d'un compte coupe ses sessions.

## Paiements : confirmation manuelle

Sans prestataire en ligne, `POST /api/payments/` crée un paiement « pending » (montant lu dans le prix du cours).
Quand l'argent est reçu, un administrateur le confirme, ce qui inscrit la personne au cours :

```bash
docker compose exec api python -m scripts.confirm_payment --list
docker compose exec api python -m scripts.confirm_payment <payment_id>
```

La route `POST /api/payments/{id}/confirm` (administrateur) fait la même chose ; pour un prestataire,
appelle `confirm_payment()` depuis son webhook après avoir vérifié la signature.

## Hypothèses à vérifier sur tes données

Les services sont écrits pour une base où :

1. `_id` est un `ObjectId` et les références (`module_id`, `course_id`, `user_id`, `quiz_id`...) sont des **chaînes** ;
2. `lesson_progress` contient un document par `(enrollment_id, lesson_id)` ;
3. les questions stockent `created_at` en texte ISO (le schéma `QuestionResponse` l'exige).

Si tes données existantes diffèrent (références en `ObjectId`, par exemple), convertis-les avant le premier démarrage.
Autres points : `PAYMENT_METHODS` (frontend) doit correspondre aux moyens de paiement réels ;
`bcrypt` est limité à `<5` à cause de passlib (voir requirements).

## Hors périmètre de cette livraison

- Prestataire de paiement en ligne (webhook, remboursement) et écran d'administration des paiements.
- E-mails (vérification, mot de passe oublié) : les schémas existent, pas les routes.
- Interface formateur pour créer modules, leçons, quiz et questions (les API existent).
- Limite de temps des quiz (`time_limit` est enregistré mais pas imposé : il faudrait un départ de tentative).

## Liste de contrôle avant ouverture au public

- [ ] `.env` absent de Git (`git log --all -- .env` ne renvoie rien), secrets générés aléatoirement
- [ ] Tests backend et frontend verts en CI
- [ ] `docker compose ps` : tous les services « healthy »
- [ ] HTTPS valide, redirection HTTP vers HTTPS (automatique avec Caddy)
- [ ] Un compte étudiant ne peut ni créer de cours, ni lire un autre utilisateur (couvert par les tests)
- [ ] `/api/docs` renvoie 404 en production
- [ ] Sauvegarde nocturne planifiée ET restauration testée
- [ ] Pare-feu : seuls 22, 80 et 443 ouverts
- [ ] Mises à jour de sécurité du serveur et des images (`docker compose pull && build --pull`)
