from app import db

Base = db.Model


class Dealer(Base):
    __tablename__ = 'dealer'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String())
    address = db.Column(db.String())
    phone = db.Column(db.String())
    city = db.Column(db.Integer, db.ForeignKey('city.id'))


class DealerPhone(Base):
    __tablename__ = 'dealerphone'

    id = db.Column(db.Integer, primary_key=True)
    phone = db.Column(db.String())
    dealer = db.Column(db.Integer, db.ForeignKey('dealer.id'))


class DealerFax(Base):
    __tablename__ = 'dealerfax'

    id = db.Column(db.Integer, primary_key=True)
    fax = db.Column(db.String())
    dealer = db.Column(db.Integer, db.ForeignKey('dealer.id'))


class DealerVersion(Base):
    __tablename__ = 'dealerversion'

    id = db.Column(db.Integer, primary_key=True)
    version = db.Column(db.Integer)
    current = db.Column(db.Boolean)
