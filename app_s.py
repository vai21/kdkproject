# import logging
#
# from flask import Flask, render_template, request, redirect, url_for
# from flask.ext.sqlalchemy import SQLAlchemy
#
#
# # import os
# from wtforms.validators import Email, ValidationError
# from app.common import constants
#
# logger = logging.getLogger(__name__)
#
#
# app = Flask(__name__)
# # app.config.from_object(os.environ['APP_SETTINGS'])
# app.config.from_object('config.DevelopmentConfig')
# db = SQLAlchemy(app)
#
#
#
#
#
# if __name__ == '__main__':
#     import logging
#     from logging.handlers import RotatingFileHandler
#     file_handler = RotatingFileHandler('logs/flask.log', maxBytes=1024 * 1024 * 100, backupCount=20)
#     file_handler.setLevel(logging.ERROR)
#     formatter = logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s")
#     file_handler.setFormatter(formatter)
#     app.logger.addHandler(file_handler)
#     app.logger.setLevel(logging.DEBUG)
#     app.run()
