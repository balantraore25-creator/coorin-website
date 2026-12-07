// Exécuté une seule fois, à la création du volume MongoDB.
// L'API se connecte avec cet utilisateur limité à sa base, jamais avec le compte root.
db = db.getSiblingDB(process.env.DATABASE_NAME)
db.createUser({
  user: process.env.MONGO_APP_USER,
  pwd: process.env.MONGO_APP_PASSWORD,
  roles: [{ role: "readWrite", db: process.env.DATABASE_NAME }],
})
