from web import app, sio, sio_rooms, auth, updates_list
from web.forms import FileForm, LoginForm
from web.file_manager.manager import allowed_file, zip_check, transfer_xlsx, create_folders
from flask import render_template, flash, session, redirect, url_for, request, send_file
from werkzeug.exceptions import HTTPException
from werkzeug.utils import secure_filename
from pathlib import Path
from lib.vk_billing.main import usr_billings
import os
import logging as log
import shutil


@app.context_processor
def inject_data_to_template():
    data = {
        'change_text': updates_list
    }

    return data


@app.route('/', methods=["GET", "POST"])
def index():
    session['validate'] = False
    if session.get('username') is None:
        return redirect(url_for('login'))

    usr_billings.create_billing()

    tenantes = []
    file_name = None
    form = FileForm()

    if form.validate_on_submit():

        file = form.file.data
        save_path = os.path.join(app.config['UPLOAD_FOLDER'], session['username'], secure_filename(file.filename))
        create_folders()
        file.save(save_path)

        if allowed_file(file.filename) and zip_check():
            rep_folder = os.path.join(Path(__file__).parents[1], 'results', session['username'], 'output_reports')
            session['validate'] = True
            file_name = file.filename
        else:
            session['validate'] = False
            shutil.rmtree(os.path.join(app.config['UPLOAD_FOLDER'], session['username']))

            flash("format error")
            return render_template('content.html', form=form, tenantes=tenantes, file_name=file_name)

        if os.path.isdir(rep_folder):
            shutil.rmtree(rep_folder)

        transfer_xlsx()
        tenantes = usr_billings.get_tenantes()

    return render_template('content.html', form=form, tenantes=tenantes, file_name=file_name)


@app.route('/download', methods=["GET", "POST"])
def download():
    id_rep = request.args.get('id')

    f_path, f_name = usr_billings.get_billing().get_output_file_path(id_rep)
    if f_path != '':
        return send_file(f_path, as_attachment=True, download_name=f_name)
    else:
        return app.response_class(response="No file", status=400, mimetype='text/plain')


@app.route('/login', methods=["GET", "POST"])
def login():
    if session.get('username'):
        return redirect(url_for('index'))

    form = LoginForm()
    if form.validate_on_submit():
        login_ad = auth.login_ad(form.username.data, form.password.data)
        if login_ad.get('code') == 1:
            session['username'] = form.username.data

            flash('Welcome {}'.format(session['username']))
            return redirect(url_for('index'))
        else:
            flash('Invalid Credentials', 'error')

    return render_template('login.html', form=form)


@app.route('/logout', methods=['GET'])
def log_out():
    if 'username' in session:
        log.info("Logged out user {}".format(session['username']))

        usr_billings.remove_billing(session['username'])
        session['username'] = ''

    return redirect(url_for('login'))


@sio.on('start_generate')
def start_generate():
    try:
        usr_billings.get_billing().make_reports()
    except FileNotFoundError:
        err_text = "Error: Can't find a file to start generate reports"
        log.critical(err_text)

        sio.emit('flash', err_text, to=session['username'])
        return

    if usr_billings.get_billing().generate_success:
        session['validate'] = False
        sio.emit('output_reports', (usr_billings.get_billing().reports, usr_billings.get_billing().reports_zip),
                 to=session['username'])
    else:
        error_messages = ";".join(usr_billings.get_billing().self.generate_error_messages)
        sio.emit('flash', error_messages, to=session['username'])


@sio.on('socket_connect')
def socket_connected():
    if session.get('username') is not None:
        sio_rooms.join(session['username'])
        sio.emit("connect_confirmation", "SocketIO - server is available", to=session['username'])


@sio.on('disconnect')
def socket_disconnect():
    sio_rooms.leave(session['username'])
    log.debug('Client \'{}\' disconnected'.format(session.get('username')))


@app.route('/health', methods=["GET"])
def health_check():
    return app.response_class(response="OK", status=200, mimetype='text/plain')


@app.errorhandler(HTTPException)
def error_http_exception(e):
    log.error("HTTP-fault: {0}".format(str(e.code)))

    if e.description == 'The CSRF session token is missing.':
        return redirect(url_for('index'))
