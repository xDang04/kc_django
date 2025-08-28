from keycloak import KeycloakAdmin, KeycloakConnectionError

def get_keycloak_admin():
    return KeycloakAdmin(
        server_url="http://keycloak:8080/",   #docker
        # server_url="http://127.0.0.1:8080/",     #local
        client_id="django-app",      
        client_secret_key="QEFzhiAyEQViGtJNVjUcrkEHpNjxnPsy",
        realm_name="myrealm",           
        verify=True
    )

# Ví dụ: lấy list user trong myrealm
def get_all_users():
    admin = get_keycloak_admin()
    return admin.get_users()


def get_user_by_id(user_id):
    admin = get_keycloak_admin()
    return admin.get_user(user_id)

def update_user(user_id, data):
    admin = get_keycloak_admin()
    """
    data ví dụ:
    {
        "firstName": "New First",
        "lastName": "New Last",
        "email": "new@email.com"
    }
    """
    admin.update_user(user_id=user_id, payload=data)

def delete_user(user_id):
    admin = get_keycloak_admin()
    admin.delete_user(user_id=user_id)