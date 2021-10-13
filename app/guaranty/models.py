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
Date = db.Date
Datetime = db.DateTime


class Guaranty(Base):
    __tablename__ = 'guaranty'

    id = Column(Integer, primary_key=True)
    kd_number = Column(String(100), nullable=False, unique=True)
    name = Column(String(100), nullable=False)
    address = Column(Text(), nullable=False)
    phone = Column(String(50), nullable=False)
    city = Column(String(100), nullable=True)
    buying_date = Column(Date(), nullable=False)
    store_name = Column(String(100), nullable=False)
    store_address = Column(Text(), nullable=False)
    item_type = Column(String(100), nullable=False)
    item_model = Column(String(100), nullable=False)
    serial_number = Column(String(100), nullable=True)
    reg_number = Column(String(100), nullable=True)
    created_at = Column(Datetime(), nullable=True, default=datetime.utcnow)
    updated_at = Column(Datetime(), nullable=True, default=datetime.utcnow)
    comments = relationship('Comment', backref='guaranty', lazy='dynamic')

    def __init__(self, kd_number, name, address, phone, city, buying_date, store_name, store_address, item_type,
                 item_model, serial_number, reg_number):
        self.kd_number = kd_number
        self.name = name
        self.address = address
        self.phone = phone
        self.city = city
        self.buying_date = buying_date
        self.store_name = store_name
        self.store_address = store_address
        self.item_type = item_type
        self.item_model = item_model
        self.serial_number = serial_number
        self.reg_number = reg_number

    def __repr__(self):
        return '<id {}>'.format(self.id)

    @property
    def locale_buying_date(self):
        if self.buying_date:
            try:
                return self.buying_date.strftime("%d/%m/%Y")
            except:
                return self.buying_date
        return ""

    @property
    def locale_created_date(self):
        if self.created_at:
            return self.created_at.strftime("%d/%m/%Y")

        return ""

    @property
    def serialize(self):
        """Return object data in easily serializeable format"""
        return {
            'id': self.id,
            'kd_number': self.kd_number,
            'name': self.name,
            'address': self.address,
            'phone': self.phone,
            'city': self.city,
            'buying_date': str(self.locale_buying_date),
            'created_date': str(self.locale_created_date),
            'store_name': self.store_name,
            'store_address': self.store_address,
            'item_type': self.item_type,
            'item_model': self.item_model,
            'serial_number': self.serial_number,
            'reg_number': self.reg_number,
            # This is an example how to deal with Many2Many relations
            'comments': self.serialize_comment
        }

    @property
    def serialize_comment(self):
        return [item.serialize for item in self.comments]

    @property
    def serialize_excel(self):
        """Return object data in easily serializeable format"""
        return {
            'kd_number': self.kd_number,
            'name': self.name,
            'address': self.address,
            'phone': self.phone,
            'city': self.city,
            'buying_date': str(self.locale_buying_date),
            'created_date': str(self.locale_created_date),
            'store_name': self.store_name,
            'store_address': self.store_address,
            'item_type': self.item_type,
            'item_model': self.item_model,
            'serial_number': self.serial_number,
            'reg_number': self.reg_number,
            'comments': self.serialize_comment_excel
        }

    @property
    def serialize_comment_excel(self):
        str_temp = ""
        for item in self.comments:
            datetime_obj_utc = timezone('UTC').localize(item.created_at)
            now_bangkok = datetime_obj_utc.astimezone(timezone('Asia/Bangkok'))
            date = now_bangkok.strftime("%d/%m/%Y %H:%M:%S")

            username_str = ""
            if item.users:
                username_str = item.users.username

            str_temp += "\n{" + item.content + ", " + username_str + ", " + str(date) + "}"
        return str_temp[1:]


class Comment(Base):
    __tablename__ = 'comment'

    id = Column(Integer, primary_key=True)
    content = Column(Text(), nullable=False)
    guaranty_id = Column(Integer, ForeignKey('guaranty.id'))
    guaranties = relationship('Guaranty', backref=backref('guaranty', lazy='dynamic'))
    user_id = Column(Integer, ForeignKey('user.id'))
    users = relationship('User', backref=backref('user', lazy='dynamic'))
    created_at = Column(Datetime(), nullable=True, default=datetime.utcnow)
    updated_at = Column(Datetime(), nullable=True, default=datetime.utcnow)

    def __init__(self, content, guaranties, user):
        self.content = content
        self.guaranties = guaranties
        self.users = user

    def __repr__(self):
        return '<id {}>'.format(self.id)

    @property
    def serialize(self):
        datetime_obj_utc = timezone('UTC').localize(self.created_at)
        now_bangkok = datetime_obj_utc.astimezone(timezone('Asia/Bangkok'))
        # date = now_bangkok.strftime("%d/%m/%Y %H:%M:%S")
        date = now_bangkok.strftime("%c")

        username_str = ""
        if self.users:
            username_str = self.users.username

        """Return object data in easily serializeable format"""
        return {
            'id': self.id,
            'content': self.content,
            'user': username_str,
            'created_at': str(date),
        }
