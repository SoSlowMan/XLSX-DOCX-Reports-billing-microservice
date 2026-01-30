from waitress import serve
from web import app
from web.file_manager.old_folders_manager import start_thread

start_thread()
serve(app, port=8080)
