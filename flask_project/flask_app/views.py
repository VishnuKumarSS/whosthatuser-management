"""
The module ``restapi.py`` created using flask_restful to perform all the restful api standard CRUD operations and Login system with the authentication.

The restapi module allows the us to perform the Create, Read, Update and Delete operations using the request methods like ``POST, GET, PUT, DELETE``. 
There are methods to perform login and logout operation for normal and google authenticated user from firebase. 

Restapi module consist of several methods to perform CRUD and to login and logout the users.
It requires parameters of string for SearchUser method to perform the appropriate actions.
This module requires ``flask, flask_restful, flask_bcrypt, flask_session, flask_cors`` be 
installed within the python environment where we are running this module.

This file can also be imported as a module and contains the following:
    Classes:
        * ``ReactGoogleSignin`` - 
                ReactGoogleSignin class inheriting from Resource class from the flask_restful module used to create a user with google authenticated data coming from react application on the frontend.\n
                It will Create a user if not registered or Logs In the user if already registered by using the post method.\n
                ``POST``: 
                    Post method will get the Google token from the frontend react application, check it with Google, read the email, fullname and google_id from it and stores the data on the database with the if the user data is not there in database, Otherwise it just logs in the user by creating session id called ``created_user_id``.
        * ``AllUsers`` -
                AllUsers class inheriting from Resource class of the flask_restful module used to get all the available users and users data from the tables ``users`` and ``user_data`` on the database.\n
                ``GET``:
                    The get method of class AllUsers will return all the users and users data stored in the database.
        * ``SearchUser`` - 
                SearchUser class inheriting from Resource class of the flask_restful module needs username of string type from the ``user_data`` to be passed in the url route for performing actions like searching, deleting and updating a particular user.
                The table ``user_data`` should have the username of string type passed as a parameter on the url route to perform all the actions on the methods namely ``get, delete, put``.
                Otherwise the actions will not be performed.\n
                ``GET``:
                    The get method of SearchUser class will search for the user and returns that user's details in a dictionary format if exist, otherwise it will abort the request with User Not found message.
                ``DELETE``:
                    The delete method of SearchUser class will delete the particular user and particular user's data if the username exist, otherwise abort the request.
                    It will not delete when there is session id of currently LoggedIn user. Because we cannot delete when we are already LoggedIn.
                ``PUT``:
                    The put method of SearchUser class will get the username of string type, if any matching user exist then it can update that particular user's data otherwise it cannot perform action.
        * ``CreateUser`` - 
                CreateUser class inheriting from Resource class of the flask_restful module used to create a particular user and to store all the data on the ``users`` and  table on the database and on the firebase for later authentication on the ``Login`` class.\n
                ``POST``:
                    The post method of the CreateUser class is used to create a user and store it on the database ``users`` table if not exist and on the firebase for email and password login. 
        * ``AddUserData`` - 
                AddUserData class inheriting from Resource class of the flask_restful module used to add data for the created user on the ``CreateUser`` class using the created session id from the CreateUser class.\n
                ``POST``:
                    The post method of AddUserData is used to add user information to the current user and store it on the database.
                    This method exactly add up the data to the recently created user or logged in user, otherwise it cannot perform any action and will abort.
        * ``Login`` - 
                Login class inheriting from Resource class of the flask_restful module used to login the ``user created by normal method`` not by google authenticated method. It can only login the user with data stored on database and the firebase.\n
                ``POST``:
                    The post method of Login class is used to login a particular user by verifying it on the database and the firebase for authentication.

        * ``Logout`` - 
                Logout class inheriting from Resource class of the flask_restful module used to logout a particular user by using the available session id. If there is not session id then it will abort the request.\n
                ``POST``:
                    The post method of Logout class will logout if any users are currently logged in. Which is identified by using the available session id.
                    It basically removes/pops the session id from the cookie so that the particular will get logged out.

        * ``CurrentUser`` -
                CurrentUser class inheriting from Resource class of the flask_restful module used to get all the data of a currently loggedin user, which is identified by using the session id.\n
                ``GET``:
                    This get method of CurrentUser class will return the currently logged in user data from both tables namely ``users`` and ``user_data`` by using the session id called ``created_user_id``, Otherwise will abort the request.
"""
import pdb
from flask_restful import Resource, reqparse, abort, fields, marshal_with
from .models import Users, UserData, db
from flask import jsonify, make_response, request, session # this session will be stored on the server side if we have Server sided session enabled...server_session = Session(app)
from .authentication import auth
from .app import bcrypt
from sqlalchemy import text
from google.auth.transport import requests as google_requests
from google.oauth2 import id_token


