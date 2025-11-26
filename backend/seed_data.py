"""Seed script to populate database with test data"""
from sqlmodel import Session
from app.database import engine, create_db_and_tables
from app.models import User, T0Model


def seed_database():
    """Create test users and T0 models"""
    print("Creating database tables...")
    create_db_and_tables()

    with Session(engine) as session:
        # Check if data already exists
        existing_user = session.query(User).filter(User.email == "test@example.com").first()
        if existing_user:
            print("Test data already exists. Skipping seed.")
            return

        # Create test users
        user1 = User(
            email="test@example.com",
            full_name="Test User",
            is_active=True,
        )
        user2 = User(
            email="john.doe@example.com",
            full_name="John Doe",
            is_active=True,
        )

        session.add(user1)
        session.add(user2)
        session.commit()
        session.refresh(user1)
        session.refresh(user2)

        print(f"Created user: {user1.email} (ID: {user1.id})")
        print(f"Created user: {user2.email} (ID: {user2.id})")

        # Create baseline T0 models
        t0_model1 = T0Model(
            user_id=user1.id,
            model_url="https://mock-s3-bucket.s3.amazonaws.com/baselines/user1/t0_model.obj",
            metadata={
                "captured_date": "2025-11-01",
                "scanner_device": "IntraOral Scanner X1",
                "resolution": "0.1mm",
            },
            is_active=True,
        )

        session.add(t0_model1)
        session.commit()
        session.refresh(t0_model1)

        print(f"Created T0 model for user {user1.id} (ID: {t0_model1.id})")

        print("\nSeed data created successfully!")
        print("\nYou can now:")
        print("1. Initialize a scan: POST /api/v1/scan/init")
        print("2. Trigger processing: POST /api/v1/scan/trigger")
        print("3. Check status: GET /api/v1/scan/{scan_id}")


if __name__ == "__main__":
    seed_database()
