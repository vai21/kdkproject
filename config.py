import os

SECRET_KEY_VALUE = 'cyanukuviwhp1d8p0cp#(gjnyc48qsfu9*2oxjpq3ip6l8b!+57$1+labsid'

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

THREADS_PER_PAGE = 2

ADMINS = frozenset(['usman@cyanlabsid.com'])


CSRF_ENABLED = True

RECAPTCHA_SITE_KEY_VALUE = '6Ldn9UsUAAAAABjxqbcBReCgIksGEjjIBcCUEcWm'
RECAPTCHA_SECRET_KEY_VALUE = '6Ldn9UsUAAAAANOChpYALOR7FwfNoFUvxOaMb67a'


class Config(object):
    DEBUG = False
    TESTING = False
    CSRF_ENABLED = True
    SECRET_KEY = SECRET_KEY_VALUE
    # SQLALCHEMY_DATABASE_URI = os.environ['DATABASE_URL']
    SQLALCHEMY_DATABASE_URI = 'postgresql://localhost:5432/kdk?user=cyan&password=5S8hgRj6bgVwRW'
    SESSION_COOKIE_SECURE = False
    RECAPTCHA_SITE_KEY = RECAPTCHA_SITE_KEY_VALUE
    RECAPTCHA_SECRET_KEY = RECAPTCHA_SECRET_KEY_VALUE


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