ADMIN_TYPES = ('admin', 'superuser')
PRIVATE_FIELDS = ('password', 'google_id')
# The same client id as in src/Components/googleSignIn.jsx. It is public.
GOOGLE_CLIENT_ID = '830332678302-05c3q8bnjjbgmhh4drn86cv2l3e05dmu.apps.googleusercontent.com'


def query(sql, **values):
    """Runs one SQL statement. Values go in as ``:name`` parameters, never inside the SQL text.

    :return: the result of the statement
    """
    return db.engine.execute(text(sql), values)


def public(row):
    """A database row as a dictionary, without the fields nobody else should see."""
    return {key: value for key, value in row._asdict().items() if key not in PRIVATE_FIELDS}


def current_user():
    """The logged in user, or None."""
    user_id = session.get("created_user_id")
    return Users.query.filter_by(id=user_id).first() if user_id else None


def is_admin(user):
    """Whether this user may manage other users."""
    return bool(user and user.user_data and user.user_data.usertype in ADMIN_TYPES)


def require_login():
    """Stops the request with 401 when nobody is logged in.

    :return: the logged in user
    """
    user = current_user()
    if not user:
        abort(401, message='Log in first.')
    return user


def require_admin(usertype=None):
    """Stops the request unless an admin is logged in. Only a superuser may manage a superuser.

    :param usertype: the type of the user who is about to be changed
    """
    user = require_login()
    if not is_admin(user):
        abort(403, message='Only admins can do this.')
    if usertype == 'superuser' and user.user_data.usertype != 'superuser':
        abort(403, message='Only the superuser can do this.')


create_user_req = reqparse.RequestParser()
create_user_req.add_argument(
    'email', type=str, required=True, help='Email is required.')
create_user_req.add_argument(
    'fullname', type=str, required=True, help='Full name is needed.')
create_user_req.add_argument(
    'password', type=str, required=True, help='password is required.')

add_user_data_req = reqparse.RequestParser()
add_user_data_req.add_argument(
    'username', type=str, required=True, help='Username is needed.')
add_user_data_req.add_argument(
    'userage', type=int, required=True, help='Age is needed.', )
add_user_data_req.add_argument(
    'usercity', type=str, required=True, help='City is needed.')
add_user_data_req.add_argument(
    'usertype', type=str, required=True, help='UserType is needed.')
add_user_data_req.add_argument(
    'useremail', type=str, required=False, help='User email.')


update_user_req = reqparse.RequestParser()
update_user_req.add_argument('email', type=str)
update_user_req.add_argument('fullname', type=str)
update_user_req.add_argument('password', type=str)

update_user_req.add_argument('username', type=str)
update_user_req.add_argument('userage', type=int)
update_user_req.add_argument('usercity', type=str)
update_user_req.add_argument('usertype', type=str)


user_login_req = reqparse.RequestParser()
# user_login_req.add_argument('username', type=str, required=True, help='Username is needed.', )
user_login_req.add_argument(
    'email', type=str, required=True, help='Email is needed.', )
user_login_req.add_argument(
    'password', type=str, required=True, help='Password is Required.', )


create_user_field = {
    'id': fields.String,
    'email': fields.String,
    'fullname': fields.String,
}

add_user_data_field = {
    'id': fields.String,
    'username': fields.String,
    'userage': fields.Integer,
    'usercity': fields.String,
    'usertype': fields.String
}


