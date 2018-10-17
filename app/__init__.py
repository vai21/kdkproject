import os
import sys

from flask import Flask, render_template, Blueprint, send_from_directory
from flask.ext.sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config.from_object('config.DevelopmentConfig')
# app.config.from_object('config.ProductionConfig')
app.config['UPLOAD_FOLDER'] = 'assets/'
db = SQLAlchemy(app)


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


@app.errorhandler(404)
def not_found(error):
    return render_template('404.html'), 404


from app.accounts.controllers import mod as accounts_module
app.register_blueprint(accounts_module)

from app.guaranty.controllers import mod as guaranty_module
app.register_blueprint(guaranty_module)

from app.main_category.controllers import mod as main_category_module
app.register_blueprint(main_category_module)

from app.sub_category.controllers import mod as sub_category_module
app.register_blueprint(sub_category_module)


@app.route('/public/<filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)


# Later on you'll import the other blueprints the same way:
# from app.comments.views import mod as commentsModule
#from app.posts.views import mod as postsModule
#app.register_blueprint(commentsModule)
#app.register_blueprint(postsModule)
