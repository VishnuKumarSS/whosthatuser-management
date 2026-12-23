# WhosThatUser

<a href="https://github.com/VishnuKumarSS/whosthatuser-management"><img src="docs/images/whosthatuser.png" alt="WhosThatUser: the list of users with the picked user's details beside it"></a>

<p>
  <a href="https://github.com/VishnuKumarSS/whosthatuser-management"><img src="docs/images/whosthatuser-2.png" width="49%" alt="WhosThatUser: the Add a user form with a preview"></a>
  <a href="https://github.com/VishnuKumarSS/whosthatuser-management"><img src="docs/images/whosthatuser-3.png" width="49%" alt="WhosThatUser: the Add the details form"></a>
</p>

User Management dashboard with Google signup/signin and Custom user registration with Session and Firebase authentication.

LoggedIn Users can see the data in dashboard, But only the authenticated superuser and admin's will see the option to update, delete or manage the users data. Admins and Superuser can create new users within the dashboard.

Superuser have authority to manage all available registered users.

## 🚀 Features
- Sign in with google
- Search functionality
- Management availability only for the Superuser & Admins
- Edit the data based on the user position
- Firebase and Session authentication at once
- Unit test cases to make sure everything works properly
- Custom user Registration and Signup page on par with google authentication
- Form validation with custom error suggestions based on the backend response

## Screenshots

<p>
  <a href="https://github.com/VishnuKumarSS/whosthatuser-management"><img src="docs/images/screens/home.png" width="49%" alt="WhosThatUser: the home page, with log in, register and Google sign-in"></a>
  <a href="https://github.com/VishnuKumarSS/whosthatuser-management"><img src="docs/images/screens/log-in.png" width="49%" alt="WhosThatUser: the log in form, with email and password"></a>
  <br>Home (left) and log in (right)
</p>

<p>
  <a href="https://github.com/VishnuKumarSS/whosthatuser-management"><img src="docs/images/screens/users.png" width="49%" alt="WhosThatUser: the list of users, with a search box and the first user's details"></a>
  <a href="https://github.com/VishnuKumarSS/whosthatuser-management"><img src="docs/images/screens/picked-user.png" width="49%" alt="WhosThatUser: a picked user's details, with the update and delete buttons"></a>
  <br>Users (left) and a picked user (right)
</p>

<p>
  <a href="https://github.com/VishnuKumarSS/whosthatuser-management"><img src="docs/images/screens/add-user.png" width="49%" alt="WhosThatUser: the form for a new account, with a preview beside it"></a>
  <a href="https://github.com/VishnuKumarSS/whosthatuser-management"><img src="docs/images/screens/add-details.png" width="49%" alt="WhosThatUser: the form for username, city, age and type"></a>
  <br>Add a user (left) and add the details (right)
</p>

<p>
  <a href="https://github.com/VishnuKumarSS/whosthatuser-management"><img src="docs/images/screens/update-user.png" width="49%" alt="WhosThatUser: the form for changing a user's details"></a>
  <a href="https://github.com/VishnuKumarSS/whosthatuser-management"><img src="docs/images/screens/delete-user.png" width="49%" alt="WhosThatUser: the question asked before a user is deleted"></a>
  <br>Update a user (left) and delete a user (right)
</p>

<p>
  <a href="https://github.com/VishnuKumarSS/whosthatuser-management"><img src="docs/images/screens/google-sign-in.png" width="49%" alt="WhosThatUser: the page for logging in with Google"></a>
  <a href="https://github.com/VishnuKumarSS/whosthatuser-management"><img src="docs/images/screens/not-found.png" width="49%" alt="WhosThatUser: the message shown when a page does not exist"></a>
  <br>Google sign-in (left) and page not found (right)
</p>

## 📚 What I've learned
- Focused a lot on learning frontend technology React JS
- Learnt to write unit test cases for best practices as a developer
- Learnt the Firebase authentication
- Integration process of Frontend & Backend
- Creating & Managing the request and response of Apis
- Creating documentation using sphinx by reStructuredText syntax 
- And much more...

## 📖 [Api Documentation](https://user-management-admin-dashboard.vercel.app/)
> Have a look at my back-end [api documentation](https://user-management-admin-dashboard.vercel.app/) 💥 created with data extracted from docstrings using Sphinx python.\
> The format used for docstrings is reStructuredText (**.rst**).

**To create the documentation using Sphinx:**
> Refer the [Sphinx documenation](https://www.sphinx-doc.org/en/master/tutorial/getting-started.html) to get started with.
```bash
# Install the docs tools once, in an environment with Python 3.13 or newer
$ pip install -r flask_project/requirements.txt -r flask_project/requirements-docs.txt

# Build HTML page using the below command
$ sphinx-build -b html -E flask_project/docs/source/ flask_project/docs/build/html

# -b tells Sphinx to build the HTML using HTML Builder
# -E tells Sphinx to re-run all the source files, which effectively forces a complete rebuild.
```
**To view the HTML file of the documentation on local machine:**
```bash
# Run/Open the below index.html file using VS Code extension like Live Server
flask_project/docs/build/html/index.html
```
## ⚡ Main Technologies
<code>Python</code> <code>Flask</code> <code>HTML</code> <code>CSS</code> <code>JavaScript</code> <code>ReactJS</code> <code>Vite</code> <code>Firebase</code> <code>Postgresql</code> <code>Sphinx</code> <code>PyTest</code>

## ⚙️ Installation
```bash
# Clone the repository to your local machine.
git clone https://github.com/VishnuKumarSS/whosthatuser-management.git
```

> Project is tested using **python version 3.11**

```bash
# Make sure the venv package for appropriate python version is installed
# Linux
sudo apt install python3.11-venv
```

**Create & Activate the Virtual Environment for python:**
```bash
# Create the virtual environment
$ python -m venv flask_project/venv

# Activate the virtual environment in Windows
$ source flask_project/venv/Scripts/activate
# Activate the virtual environment in Linux/Mac
$ source flask_project/venv/bin/activate
```
**Install the required python packages:**
```bash
$ pip install -r flask_project/requirements.txt
```
**Install the required node dependencies:**
```bash
$ npm install
```
## Run the application:
**Backend:**
> Before running the flask server, make sure the redis server is running port 6379 and the database is created in PostgreSQL. Create the .env file & copy the values from .env.example file and paste it into .env file. And then replace the .env variable values accordingly.

```bash
# To start the redis server
$ redis-server --port 6379 
```

```bash
# To start the Backend Flask server in Windows
$ npm run start-flask-windows

# To start the Backend Flask server in Linux/Mac
$ npm run start-flask
```
**Frontend:**
```bash
$ npm start
```
**View the app:**
> Open http://localhost:3000 (or the address shown in your console) in your web browser to view the app.

**Create users data:**
```bash
# Run and create data (it needs flask_project/.env, the database and redis)
flask_project/venv/bin/python scripts/create_users_and_data.py
```

Then you can use the below dummy credentials to login and try out the application.
> **Email:** admin_user_1@gmail.com<br>**Password:** adminuserpass1

**Miscellaneous:**
```bash
# Create superuser in windows
$ npm run flask-createsuperuser-windows

# Create superuser in Linux/Mac
$ npm run flask-createsuperuser

# To get help in creating superuser in Windows
$ npm run flask-createsuperuser-help-windows

# To get help in creating superuser in Linux/mac
$ npm run flask-createsuperuser-help
```
## Run Unit Test Cases 🧪
```bash
$ pytest
```
