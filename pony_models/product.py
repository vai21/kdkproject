from pony.orm import *
from pony_models import db


class MainCategory(db.Entity):
    name = Required(str)
    subCategory = Set("SubCategory")


class SubCategory(db.Entity):
    name = Required(str)
    mainCategory = Required(MainCategory)
    type = Required(str)
    products = Set("Product")


class Product(db.Entity):
    name = Required(str)
    subCategory = Required(SubCategory)
    image = Required(str)


db.generate_mapping(create_tables=True)


