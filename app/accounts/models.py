# from sqlalchemy.ext.declarative import declarative_base
# from sqlalchemy import Column, Integer, String, Text, ForeignKey
# from sqlalchemy.orm import relationship, backref
#
# Base = declarative_base()

from datetime import datetime
from pytz import timezone

# For Database Migration
from app import db
Base = db.Model
Column = db.Column
Integer = db.Integer
String = db.String
Text = db.Text
ForeignKey = db.ForeignKey
relationship = db.relationship
backref = db.backref
Datetime = db.DateTime


class LevelUser(Base):
    __tablename__ = 'level_user'

    id = Column(Integer, primary_key=True)
    name = Column(String())
    created_at = Column(Datetime(), nullable=True, default=datetime.utcnow)
    updated_at = Column(Datetime(), nullable=True, default=datetime.utcnow)
    # users = relationship('User', backref='user_priev', lazy='dynamic')

    def __init__(self, name):
        self.name = name

    def __repr__(self):
        return '<id {}>'.format(self.id)


class User(Base):
    __tablename__ = 'user'

    _salt = "WfX8ipxXDA"

    id = Column(Integer, primary_key=True)
    username = Column(String(100), nullable=False, unique=True)
    email = Column(String(200), nullable=False)
    password = Column(String(100), nullable=False)
    salt = Column(String(10), default="WfX8ipxXDA", nullable=False)
    address = Column(Text(), nullable=True)
    level_user_id = Column(Integer, ForeignKey('level_user.id'))
    level_user = relationship('LevelUser', backref=backref('level_user', lazy='dynamic'))
    created_at = Column(Datetime(), nullable=True, default=datetime.utcnow)
    updated_at = Column(Datetime(), nullable=True, default=datetime.utcnow)

    def __init__(self, username, email, password, address, level_user):
        from app.common.util import PixUtil
        password = PixUtil.generate_hash_sha256(password + self._salt)

        self.username = username
        self.email = email
        self.password = password
        self.address = address
        self.level_user = level_user

    def get_salt(self):
        return self._salt

    def check_password(self, password):
        from app.common.util import PixUtil
        password = PixUtil.generate_hash_sha256(password + self._salt)

        return self.password == password

    def __repr__(self):
        return '<id {}>'.format(self.id)

"""""
INSERT INTO "user"(
            username, email, password, salt, address, level_user_id)
    VALUES ('admin', 'admin@kdkservice.co.id', '40f751c0885a978f7203a8e7c5c1fded4e3c68992505a9081a36441ab70946c0', 'WfX8ipxXDA', '', 1);

"""

class LogAdmin(Base):
    __tablename__ = 'log_admin'

    id = Column(Integer, primary_key=True)
    username = Column(String(100), nullable=False, unique=True)
    description = Column(Text(), nullable=True)
    created_at = Column(Datetime(), nullable=True, default=datetime.utcnow)

    def __init__(self, username, description):
        self.username = username
        self.description = description

    def __repr__(self):
        return '<id {}>'.format(self.id)
