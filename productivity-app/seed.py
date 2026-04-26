from faker import Faker
from app import create_app
from models import db, User, Note

fake = Faker()

NUM_USERS = 5
NOTES_PER_USER = 8

CATEGORIES = ["work", "personal", "idea", "health", "finance", "general"]


def seed():
    app = create_app()

    with app.app_context():
        print("Dropping existing tables...")
        db.drop_all()
        db.create_all()
        print("Tables recreated.")

        users = []

        for i in range(NUM_USERS):
            username = fake.unique.user_name()
            email = fake.unique.email()
            password = "password123"

            user = User(username=username, email=email)
            user.password = password
            db.session.add(user)
            users.append(user)

        db.session.commit()
        print(f"Created {NUM_USERS} users.")

        note_count = 0
        for user in users:
            for _ in range(NOTES_PER_USER):
                note = Note(
                    title=fake.sentence(nb_words=5).rstrip("."),
                    content=fake.paragraph(nb_sentences=4),
                    category=fake.random_element(CATEGORIES),
                    user_id=user.id,
                )
                db.session.add(note)
                note_count += 1

        db.session.commit()
        print(f"Created {note_count} notes.")

        print("\n--- Seeded Users (all passwords: 'password123') ---")
        for user in users:
            print(f"  username={user.username!r}  email={user.email!r}")

        print("\nDone!")


if __name__ == "__main__":
    seed()
