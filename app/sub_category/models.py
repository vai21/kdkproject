from app import db

Base = db.Model


class SubCategory(Base):
    __tablename__ = 'subcategory'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String())
    maincategory = db.Column(db.Integer, db.ForeignKey('maincategory.id'))
    type = db.Column(db.String())
