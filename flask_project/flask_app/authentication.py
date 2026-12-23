"""Email accounts in Firebase, through its REST API: https://firebase.google.com/docs/reference/rest/auth"""
import requests
from . import settings

ACCOUNTS_URL = 'https://identitytoolkit.googleapis.com/v1/accounts'


class FirebaseAuth:
    """Creates and checks accounts in the Firebase project named in the settings."""

    def create_user_with_email_and_password(self, email, password):
        """Creates an account. Raises ValueError when Firebase refuses it."""
        return self._send('signUp', email, password)

    def sign_in_with_email_and_password(self, email, password):
        """Checks an account. Raises ValueError when Firebase refuses it."""
        return self._send('signInWithPassword', email, password)

    @staticmethod
    def _send(action, email, password):
        response = requests.post(
            f'{ACCOUNTS_URL}:{action}',
            params={'key': settings.FIREBASE_API_KEY},
            json={'email': email, 'password': password, 'returnSecureToken': True},
            timeout=15)
        if not response.ok:
            # The status only: the address holds the API key and must not end up in a log.
            raise ValueError(f'Firebase refused {action} with status {response.status_code}.')
        return response.json()


auth = FirebaseAuth()
