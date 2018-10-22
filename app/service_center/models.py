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


class ServiceCenterPhone(Base):
    __tablename__ = 'servicecenterphone'

    id = db.Column(db.Integer, primary_key=True)
    phone = db.Column(db.String())
    servicecenter = db.Column(db.Integer, db.ForeignKey('servicecenter.id'))


class ServiceCenterFax(Base):
    __tablename__ = 'servicecenterfax'

    id = db.Column(db.Integer, primary_key=True)
    fax = db.Column(db.String())
    servicecenter = db.Column(db.Integer, db.ForeignKey('servicecenter.id'))


class ServiceCenterVersion(Base):
    __tablename__ = 'servicecenterversion'

    id = db.Column(db.Integer, primary_key=True)
    version = db.Column(db.Integer)
    current = db.Column(db.Boolean)
