from pony.orm import *

db = Database()
db.bind(provider='postgres', user='postgres', password='12345678', host='localhost', database='kdk', port='5433')


class MainCategory(db.Entity):
    name = Required(str)
    image = Required(str)
    subCategory = Set("SubCategory")


class SubCategory(db.Entity):
    name = Required(str)
    mainCategory = Required(MainCategory)
    type = Required(str)
    image = Required(str)
    models = Set("Model")


class Model(db.Entity):
    name = Required(str)
    subCategory = Required(SubCategory)
    image = Required(str)


class Banner(db.Entity):
    name = Required(str)
    src = Required(str)


class City(db.Entity):
    name = Required(str)
    dealers = Set("Dealer")


class Dealer(db.Entity):
    name = Required(str)
    address = Required(str)
    phone = Required(str)
    city = Required(City)


db.generate_mapping(create_tables=True)
