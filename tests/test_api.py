
import asyncio
import unittest
import uuid
from unittest.mock import patch

import main
from database import SessionLocal
from models import User, WishList
from schemas import WishListCreate
from crud import create_wishlist


class TestAPI(unittest.TestCase):

    def test_health_without_external_services(self):
        with patch.object(main.redis_client, "ping", return_value=True):
            result = asyncio.run(main.health_check())

        self.assertEqual(result["status"], "healthy")
        self.assertEqual(result["redis"], "healthy")
        self.assertIn("timestamp", result)

    def test_postgresql_create_and_read_wishlist(self):
        db = SessionLocal()
        email = f"ci-test-{uuid.uuid4().hex}@example.com"
        user = None

        try:
            user = User(
                email=email,
                full_name="CI Test User",
                hashed_password="test-password"
            )
            db.add(user)
            db.commit()
            db.refresh(user)

            wishlist = create_wishlist(
                db,
                WishListCreate(
                    title="CI PostgreSQL Test",
                    description="Test database write and read"
                ),
                user.id
            )

            saved = db.query(WishList).filter(
                WishList.id == wishlist.id
            ).first()

            self.assertIsNotNone(saved)
            self.assertEqual(saved.title, "CI PostgreSQL Test")
            self.assertEqual(saved.user_id, user.id)

        finally:
            if user is not None:
                db.query(WishList).filter(
                    WishList.user_id == user.id
                ).delete(synchronize_session=False)

                db.query(User).filter(
                    User.id == user.id
                ).delete(synchronize_session=False)

                db.commit()

            db.close()


if __name__ == "__main__":
    unittest.main()
