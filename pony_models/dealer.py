from pony.orm import *
from pony_models import db


class City(db.Entity):
    name = Required(str)
    dealers = Set("Dealer")


class Dealer(db.Entity):
    name = Required(str)
    address = Required(str)
    phone = Required(str)
    city = Required(City)


db.generate_mapping(create_tables=True)