class ReactGoogleSignin(Resource):
    """
    ReactGoogleSignin class inheriting from Resource class of the flask_restful module will  used to create a user with google authenticated data coming from react application on the frontend.\n
    It will Create a user if not registered or Logs In the user if already registered by using the post method.
    """
    def post(self):
        """The Post method of class ReactGoogleSignin will get the Google token from the frontend react application, check it with Google, read the email, fullname and google_id from it and stores the data on the database with the if the user data is not there in database, Otherwise it just logs in the user by creating session id called ``created_user_id``.
        
        :return: the user is created or logged in or not
        :rtype: str
        """
        # Only the token is trusted, because Google signs it. Anyone could type an email or an id.
        try:
            google_account = id_token.verify_oauth2_token(
                request.json['token'], google_requests.Request(), GOOGLE_CLIENT_ID)
        except (KeyError, ValueError):
            abort(401, message='Google could not confirm this account.')
        email = google_account['email']
        fullname = google_account.get('name') or email
        google_id = google_account['sub']
        # or
        # we can do what we did in login class.

        # check_table = db.engine.execute('select * from google_user_data')
        user = Users.query.filter_by(google_id = google_id).first()

        if not user:
            if Users.query.filter_by(email = email).first():
                abort(409, message='Email already exist. Log in with your password.')
        # try:
            google_user = Users(
                email=email, fullname=fullname, google_id=google_id)
            db.session.add(google_user)
            db.session.commit()
            session['created_user_id'] = google_user.id
            return jsonify({'message': 'Google User Created...'})
        # except:
        else:
            # logged_in_user = Users.query.filter_by(google_id=google_id).first()
            logged_in_user = query(
                "select * from users where google_id=:google_id", google_id=google_id).first()
            if logged_in_user is None:
                abort(401, message={"Unauthorized user...Not found."})
            else:
                session['created_user_id'] = logged_in_user.id
            
            # The response should be ('ibfdfnd78fd78fdbhfbhd', 'email@gmail.com', 'jfhdkfdhkfdnhk', '37483ndhfd87fdn', None)
            return public(logged_in_user), 200
            # return jsonify({'message': 'Google User updated...'})



