import os

SECRET_KEY_VALUE = 'cyanukuviwhp1d8p0cp#(gjnyc48qsfu9*2oxjpq3ip6l8b!+57$1+labsid'

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

THREADS_PER_PAGE = 2

ADMINS = frozenset(['usman@cyanlabsid.com'])


CSRF_ENABLED = True
CSRF_SESSION_KEY = "secret"


class Config(object):
    DEBUG = False
    TESTING = False
    CSRF_ENABLED = True
    SECRET_KEY = SECRET_KEY_VALUE
    # SQLALCHEMY_DATABASE_URI = os.environ['DATABASE_URL']
    SQLALCHEMY_DATABASE_URI = 'postgresql://localhost/kdk?user=cyan&password=5S8hgRj6bgVwRW'


class ProductionConfig(Config):
    DEBUG = False


class StagingConfig(Config):
    DEVELOPMENT = True
    DEBUG = True


class DevelopmentConfig(Config):
    DEVELOPMENT = True
    DEBUG = True


class TestingConfig(Config):
    TESTING = True
