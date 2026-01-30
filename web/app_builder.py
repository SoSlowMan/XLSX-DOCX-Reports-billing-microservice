from flask import Flask
from flask_wtf.csrf import CSRFProtect
from flask_socketio import SocketIO, join_room, leave_room
from web.config import AppConfig
from web import auth
from pathlib import Path
import markdown
import logging as log
import secrets
import sys
import datetime
import os


class CustomFormatter(log.Formatter):
    black = "\x1b[90m"
    black_bold = "\x1b[30m"
    white = "\x1b[38;20m"
    white_bold = "\033[1m"
    grey = "\x1b[90m"
    yellow = "\x1b[33;20m"
    red = "\x1b[31;20m"
    red_bold = "\x1b[31;1m"

    bg_yellow = "\x1b[103m"
    bg_pink = "\x1b[41m"
    bg_black = "\x1b[40m"

    close = "\x1b[0m"

    format = '%(levelname)s - %(name)s -- %(message)s'
    format_info = '%(levelname)s  - %(name)s -- %(message)s'
    format_error_details = ' --- %(threadName)s|->%(filename)s/%(funcName)s:%(lineno)d'

    FORMATS = {
        log.DEBUG: grey + format + close,
        log.INFO: white + format_info + close,
        log.WARNING: black_bold + bg_yellow + format + close,
        log.ERROR: red_bold + bg_black + format + format_error_details + close,
        log.CRITICAL: black_bold + bg_pink + format + format_error_details + close
    }

    def format(self, record):
        log_fmt = self.FORMATS.get(record.levelno)
        formatter = log.Formatter(log_fmt)
        return formatter.format(record)


class SocketioRoomsClass:
    def __init__(self):
        self.join = join_room
        self.leave = leave_room


def build_app():
    app = Flask(__name__)
    if not AppConfig.PROD:
        app.debug = True
    app.secret_key = secrets.token_hex(12)
    app.permanent_session_lifetime = datetime.timedelta(minutes=20)
    app.config['UPLOAD_FOLDER'] = os.path.join(Path(__file__).parents[1], 'upload')
    app.config['MAX_CONTENT_LENGTH'] = 40 * 1024 * 1024

    # Log config
    root_log = log.getLogger()
    root_log.setLevel(log.DEBUG)
    handler = log.StreamHandler(sys.stdout)
    handler.setLevel(log.DEBUG)
    handler.setFormatter(CustomFormatter())
    root_log.addHandler(handler)

    csrf = CSRFProtect()
    csrf.init_app(app)

    # Socket
    socketio = SocketIO(app, ping_timeout=5, ping_interval=5, max_http_buffer_size=1e8)
    socketio_rooms = SocketioRoomsClass()

    # Directories
    if not os.path.isdir(app.config['UPLOAD_FOLDER']):
        os.mkdir(app.config['UPLOAD_FOLDER'])

    file_path = os.path.join(Path(__file__).parents[1], 'CHANGELOG.md')
    with open(file_path, 'r') as changelog:
        updates_list = changelog.read()
    changelog.close()

    # Other params
    updates_list = markdown.Markdown().convert(updates_list)
    auth_prov = auth.AuthProvider()

    return app, auth_prov, updates_list, socketio, socketio_rooms, csrf
