from app import db

Base = db.Model


class Banner(Base):
    __tablename__ = 'banner'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String())
    src = db.Column(db.String())


class BannerVersion(Base):
    __tablename__ = 'bannerversion'

    id = db.Column(db.Integer, primary_key=True)
    version = db.Column(db.Integer)
    current = db.Column(db.Boolean)


class Specification(Base):
    __tablename__ = 'specification'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String())
    src = db.Column(db.String())


class SpecificationVersion(Base):
    __tablename__ = 'specificationversion'

    id = db.Column(db.Integer, primary_key=True)
    version = db.Column(db.Integer)
    current = db.Column(db.Boolean)
