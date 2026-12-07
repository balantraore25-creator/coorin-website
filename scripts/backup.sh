#!/bin/sh
# Sauvegarde MongoDB compressée, avec rotation.
#   ./scripts/backup.sh            (à lancer depuis la racine du dépôt)
# Exemple de cron (chaque nuit à 2 h 30) :
#   30 2 * * * cd /opt/sira-mathlab && ./scripts/backup.sh >> backups/backup.log 2>&1
set -eu

KEEP_DAYS="${KEEP_DAYS:-14}"
BACKUP_DIR="${BACKUP_DIR:-./backups}"
STAMP="$(date +%Y%m%d-%H%M%S)"

mkdir -p "$BACKUP_DIR"
# shellcheck disable=SC1091
. ./.env

docker compose exec -T mongo mongodump \
  --username "$MONGO_ROOT_USER" --password "$MONGO_ROOT_PASSWORD" \
  --authenticationDatabase admin --db "$DATABASE_NAME" \
  --archive --gzip > "$BACKUP_DIR/mongo-$STAMP.archive.gz"

find "$BACKUP_DIR" -name 'mongo-*.archive.gz' -mtime "+$KEEP_DAYS" -delete
echo "$(date -Iseconds) sauvegarde terminée : mongo-$STAMP.archive.gz"

# Restauration :
#   docker compose exec -T mongo mongorestore --username ... --password ... \
#     --authenticationDatabase admin --archive --gzip --drop < backups/mongo-XXXX.archive.gz
