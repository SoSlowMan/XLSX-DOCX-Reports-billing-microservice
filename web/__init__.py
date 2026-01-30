from web.app_builder import build_app

app, auth, updates_list, sio, sio_rooms, csrf = build_app()

from web import routes

print("\n\033[92mLocal run on http://localhost:8080/\033[0m\n")
