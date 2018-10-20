from app import db

Base = db.Model


class MainCategory(Base):
    __tablename__ = 'maincategory'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String())
    image = db.Column(db.String())


class SubCategory(Base):
    __tablename__ = 'subcategory'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String())
    image = db.Column(db.String())
    type = db.Column(db.String())
    maincategory = db.Column(db.ForeignKey('maincategory.id'))


class Model(Base):
    __tablename__ = 'model'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String())
    image = db.Column(db.String())
    subcategory = db.Column(db.ForeignKey('subcategory.id'))
    type = db.Column(db.String())
    description = db.Column(db.String())
    dimension = db.Column(db.String())
    specification = db.Column(db.String())


class BannerVersion(Base):
    __tablename__ = 'bannerversion'

    id = db.Column(db.Integer, primary_key=True)
    version = db.Column(db.Integer)
    date_version = db.Column(db.DateTime)


class CatalogVersion(Base):
    __tablename__ = 'catalogversion'

    id = db.Column(db.Integer, primary_key=True)
    version = db.Column(db.Integer)
    current = db.Column(db.Boolean)


class ServiceCenterVersion(Base):
    __tablename__ = 'servicecenterversion'

    id = db.Column(db.Integer, primary_key=True)
    version = db.Column(db.Integer)
    current = db.Column(db.Boolean)


class DealerVersion(Base):
    __tablename__ = 'dealerversion'

    id = db.Column(db.Integer, primary_key=True)
    version = db.Column(db.Integer)
    current = db.Column(db.Boolean)

