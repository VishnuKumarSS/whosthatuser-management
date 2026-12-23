from flask_app.app import app as app_instance
from flask_app.models import UserData, Users, db
import pytest

@pytest.fixture()
def app():
    # app = flask_app()
    app_instance.config.update({
        "TESTING": True,
    })

    # other setup can go here
    yield app_instance
    
    # clean up / reset resources here


@pytest.fixture()
def client(app):
    return app_instance.test_client()

@pytest.fixture()
def runner(app):
    return app_instance.test_cli_runner()


@pytest.fixture()
def people(app):
    """Three users of the tests' own: a superuser, an admin and a normal user. Removed afterwards."""
    names = {"superuser": "testboss", "admin": "testadmin", "normal": "testnormal"}
    made = names.values()

    def remove():
        for data in UserData.query.filter(UserData.username.like("test%")).all():
            if data.username in made or data.username == "testadded":
                owner = data.users_id
                db.session.delete(data)
                db.session.flush()
                Users.query.filter_by(id=owner).delete()
        db.session.commit()

    ids = {}
    with app.app_context():
        remove()
        for usertype, username in names.items():
            user = Users(email=f"{username}@example.com", fullname=username, password="not-a-real-hash")
            db.session.add(user)
            db.session.flush()
            db.session.add(UserData(username=username, userage=20, usercity="Chennai", usertype=usertype, users_id=user.id))
            ids[usertype] = user.id
        db.session.commit()
    yield ids
    with app.app_context():
        remove()


@pytest.fixture()
def login_as(client, people):
    """Logs the test client in as one of ``people``."""
    def login(usertype):
        with client.session_transaction() as session:
            session["created_user_id"] = people[usertype]
        return client
    return login
