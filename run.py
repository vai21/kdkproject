# Run a test server.
from app import app
import logging
from logging.handlers import RotatingFileHandler
from config import BASE_DIR

if __name__ == '__main__':
    file_handler = RotatingFileHandler(BASE_DIR + '/logs/flask.log', maxBytes=1024 * 1024 * 100, backupCount=20)
    file_handler.setLevel(logging.DEBUG)
    formatter = logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s")
    file_handler.setFormatter(formatter)
    app.logger.addHandler(file_handler)
    app.logger.setLevel(logging.DEBUG)
    # app.run()
    app.run(host='0.0.0.0', debug=False)