class AllUsers(Resource):
    """
    AllUsers class inheriting from Resource class of the flask_restful module used to get all the available users and users data from the tables ``users`` and ``user_data`` on the database.
    """
    def get(self):
        """The get method of class AllUsers will return all the users and users data stored in the database
        
        :return: list of users and users data with custom structure
        :rtype: [dict, dict]
        """
        require_login()
        allusers = Users.query.all()

        users = {}
        for user in allusers:
            users[user.id] = {
                'email': user.email,
                'fullname': user.fullname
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

        return ([users, users_data])


class SearchUser(Resource):
    """
    SearchUser class inheriting from Resource class of the flask_restful module needs username of string type from the ``user_data`` to be passed in the url route for performing actions like searching, deleting and updating a particular user.
    The table ``user_data`` should have the username of string type passed as a parameter on the url route to perform all the actions on the methods namely ``get, delete, put``.
    Otherwise the actions will not be performed. 
    """
    def get(self, username):        
        """The get method of SearchUser class will search for the user and returns that user's details in a dictionary format if exist, otherwise it will abort the request with User Not found message.

        :param username: This is the name which is coming from the url route while calling api
        :type username: str

        :return: list of user and user data  
        :rtype: [dict, dict]
        """
        require_login()
        try:
            userdata = public(query(
                "select * from user_data where username=:username", username=username).first())
            user = public(query(
                "select * from users where id=:id", id=userdata['users_id']).first())
            # userdata = UserData.query.filter_by(username = username).first().__dict__
            # user = Users.query.filter_by(id = userdata['users_id']).first().__dict__
        except:
            abort(404, message='User Not Found.')

        return ([user, userdata])

    def delete(self, username):
        """The delete method of SearchUser class will delete the particular user and particular user's data if the username exist, otherwise abort the request.
        It will not delete when there is session id of currently LoggedIn user. Because we cannot delete when we are already LoggedIn.

        :param username: This is the name which is coming from the url route while calling api
        :type username: str

        :return: the user is deleted or not
        :rtype: str
        """
        # user_delete = UserData.query.filter_by(username=username).first()
        # if user_delete:
        #     db.session.delete(user_delete)
        #     db.session.commit()
        # return 'User is deleted'
        # or
        require_admin()
        user_id = session.get("created_user_id")
        user_delete = query(
            "select * from user_data where username=:username", username=username).first()
        if user_delete:
            require_admin(user_delete['usertype'])
        # user_delete = UserData.query.filter_by(username = username).first()

        if user_delete and user_delete['users_id']:
            if user_id != user_delete['users_id']:
                # because the index 1 is the username field.
                db.session.execute(
                    text("DELETE from user_data where username=:username"), {'username': user_delete['username']})
                # db.session.delete(user_delete)
                if user_delete.users_id:
                    db.session.execute(
                        text("DELETE from users where id=:id"), {'id': user_delete.users_id})
                db.session.commit()
            else:
                abort(409, message="Can't delete yourself.")

        elif user_delete:  # to delete the users without havings users_id
            # because the index 1 is the username field.
            query(
                "DELETE from user_data where username=:username", username=user_delete['username'])
            # user = Users.query.filter_by(username = user_delete['username']).first().delete()
            # db.session.delete(user)
            return ({"message": "User without having the users_id is deleted successfully."}), 200
        else:
            abort(404, message='User not found to DELETE.')
        return 'User is deleted'

    # @marshal_with(create_user_field )
    # # Instead of the above line we can use .asdict() function or dict() to return in object format.
    def put(self, username: str):
        """The put method of SearchUser class will get the username of string type, if any matching user exist then it can update that particular user's data otherwise it cannot perform action.

        :param username: This is the name which is coming from the url route while calling api
        :type username: str

        :return: list of updated user and updated user data  
        :rtype: [dict, dict]
        """

        require_admin()
        parsed_user = update_user_req.parse_args()
        try:
            userdata = query(
                "select * from user_data where username=:username", username=username).first()
            # userdata = UserData.query.filter_by(username = username).first()
            user = Users.query.filter_by(id=userdata.users_id).first()
        except:
            abort(
                409, message='User is not there to update (or) No appropriate users found.')
        else:
            require_admin(userdata['usertype'])
            if parsed_user['usertype'] not in (None, 'normal', 'admin', userdata['usertype']):
                abort(400, message='The type can be normal or admin.')

            user_exist = query(
                "select * from user_data where username=:username", username=parsed_user['username']).first()
            email_exist = query(
                "select * from users where email=:email", email=parsed_user['email']).first()
            # user_exist = UserData.query.filter_by(username = parsed_user['username']).first()
            # email_exist = Users.query.filter_by(email = parsed_user['email']).first()
            if userdata:
                if user_exist:
                    if userdata['username'] != user_exist['username']:
                        abort(
                            409, message='Username already exist. It must be unique.')
                if email_exist:
                    if user.email != email_exist['email']:
                        abort(409, message='Email already exist. It must be unique.')
            else:  # if user is not there, then...
                abort(401, message='User is not there to update.')

            if not user.google_id:  # We should not update google's data, so...
                if parsed_user['email']:

                    # user = Users.query.filter_by(id = user.id).first()
                    # user.email = parsed_user['email']
                    query("Update users SET email=:email WHERE id=:id", email=parsed_user['email'], id=user.id)

                if parsed_user['fullname']:
                    query("Update users SET fullname=:fullname WHERE id=:id", fullname=parsed_user['fullname'], id=user.id)
                    # user = Users.query.filter_by(id = user.id).first()
                    # user.fullname = parsed_user['fullname']

                if parsed_user['password']:
                    hashed_password = bcrypt.generate_password_hash(
                        f"{parsed_user['password']}").decode('utf-8')
                    query("Update users SET password=:password WHERE id=:id", password=hashed_password, id=user.id)
                    # user = Users.query.filter_by(id = user.id).first()
                    # user.password = hashed_password
                
                # db.session.commit()
            
            if user.google_id and (parsed_user['email'] or parsed_user['fullname'] or parsed_user['password']):
                abort(409, message="Cannot update google's data.")
            
            # user_data = UserData.query.filter_by(username = username).first()
            if parsed_user['username']:
                
                query("Update user_data SET username=:username WHERE id=:id", username=parsed_user['username'], id=userdata['id'])
                # user_data.username = parsed_user['username']
            if parsed_user['userage']:
                query("Update user_data SET userage=:userage WHERE id=:id", userage=parsed_user['userage'], id=userdata['id'])
                # user_data.userage = parsed_user['userage']
            if parsed_user['usercity']:
                query("Update user_data SET usercity=:usercity WHERE id=:id", usercity=parsed_user['usercity'], id=userdata['id'])
                # user_data.usercity = parsed_user['usercity']
            if parsed_user['usertype']:
                query("Update user_data SET usertype=:usertype WHERE id=:id", usertype=parsed_user['usertype'], id=userdata['id'])
                # user_data.usertype = parsed_user['usertype']
            
            # db.session.commit()

            updated_data = public(query("select * from user_data where id=:id", id=userdata['id']).first())
            updated_user = public(query("select * from users where id=:id", id=updated_data['users_id']).first())
            # updated_user = Users.query.filter_by(id = updated_data['users_id']).first().__dict__
                
            # db.session.commit()
            return ([updated_user, updated_data])


class CreateUser(Resource):
    """
    CreateUser class inheriting from Resource class of the flask_restful module used to create a particular user and to store all the data on the ``users`` and  table on the database and on the firebase for later authentication on the ``Login`` class.
    """
    # The below line will help us to convert our python object to look like JSON
    # here the resource fields tells that the returned data's should be in the JSON format...
    # then @marshal_with actually injects that rule in our method.
    @marshal_with(create_user_field)
    def post(self):
        """The post method of the CreateUser class is used to create a user and store it on the database ``users`` table if not exist and on the firebase for email and password login. 

        :return: user details like id and email
        :rtype: dict
        """
        parsed_user = create_user_req.parse_args()
        # email_exist = Users.query.filter_by(email=parsed_user["email"]).first()
        email_exist = query(
            "select * from users where email=:email", email=parsed_user['email']).first()

        # if the email already exists, then
        if email_exist:
            abort(409, message='Email already exist.')

        hashed_password = bcrypt.generate_password_hash(
            f"{parsed_user['password']}").decode('utf-8')

        # add user to firebase
        try:
            register_firebase = auth.create_user_with_email_and_password(
                parsed_user['email'], hashed_password)
        except:
            abort(409, message='''User not created, Try to enter valid entries. PROBLEM CAUSED BY GOOGLE FIREBASE''')

        if parsed_user['email']:
            create_user = Users(
                email=parsed_user['email'], fullname=parsed_user['fullname'], password=hashed_password)
            db.session.add(create_user)
            db.session.commit()
            if is_admin(current_user()):
                # An admin stays logged in. AddUserData adds the details to this new user.
                session['new_user_id'] = create_user.id
            else:
                session['created_user_id'] = create_user.id

        if create_user:
            created_user = Users(email=parsed_user['email'])
            created_user = query(
                "select * from users where email=:email", email=parsed_user['email']).first()

        return created_user


class AddUserData(Resource):
    """
    AddUserData class inheriting from Resource class of the flask_restful module used to add data for the created user on the ``CreateUser`` class using the created session id from the CreateUser class.
    """
    @marshal_with(add_user_data_field)
    def post(self):
        """The post method of AddUserData is used to add user information to the current user and store it on the database.
        This method exactly add up the data to the recently created user or logged in user, otherwise it cannot perform any action and will abort.

        :return: all the data of the created user  
        :rtype: dict
        """
        parsed_user = add_user_data_req.parse_args()
        
        user = require_login()
        by_admin = is_admin(user)
        if not by_admin:
            parsed_user['usertype'] = 'normal'  # only an admin can make someone an admin
        elif parsed_user['usertype'] not in ('normal', 'admin'):
            abort(400, message='The type can be normal or admin.')

        if parsed_user['useremail']:
            # An admin can name the user by email
            require_admin()
            found = query("select * from users where email=:email", email=parsed_user['useremail']).first()
            if not found:
                abort(404, message='Email Not found.')
            created_user_id = found['id']
        else:
            created_user_id = (by_admin and session.get('new_user_id')) or user.id

        user_exist = query(
            "select * from user_data where username=:username", username=parsed_user['username']).first()
        # user_exist = UserData.query.filter_by(username = parsed_user['username']).first()

        user_id_exist = query(
            "select * from user_data where users_id=:id", id=created_user_id).first()
        # user_id_exist = UserData.query.filter_by(users_id = created_user_id).first()

        # if the username already exists, then
        if user_exist:
            abort(409, message='User already exist with the username.')
        elif user_id_exist:
            abort(409, message='User Data with current user id already exist. Cannot create it again. Try to update it.')
        
    
        create_user_data = UserData(username=parsed_user["username"], userage=parsed_user['userage'],
                                    usercity=parsed_user['usercity'], usertype=parsed_user['usertype'], users_id=created_user_id)
        db.session.add(create_user_data)
        db.session.commit()
        session.pop('new_user_id', None)

        created_user_data = query(
            "select * from user_data where username=:username", username=parsed_user['username']).first()
        # created_user_data = UserData(username = parsed_user['username'])

        return created_user_data


class Login(Resource):
    """
    Login class inheriting from Resource class of the flask_restful module used to login the ``user created by normal method`` not by google authenticated method. It can only login the user with data stored on database and the firebase.
    """
    def post(self):
        """The post method of Login class is used to login a particular user by verifying it on the database and the firebase for authentication.

        :return: all the data of the logged in user  
        :rtype: dict
        """
        # instead we can use request.json['field_name'] for individual fields.
        parsed_user = user_login_req.parse_args()
        user = query(
            "select * from users where email=:email", email=parsed_user['email']).first()
        # user = Users.query.filter_by(email = parsed_user['email']).first()
        if user is None:
            abort(404, message='Email Not found or Unauthorized User')
            # or
            # return jsonify({"message": 'Unauthorized User'}), 401

        # means...if not True
        if not bcrypt.check_password_hash(user['password'], parsed_user['password']):
            abort(401, message='Unauthorized User, password not matching.')

        if user:
            try:
                # here simply getting the current user details for using the email to verify because we are not using email for signin. But in firebase we are using email for verfitication. That's why
                login_firebase = auth.sign_in_with_email_and_password(user['email'], user['password'])
                session['created_user_id'] = user.id
            except:
                abort(409, message='problem with Google firebase authentication.')
        if user:
            userdata = query(
                "select * from user_data where users_id=:id", id=user.id).first()
            # userdata = UserData.query.filter_by(users_id = user.id).first()
            if userdata:
                return ([public(user), public(userdata)])
            else:
                return public(user)


class Logout(Resource):
    """
    Logout class inheriting from Resource class of the flask_restful module used to logout a particular user by using the available session id. If there is not session id then it will abort the request.
    """
    def post(self):
        """The post method of Logout class will logout if any users are currently logged in. Which is identified by using the available session id.
        It basically removes/pops the session id from the cookie so that the particular will get logged out.
        
        :return: logged out or not
        :rtype: str
        """
        try:
            session.pop("created_user_id")
        except:
            abort(401, message='No user found with the Session ID.')

        return {'message': 'Successfully logged out'}, 200


class CurrentUser(Resource):
    """
    CurrentUser class inheriting from Resource class of the flask_restful module used to get all the data of a currently loggedin user, which is identified by using the session id.
    """
    def get(self):
        """This get method of CurrentUser class will return the currently logged in user data from both tables namely ``users`` and ``user_data`` by using the session id called ``created_user_id``, Otherwise will abort the request.
        
        :return: the currently logged in user data
        :rtype: dict
        """
        user_id = session.get("created_user_id")
        
        if not user_id:
            abort(401, error='Unauthorized User or No Logged in users.')
            # or
            # return make_response(jsonify({'error':"Unauthorized User or No Logged in users."}), 409)

        # user = Users.query.filter_by(id = user_id).first()
        # userdata = UserData.query.filter_by(id = user_id).first()
        
        user = query(
            "select * from users where id=:id", id=user_id).first()
        userdata = query(
            "select * from user_data where users_id=:id", id=user_id).first()
        
        if userdata and user:
            return ([public(user), public(userdata)])
            # return jsonify({'error':"Unauthorized User or No Logged in users."})
            # return jsonify({'user_data': user.__dict__, 'userdata_data': userdata.__dict__})
            # return jsonify([user.__dict__, userdata.__dict__])
        elif user or userdata:
            if user:
                return ([public(user)])
                # return jsonify({'error':"Unauthorized User or No Logged in users."})
                # return jsonify({'user_data': user.__dict__})
                # return jsonify([user.__dict__])
            if userdata:
                return ([public(userdata)])
                # return jsonify({'error':"Unauthorized User or No Logged in users."})
                # return jsonify({'userdata_data': userdata.__dict__})
                # return jsonify([userdata.__dict__])
        else:
            return ({"message": "no current users"}), 200
            # return jsonify({"message": "no current users"})
