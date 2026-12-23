from .conftest import client
from flask import request, json, session
from flask_app.app import app
from flask_app.models import Users, UserData, db

def test_db_model(app):
    with app.app_context():
        allusers = Users.query.all()

        users = {}
        for user in allusers:
            users[user.id] = {
                'email': user.email,
                'fullname': user.fullname,
                'google_id': user.google_id if user.google_id != None else None,
                'password': user.password if user.password != None else None
                # 'username' : user.user_data.username if user.user_data != None else None,
                # 'userage' : user.user_data.userage if user.user_data != None else None,
                # 'usercity' : user.user_data.usercity if user.user_data != None else None,
                # 'usertype' : user.user_data.usertype if user.user_data != None else None
            }

        users_data = {}
        for user in allusers:
            users_data[user.id] = {
                'username': user.user_data.username if user.user_data != None else None,
                'userage': user.user_data.userage if user.user_data != None else None,
                'usercity': user.user_data.usercity if user.user_data != None else None,
                'usertype': user.user_data.usertype if user.user_data != None else None
            }
        # pdb.set_trace()
        return ([users, users_data])
    

def test_allusers_401(client):
    """It should return status code 401 when nobody is logged in."""
    response = client.get("/allusers")
    assert response.status_code == 401

def test_allusers_200(login_as):
    """It should return every user to a logged in user, without passwords or google ids."""
    response = login_as("normal").get("/allusers")
    res = json.loads(response.data.decode('utf-8')) # to convert all the encoded things (i.e) raw datas to proper json formatted data.
    assert type(res[0]) == dict
    assert response.status_code == 200
    assert all(set(user) == {"email", "fullname"} for user in res[0].values())

def test_allusers_type(client):
    """The content_type that it's returning should be in application/json"""

    response = client.get("/allusers")
    assert response.content_type == "application/json"


def test_login_200(client):
    """It should return status code as 200 because we passed email and password correctly that is found in database and firebase."""

    response = client.post("/login", 
    json={
        "email": "superuser@gmail.com",
        "password": "starzzzz"
    })
    # pdb.set_trace()
    res = json.loads(response.data.decode('utf-8'))
    assert response.status_code == 200 , res['message']

def test_login_401(client):
    """It should return status code as 401 because we passed all the credentials to login a authenticated user"""
    
    response = client.post("/login", 
    json={
        "email": "superuser@gmail.com",
        "password": "wrongpassword"
    })
    assert response.status_code == 401

def test_login_404(client):
    """It should return status code as 404 because we passed a wrong email that doesn't exist in database and firebase."""
    
    response = client.post("/login", 
    json={
        "email": "wrongemail@gmail.com",
        "password": "1234"
    })
    assert response.status_code == 404


def test_login_type(client):
    """The content_type that it's returning should be in application/json"""

    response = client.get("/login")
    assert response.content_type == "application/json"


def test_google_signin_400(client):
    """It should return status code 400 when we are not passing any json datas."""

    response = client.post("/google_signin")
    assert response.status_code == 400

def test_google_signin_200(client, people, app, monkeypatch):
    """It should log in the user Google names in the token, and never trust an id typed by the browser."""
    with app.app_context():
        Users.query.filter_by(id=people["normal"]).update({"google_id": "test-google-id"})
        db.session.commit()
    monkeypatch.setattr("flask_app.views.id_token.verify_oauth2_token",
                        lambda *_: {"sub": "test-google-id", "email": "testnormal@example.com", "name": "x"})

    response = client.post("/google_signin", json={"token": "signed by Google"})
    assert response.status_code == 200
    assert response.json["id"] == people["normal"]
    assert not {"password", "google_id"} & set(response.json)

def test_google_signin_401(client):
    """It should return status code 401 when there is no token, or one that Google did not sign."""
    for data in ({"googleId": "118", "email": "a@example.com", "name": "a"}, {"token": "made up"}):
        assert client.post("/google_signin", json=data).status_code == 401
    assert client.get("/current_user").status_code == 401

