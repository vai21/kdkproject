from app import db

Base = db.Model


class ModelMade(Base):
    __tablename__ = 'modelmade'

    id = db.Column(db.Integer, primary_key=True)
    model = db.Column(db.String())
    madein = db.Column(db.String())


class ModelMadeVersion(Base):
    __tablename__ = 'modelmadeversion'

    id = db.Column(db.Integer, primary_key=True)
    version = db.Column(db.Integer)
    current = db.Column(db.Boolean)
