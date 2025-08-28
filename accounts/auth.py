from mozilla_django_oidc.auth import OIDCAuthenticationBackend

class MyOIDCBackend(OIDCAuthenticationBackend):
    
    def create_user(self, claims):
        user = super().create_user(claims)
        return user

    def filter_users_by_claims(self, claims):
        username = claims.get("preferred_username")
        if not username:
            return self.UserModel.objects.none()
        return self.UserModel.objects.filter(username=username)


    def update_user(self, user, claims):
        user.username = claims.get("preferred_username", user.username)
        user.email = claims.get("email", user.email)
        user.save()
        return user


    def get_username(self, claims):
        return claims.get("email")