def test_google_signin_type(client):
    """The content_type that it's returning should be in application/json"""

    response = client.get("/google_signin")
    assert response.content_type == "application/json"

def test_create_user_200(client):
    """It should return 200 when we pass the NEW email that is not found in database and firebase."""

    response = client.post("/create_user", 
    json = {
        "fullname": "testuser111",
        "email": "newemail111@email.com", # new email
        "password": "1234star"
    })
    # pdb.set_trace()
    res = json.loads(response.data.decode('utf-8'))
    assert response.status_code == 200, res['message']


def test_create_user_409(client):
    """It should return 409 when we pass the EXISTING email in db and firebase."""

    response = client.post("/create_user", 
    json = {
        "fullname": "unittest fullname",
        "email": "unittestemail@email.com",
        "password": "1234"
    })
    # pdb.set_trace()
    assert response.status_code == 409
    
    
def test_create_user_409_2(client):
    """It should return status code 409 when we pass the invalid email address. Firebase requires valid esmail"""

    response = client.post("/create_user", 
    json = {
        "fullname": "fullname",
        "email": "email@dfjdkfh", # enter valid entries
        "password": "1234"
    })
    # pdb.set_trace()
    res = json.loads(response.data.decode('utf-8'))
    assert response.status_code == 409, res['message']
    
def test_create_user_400(client):
    """It should return status code 400 when we are not passing any json datas."""

    response = client.post("/create_user")
    # pdb.set_trace()
    res = json.loads(response.data.decode('utf-8'))
    assert response.status_code == 400, res['message']
        
def test_create_user_type(client):
    """The content_type that it's returning should be in application/json"""

    response = client.get("/create_user")
    assert response.content_type == "application/json"


def test_add_user_data_401(client):
    """It should return status code 401 because we are not passing any session id for the logged in user to add the data."""

    response = client.post("/add_user_data", json = {
        "username" : 'username',
        "userage" : 0,
        "usercity": "usercity",
        "usertype": "uesrtype"
    })
    assert response.status_code == 401

def test_add_user_data_normal(login_as, people, app):
    """A normal user cannot make themselves an admin, or add details to someone else's email."""
    with app.app_context():
        UserData.query.filter_by(users_id=people["normal"]).delete()
        db.session.commit()
    client = login_as("normal")
    details = {"username": "testadded", "userage": 20, "usercity": "Chennai", "usertype": "admin"}

    assert client.post("/add_user_data", json={**details, "useremail": "testboss@example.com"}).status_code == 403
    response = client.post("/add_user_data", json=details)
    assert response.status_code == 200
    assert response.json["usertype"] == "normal"

def test_add_user_data_400(client):
    """It should return status code 400 when we pass wrong datatype inside params."""

    response = client.post("/add_user_data", json = {
        "username" : 'username',
        "userage" : "string", # should be num
        "usercity": "usercity",
        "usertype": "usertype"
    })
    assert response.status_code == 400

def test_add_user_data_400_1(client):
    """It should return status code 400 because we are not passing any data like username, userage, etc.."""

    response = client.post("/add_user_data")
    assert response.status_code == 400

def test_add_user_data_type(client):
    """The content_type that it's returning should be in application/json"""
    
    response = client.get("/add_user_data")
    assert response.content_type == "application/json"


def test_logout_401(client):
    """This should return 401 status code because there is no session id is passed."""
    # getting the db values like users, userdata
    # a = test_db_model(app)
    # with client.session_transaction() as session:
    #     session["created_user_id"] = 'beecf9ccd2474956afe281a24f90b98e'
    #     response = client.post("/logout")
    #     assert response.status_code == 200 , "No users are logged in to logout"
    response = client.post("/logout")
    assert response.status_code == 401

def test_logout_type(client):
    """The content_type that it's returning should be in application/json"""

    response = client.get("/logout")
    assert response.content_type == "application/json"

