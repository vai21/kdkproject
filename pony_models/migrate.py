import datetime

from pony.orm import *

db = Database()
db.bind(provider='postgres', user='cyan', password='5S8hgRj6bgVwRW', host='localhost', database='kdk', port='5432')


# class MainCategory(db.Entity):
#     name = Required(str)
#     image = Required(str)
#     subCategory = Set("SubCategory")
#
#
# class SubCategory(db.Entity):
#     name = Required(str)
#     mainCategory = Required(MainCategory)
#     type = Required(str)
#     image = Required(str)
#     models = Set("Model")
#
#
# class Model(db.Entity):
#     name = Required(str)
#     subCategory = Required(SubCategory)
#     image = Required(str)
#     type = Required(str)
#     description = str
#     dimension = str
#     specification = str
#     graph = str
#
#
# class Banner(db.Entity):
#     name = Required(str)
#     src = Required(str)
#
#
# class City(db.Entity):
#     name = Required(str)
#     dealers = Set("Dealer")
#     serviceCenter = Set("ServiceCenter")
#
#
# class Dealer(db.Entity):
#     name = Required(str)
#     address = Required(str)
#     phone = Required(str)
#     city = Required(City)
#     dealerPhone = Set("DealerPhone")
#     dealerFax = Set("DealerFax")
#
#
# class ServiceCenter(db.Entity):
#     name = Required(str)
#     address = Required(str)
#     phone = Required(str)
#     city = Required(City)
#     serviceCenterPhone = Set("ServiceCenterPhone")
#     serviceCenterFax = Set("ServiceCenterFax")
#
#
# class DealerPhone(db.Entity):
#     phone = Required(str)
#     dealer = Required(Dealer)
#
#
# class DealerFax(db.Entity):
#     fax = Required(str)
#     dealer = Required(Dealer)
#
#
# class ServiceCenterPhone(db.Entity):
#     phone = Required(str)
#     serviceCenter = Required(ServiceCenter)
#
#
# class ServiceCenterFax(db.Entity):
#     fax = Required(str)
#     serviceCenter = Required(ServiceCenter)
#
#
# class BannerVersion(db.Entity):
#     version = Required(int)
#     current = Required(bool)
#
#
# class CatalogVersion(db.Entity):
#     version = Required(int)
#     current = Required(bool)
#
#
# class ServiceCenterVersion(db.Entity):
#     version = Required(int)
#     current = Required(bool)
#
#
# class DealerVersion(db.Entity):
#     version = Required(int)
#     current = Required(bool)
#
#
# class ModelMade(db.Entity):
#     model = Required(str)
#     madeIn = Required(str)
#
#
# class ModelMadeVersion(db.Entity):
#     version = Required(int)
#     current = Required(bool)


class Specification(db.Entity):
    name = Required(str)
    src = Required(str)


class SpecificationVersion(db.Entity):
    version = Required(int)
    current = Required(bool)


db.generate_mapping(create_tables=True)