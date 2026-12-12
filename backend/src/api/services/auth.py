from api.repositories.auth import AuthRepoProtocol


class AuthService:
    def __init__(self, auth_repo: AuthRepoProtocol):
        self.auth_repo = auth_repo


    def login():
        ...
