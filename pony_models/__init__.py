from pony.orm import *

db = Database()
db.bind(provider='postgres', user='postgres', password='12345678', host='localhost', database='kdk', port='5432')
