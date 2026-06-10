from flask_login import UserMixin

from extensions import db


class User(UserMixin, db.Model):

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    steam_id = db.Column(
        db.String(32),
        unique=True,
        nullable=False
    )

    nickname = db.Column(
        db.String(100)
    )

    avatar = db.Column(
        db.String(500)
    )