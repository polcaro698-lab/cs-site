from flask import (
Blueprint,
redirect,
request,
session,
url_for
)

from flask_login import login_user, logout_user
from dotenv import load_dotenv

import requests
import re
import os

from models import User
from extensions import db

load_dotenv()

auth_bp = Blueprint("auth", __name__)

STEAM_API_KEY = os.getenv("STEAM_API_KEY")

BASE_URL = "http://127.0.0.1:5000"

@auth_bp.route("/login/steam")
def steam_login():


    return redirect(
        "https://steamcommunity.com/openid/login"
        "?openid.ns=http://specs.openid.net/auth/2.0"
        "&openid.mode=checkid_setup"
        "&openid.identity=http://specs.openid.net/auth/2.0/identifier_select"
        "&openid.claimed_id=http://specs.openid.net/auth/2.0/identifier_select"
        f"&openid.return_to={BASE_URL}/auth/steam"
        f"&openid.realm={BASE_URL}"
    )


@auth_bp.route("/auth/steam")
def steam_callback():


    claimed_id = request.args.get(
        "openid.claimed_id"
    )

    if not claimed_id:
        return redirect("/")

    match = re.search(
        r"steamcommunity\.com/openid/id/(\d+)",
        claimed_id
    )

    if not match:
        return redirect("/")

    steam_id = match.group(1)

    response = requests.get(
        "https://api.steampowered.com/ISteamUser/GetPlayerSummaries/v2/",
        params={
            "key": STEAM_API_KEY,
            "steamids": steam_id
        }
    )

    data = response.json()

    players = data["response"]["players"]

    if not players:
        return redirect("/")

    player = players[0]

    user = User.query.filter_by(
        steam_id=steam_id
    ).first()

    if not user:

        user = User(
            steam_id=steam_id,
            nickname=player["personaname"],
            avatar=player["avatarfull"]
        )

        db.session.add(user)
        db.session.commit()

    else:

        user.nickname = player["personaname"]
        user.avatar = player["avatarfull"]

        db.session.commit()

    login_user(user)

    return redirect("/dashboard")


@auth_bp.route("/logout")
def logout():

    logout_user()

    session.clear()

    return redirect("/")

