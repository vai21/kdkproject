import os
import sys
from datetime import timedelta

from flask import Flask, session
from flask_recaptcha import ReCaptcha
from flask_sqlalchemy import SQLAlchemy
from flask_wtf import CsrfProtect

app = Flask(__name__)
app.config.from_object('config.DevelopmentConfig')
# app.config.from_object('config.ProductionConfig')

db = SQLAlchemy(app)
csrf = CsrfProtect(app)
recaptcha = ReCaptcha(app=app)

not_safe_words = [';', "'", '"', '<', '>', '(', ')', ',', 'script', 'svg', 'alert',
            'confirm', 'prompt', 'onload', 'onmouseover', 'onfocus', 'onerror']

def check_input(input):
    for not_safe_word in not_safe_words:
        if input.find(not_safe_word) != -1:
            return False
    return True

@app.before_request
def before_request():
    session.permanent = True
    app.permanent_session_lifetime = timedelta(hours=8)
    session.modified = True

@app.after_request
def apply_caching(response):
    response.headers["X-Frame-Options"] = "SAMEORIGIN"
    response.headers['X-XSS-Protection'] = '1; mode=block'
    return response

########################
# Configure Secret Key #
########################
def install_secret_key(app, filename='secret_key'):
    """Configure the SECRET_KEY from a file
    in the instance directory.

    If the file does not exist, print instructions
    to create it from a shell with a random key,
    then exit.
    """
    filename = os.path.join(app.instance_path, filename)

    try:
        app.config['SECRET_KEY'] = open(filename, 'rb').read()
    except IOError:
        print('Error: No secret key. Create it with:')
        full_path = os.path.dirname(filename)
        if not os.path.isdir(full_path):
            print('mkdir -p {filename}'.format(filename=full_path))
        print('head -c 24 /dev/urandom > {filename}'.format(filename=filename))
        sys.exit(1)


# if not app.config['DEBUG']:
#     install_secret_key(app)


# @app.errorhandler(404)
# def not_found(error):
#     return render_template('404.html'), 404


from app.accounts.controllers import mod as accounts_module
app.register_blueprint(accounts_module)

from app.guaranty.controllers import mod as guaranty_module
app.register_blueprint(guaranty_module)

from app.catalog.controllers import mod as main_catalog_module
app.register_blueprint(main_catalog_module)

from app.service_center.controllers import mod as mod_service_center_module
app.register_blueprint(mod_service_center_module)

from app.dealer.controllers import mod as mod_dealer_module
app.register_blueprint(mod_dealer_module)

from app.banner.controllers import mod as mod_banner_module
app.register_blueprint(mod_banner_module)

from app.model_made.controllers import mod as mod_model_made_module
app.register_blueprint(mod_model_made_module)

from app.guaranty.controllers import mod_v2 as mod_guaranty_v2
app.register_blueprint(mod_guaranty_v2)

from app.catalog.controllers import mod_view as mod_catalog_view_module
app.register_blueprint(mod_catalog_view_module)

from app.service_center.controllers import mod_view as mod_service_center_view_module
app.register_blueprint(mod_service_center_view_module)

from app.banner.controllers import mod_view as mod_dealer_view_module
app.register_blueprint(mod_dealer_view_module)

from app.banner.controllers import mod_spec as mod_spec_module
app.register_blueprint(mod_spec_module)

from app.banner.controllers import mod_pp as mod_pp_module
app.register_blueprint(mod_pp_module)

