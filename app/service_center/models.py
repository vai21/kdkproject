from app import db

Base = db.Model


class City(Base):
    __tablename__ = 'city'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String())


class ServiceCenter(Base):
    __tablename__ = 'servicecenter'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String())
    address = db.Column(db.String())
    phone = db.Column(db.String())
    city = db.Column(db.Integer, db.ForeignKey('city.id'))


class Dealer(Base):
    __tablename__ = 'dealer'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String())
    address = db.Column(db.String())
    phone = db.Column(db.String())
    city = db.Column(db.Integer, db.ForeignKey('city.id'))


class ServiceCenterVersion(Base):
    __tablename__ = 'servicecenterversion'

    id = db.Column(db.Integer, primary_key=True)
    version = db.Column(db.Integer)
    current = db.Column(db.Boolean)
