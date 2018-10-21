from app import db

Base = db.Model


class Dealer(Base):
    __tablename__ = 'dealer'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String())
    address = db.Column(db.String())
    phone = db.Column(db.String())
    city = db.Column(db.Integer, db.ForeignKey('city.id'))


class DealerVersion(Base):
    __tablename__ = 'dealerversion'

    id = db.Column(db.Integer, primary_key=True)
    version = db.Column(db.Integer)
    current = db.Column(db.Boolean)
