from django.shortcuts import render, redirect
from .forms import RegisterForm
from .keycloak_client import keycloak_admin
from django.conf import settings
from .keycloak_client import keycloak_openid
from keycloak import KeycloakAdmin
from django.http import JsonResponse
from services.keycloak_service import get_all_users, update_user, delete_user, get_user_by_id
from django.http import HttpResponse



def register(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            data = form.cleaned_data
            keycloak_admin.create_user({
                "username": data["username"],
                "email": data["email"],
                "enabled": True,
                "credentials": [{
                    "type": "password",
                    "value": data["password"],
                    "temporary": False,
                }],
            })
            return redirect("login")
    else:
        form = RegisterForm()
    return render(request, "accounts/register.html", {"form": form, "user": request.user})

def login(request):
    redirect_uri = "http://localhost:8000/accounts/callback/"
    auth_url = keycloak_openid.auth_url(redirect_uri=redirect_uri)
    return redirect(auth_url)

def callback(request):
    code = request.GET.get("code")
    redirect_uri = "http://localhost:8000/accounts/callback/"
    token = keycloak_openid.token(
        grant_type="authorization_code",
        code=code,
        redirect_uri=redirect_uri
    )
    userinfo = keycloak_openid.userinfo(token["access_token"])
    return render(request, "accounts/profile.html", {"user": userinfo})

def list_users(request):
    users = get_all_users()
    return render(request, "accounts/user_list.html", {"users": users})

# @login_required
def logout_view(request):
    if not request.session.get("oidc_id_token"):
        # Chưa có id_token → user chưa login
        return HttpResponse("Người dùng chưa đăng nhập", status=400)

    id_token = request.session["oidc_id_token"]
    realm = "myrealm"
    logout_url = f"http://127.0.0.1:8080/realms/{realm}/protocol/openid-connect/logout?id_token_hint={id_token}"

    # Xóa session Django
    from django.contrib.auth import logout
    logout(request)

    return redirect(logout_url)

# def logout_view(request):
#     id_token = request.session.get("oidc_id_token")
#     request.session.flush()

#     keycloak_logout = (
#         f"{settings.OIDC_OP_LOGOUT_ENDPOINT}"
#         f"?id_token_hint={id_token}"
#         f"&post_logout_redirect_uri={request.build_absolute_uri('/')}"
#     )
#     return redirect(keycloak_logout)

def edit_user(request, user_id):
    user = get_user_by_id(user_id)  

    if request.method == "POST":
        data = {
            "firstName": request.POST.get("first_name"),
            "lastName": request.POST.get("last_name"),
            "email": request.POST.get("email"),
        }
        update_user(user_id, data)
        return redirect("list_users")

    return render(request, "accounts/edit_user.html", {"user": user})

def delete_user_view(request, user_id):
    delete_user(user_id)
    return redirect("list_users")
