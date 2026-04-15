import os
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import create_app, db
from app.models import User, Note
from faker import Faker
import random

fake = Faker()

def seed():
    app = create_app()
    with app.app_context():
        db.drop_all()
        db.create_all()

        users = []
        for _ in range(5):
            username = fake.user_name() + str(random.randint(1, 999))
            user = User(username=username)
            user.password = 'password123'
            db.session.add(user)
            users.append(user)
        db.session.commit()

        for user in users:
            for _ in range(random.randint(10, 20)):
                note = Note(
                    title=fake.sentence(nb_words=4),
                    content=fake.paragraph(nb_sentences=3),
                    user_id=user.id
                )
                db.session.add(note)
        db.session.commit()
        print("Seeded 5 users and many notes.")

if __name__ == '__main__':
    seed()