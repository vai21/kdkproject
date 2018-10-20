import datetime

from pony.orm import *

db = Database()
db.bind(provider='postgres', user='postgres', password='12345678', host='localhost', database='kdk', port='5432')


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
    type = Required(str)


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


class BannerVersion(db.Entity):
    version = Required(int)
    date_version = Required(datetime.datetime, default=datetime.datetime.now())


class CatalogVersion(db.Entity):
    version = Required(int)
    current = Required(bool)


class ServiceCenterVersion(db.Entity):
    version = Required(int)
    current = Required(bool)


class DealerVersion(db.Entity):
    version = Required(int)
    current = Required(bool)


db.generate_mapping(create_tables=True)
