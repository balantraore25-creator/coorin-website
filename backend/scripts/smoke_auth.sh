#!/usr/bin/env bash
# Test manuel du parcours : inscription, connexion, session, refresh, déconnexion.
#
#   cd backend && bash scripts/smoke_auth.sh
#   BASE=https://mon-domaine/api EMAIL=moi@exemple.com bash scripts/smoke_auth.sh
#   SLOW=1 bash scripts/smoke_auth.sh      # ajoute le test de réutilisation (attend 21 s)
#
# Limite de débit : 5 connexions / 5 minutes par IP. Après quelques essais rapprochés,
# patiente ou vide les clés Redis `rl:*`.
set -u

BASE="${BASE:-http://localhost:8000/api}"
EMAIL="${EMAIL:-smoke.test@example.com}"
PASSWORD="${PASSWORD:-Str0ng!Pass}"
NAME="${NAME:-smoketest}"

JAR="$(mktemp)"
BODY="$(mktemp)"
trap 'rm -f "$JAR" "$BODY"' EXIT

FAILS=0
ok()   { echo "  OK      $1"; }
fail() { echo "  ÉCHEC   $1"; FAILS=$((FAILS + 1)); }

# call METHOD URL [données JSON] -> code HTTP ; le corps est dans $BODY
call() {
  local method="$1" path="$2" data="${3:-}"
  if [ -n "$data" ]; then
    curl -s -o "$BODY" -w '%{http_code}' -X "$method" -b "$JAR" -c "$JAR" \
      -H 'Content-Type: application/json' -d "$data" "$BASE$path"
  else
    curl -s -o "$BODY" -w '%{http_code}' -X "$method" -b "$JAR" -c "$JAR" "$BASE$path"
  fi
}

# call_with_cookie "nom=valeur" METHOD URL : envoie un cookie précis, sans toucher au jar
call_with_cookie() {
  curl -s -o "$BODY" -w '%{http_code}' -X "$2" -H "Cookie: $1" "$BASE$3"
}

expect() { # expect "description" code_attendu code_obtenu
  if [ "$2" = "$3" ]; then ok "$1 (HTTP $3)"; else fail "$1 : attendu $2, obtenu $3 -> $(head -c 200 "$BODY")"; fi
}

cookie() { awk -v n="$1" '$6 == n {print $7}' "$JAR" | tail -1; }

echo "1. Inscription"
code=$(call POST /auth/register "{\"username\":\"$NAME\",\"email\":\"$EMAIL\",\"password\":\"$PASSWORD\"}")
if [ "$code" = "201" ] || [ "$code" = "409" ]; then ok "compte prêt (HTTP $code)"; else fail "inscription : HTTP $code -> $(head -c 200 "$BODY")"; fi

echo "2. Visiteur anonyme"
code=$(call GET /auth/session)
expect "session sans cookie" 200 "$code"
grep -q '"user":null' "$BODY" && ok "user vaut null, aucune erreur 401" || fail "user devrait valoir null"

echo "3. Connexion"
code=$(call POST /auth/login "{\"email\":\"$EMAIL\",\"password\":\"mauvais-Mot2Passe!\"}")
expect "mauvais mot de passe refusé" 401 "$code"
code=$(call POST /auth/login "{\"email\":\"$EMAIL\",\"password\":\"$PASSWORD\"}")
expect "connexion" 200 "$code"
grep -q 'tokens\|access_token\|refresh_token' "$BODY" && fail "les tokens ne doivent pas apparaître dans le JSON" || ok "aucun token dans la réponse JSON"
[ -n "$(cookie access_token)" ] && [ -n "$(cookie refresh_token)" ] && ok "cookies access_token et refresh_token posés" || fail "cookies absents"

echo "4. Session ouverte"
code=$(call GET /auth/session)
expect "session avec cookies" 200 "$code"
grep -q "\"email\":\"$EMAIL\"" "$BODY" && ok "l'utilisateur est renvoyé" || fail "utilisateur absent de la réponse"
code=$(call GET /auth/me)
expect "/auth/me" 200 "$code"

echo "5. Refresh"
OLD_REFRESH="$(cookie refresh_token)"
OLD_ACCESS="$(cookie access_token)"
code=$(call POST /auth/refresh)
expect "refresh" 200 "$code"
NEW_REFRESH="$(cookie refresh_token)"
[ -n "$NEW_REFRESH" ] && [ "$NEW_REFRESH" != "$OLD_REFRESH" ] && ok "le refresh token a changé (rotation)" || fail "le refresh token n'a pas tourné"
grep -q 'refresh_token\|access_token' "$BODY" && fail "tokens dans le JSON du refresh" || ok "aucun token dans la réponse JSON"

echo "6. Ancien refresh token rejoué dans la fenêtre de grâce (20 s)"
code=$(call_with_cookie "refresh_token=$OLD_REFRESH" POST /auth/refresh)
expect "second onglet simultané accepté" 200 "$code"
code=$(call GET /auth/me)
expect "la session courante reste valide" 200 "$code"

if [ "${SLOW:-0}" = "1" ]; then
  echo "7. Réutilisation après la fenêtre de grâce (attente 21 s)"
  sleep 21
  code=$(call_with_cookie "refresh_token=$OLD_REFRESH" POST /auth/refresh)
  expect "ancien token refusé" 401 "$code"
  code=$(call GET /auth/me)
  expect "session coupée par précaution" 401 "$code"
  echo "  (la session a été révoquée : relance le script pour un nouveau parcours)"
  [ "$FAILS" -eq 0 ] && echo "TOUT EST OK" || echo "$FAILS échec(s)"
  exit "$FAILS"
fi

echo "7. Déconnexion"
ACCESS_BEFORE_LOGOUT="$(cookie access_token)"
REFRESH_BEFORE_LOGOUT="$(cookie refresh_token)"
code=$(call POST /auth/logout)
expect "logout" 200 "$code"
code=$(call GET /auth/session)
expect "session après logout" 200 "$code"
grep -q '"user":null' "$BODY" && ok "les cookies sont supprimés (user = null)" || fail "la session devrait être fermée"

echo "8. Révocation côté serveur"
code=$(call_with_cookie "access_token=$ACCESS_BEFORE_LOGOUT" GET /auth/me)
expect "un access token copié avant la déconnexion ne marche plus" 401 "$code"
code=$(call_with_cookie "refresh_token=$REFRESH_BEFORE_LOGOUT" POST /auth/refresh)
expect "un refresh token copié avant la déconnexion ne marche plus" 401 "$code"
code=$(call POST /auth/logout)
expect "logout sans session ne plante pas" 200 "$code"

echo
[ "$FAILS" -eq 0 ] && echo "TOUT EST OK" || echo "$FAILS échec(s)"
exit "$FAILS"
