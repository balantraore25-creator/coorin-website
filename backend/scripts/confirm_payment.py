"""
Confirme un paiement reçu (virement, mobile money...) : le paiement passe à « paid »
et la personne est inscrite au cours.

    docker compose exec api python -m scripts.confirm_payment --list
    docker compose exec api python -m scripts.confirm_payment <payment_id>

Avec un prestataire de paiement en ligne, appelle plutôt confirm_payment() depuis son webhook.
"""

import asyncio
import sys

from app.core.database import close_database, payments_collection
from app.services.common import to_list
from app.services.payment_service import confirm_payment


async def main(args: list[str]) -> int:
    try:
        if args == ["--list"]:
            pending = await to_list(payments_collection.find({"status": "pending"}).sort("created_at", 1))
            if not pending:
                print("Aucun paiement en attente.")
            for p in pending:
                print(f"{p['_id']}  {p['amount']:>10}  {p['method']:<14} user={p['user_id']} course={p['course_id']}")
            return 0

        if len(args) != 1:
            print("Usage : python -m scripts.confirm_payment --list | <payment_id>")
            return 2

        payment = await confirm_payment(args[0])
        print(f"Paiement {payment['id']} : {payment['status']}. La personne est inscrite au cours.")
        return 0
    finally:
        await close_database()


if __name__ == "__main__":
    sys.exit(asyncio.run(main(sys.argv[1:])))
