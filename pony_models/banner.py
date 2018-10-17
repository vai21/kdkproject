from pony.orm import *
from pony_models import db


class Banner(db.Entity):
    name = Required(str)
    src = Required(str)


db.generate_mapping(create_tables=True)
