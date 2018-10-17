from app import db

Base = db.Model


class MainCategory(Base):
    __tablename__ = 'maincategory'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String())
    image = db.Column(db.String())