def test_current_user_401(client):
    """The status should be 401 because there is no session id passed, so it is unauthorized"""

    response = client.get("/current_user")
    assert response.status_code == 401

def test_current_user_type(client):
    """The content_type that it's returning should be in application/json"""

    response = client.get("/current_user")
    assert response.content_type == "application/json"


def test_searchuser_get_401(client, people):
    """It should return status code 401 when nobody is logged in."""
    assert client.get("/testnormal").status_code == 401

def test_searchuser_get_200(login_as):
    """It should return status code 200 when we pass the existing username to search the user."""

    response = login_as("normal").get("/testadmin")
    assert response.status_code == 200
    assert not {"password", "google_id"} & set(response.json[0])

def test_searchuser_get_404(login_as):
    """It should return status code 404 when we pass the username that doesn't exist, or SQL."""

    client = login_as("normal")
    assert client.get("/dummy_username").status_code == 404 # this username not found in db
    assert client.get("/x' or '1'='1").status_code == 404

def test_searchuser_get_type(client):
    """The content_type that it's returning should be in application/json"""

    response = client.get("/username")
    assert response.content_type == "application/json"

def test_searchuser_delete_only_admins(client, login_as):
    """Only an admin can delete, and only the superuser can delete a superuser."""
    assert client.delete("/testnormal").status_code == 401
    assert login_as("normal").delete("/testadmin").status_code == 403
    assert login_as("admin").delete("/testboss").status_code == 403

def test_searchuser_delete_200(login_as):
    """It should return status code 200 when we pass the existing username to delete the user."""
    
    client = login_as("admin")
    assert client.delete("/testnormal").status_code == 200
    assert client.get("/testnormal").status_code == 404

def test_searchuser_delete_404(login_as):
    """It should return status code 404 when we pass the username which doesn't exist in db to delete."""
    
    response = login_as("admin").delete("/dummy_username") # this username is not found in db
    assert response.status_code == 404

def test_searchuser_delete_type(client):
    """The content_type that it's returning should be in application/json"""

    response = client.delete("/dummy_username")
    assert response.content_type == "application/json"

def test_searchuser_put_only_admins(client, login_as):
    """Only an admin can update, and nobody can be made a superuser."""
    assert client.put("/testnormal", json={"usertype": "admin"}).status_code == 401
    assert login_as("normal").put("/testnormal", json={"usertype": "admin"}).status_code == 403
    assert login_as("admin").put("/testboss", json={"usercity": "x"}).status_code == 403
    assert login_as("admin").put("/testnormal", json={"usertype": "superuser"}).status_code == 400

def test_searchuser_put_200(login_as):
    """It should return status code 200 when we pass the username that is there in db, for updating the user data."""

    response = login_as("admin").put("/testnormal", json = {
        "username": "testadded",
        "usercity": "mnop'qrst"
    })
    assert response.status_code == 200
    assert (response.json[1]["username"], response.json[1]["usercity"]) == ("testadded", "mnop'qrst")

def test_searchuser_put_400(login_as):
    """It should return status code 400 when we don't pass any json data to update the userdata."""

    response = login_as("admin").put("/testnormal")
    assert response.status_code == 400

def test_searchuser_put_409(login_as):
    """It should return status code 409 when we pass the username which doesn't exist in db to update the user data."""

    # the username below should not be exist in db
    response = login_as("admin").put("/dummy_username", json = {
        "usercity": "mnopqrst"
    })
    assert response.status_code == 409

def test_searchuser_put_type(client):
    """The content_type that it's returning should be in application/json"""

    response = client.put("/dummy_username")
    assert response.content_type == "application/json"






# or just type the below to make the pytest work

# from restapi import app
# import pytest

# @pytest.fixture()
# def client():
#     client = app.test_client()
#     yield client

# class TestSomething:
#     def test_this(self, client):
#         res = client.get('/allusers')
#         assert res.status_code == 200