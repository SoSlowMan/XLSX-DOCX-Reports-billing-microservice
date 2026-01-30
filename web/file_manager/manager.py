import os
from web import app
import zipfile
import shutil
from pathlib import Path
from flask import session


def allowed_file(filename):
    ALLOWED_EXTENSIONS = {'xlsx', 'zip'}
    return '.' in filename and \
        filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def zip_check():
    upload_path = os.path.join(app.config['UPLOAD_FOLDER'], session['username'])
    filename = os.listdir(upload_path)[0]
    if ('.' in filename) and (filename.rsplit('.', 1)[1].lower() == 'zip'):
        extensions = 'xlsx'
        zip_file = zipfile.ZipFile(os.path.join(upload_path, filename), 'r')
        for file in zip_file.namelist():
            if file.endswith(extensions):
                zip_file.extract(file, upload_path)
        zip_file.close()

    if len(os.listdir(upload_path)) == 0:
        return False
    else:
        return True


def transfer_xlsx():
    filenames = []

    dst = os.path.join(Path(__file__).parents[2], 'source_data', session['username'])

    for filename in os.listdir(dst):
        file_path = os.path.join(dst, filename)
        if os.path.isfile(file_path) or os.path.islink(file_path):
            os.unlink(file_path)

    upload_path = os.path.join(app.config['UPLOAD_FOLDER'], session['username'])
    for files in enumerate(os.listdir(upload_path)):
        if ('.' in files[1]) and (files[1].rsplit('.', 1)[1].lower() == 'xlsx'):
            if not os.path.isdir(dst):
                os.mkdir(dst)
            shutil.copyfile(os.path.join(upload_path, files[1]),
                            os.path.join(dst, files[1]))
            filenames.append(files[1])
    shutil.rmtree(upload_path)
    return filenames


def create_folders():
    result_path = os.path.join(Path(__file__).parents[2], 'results')
    if not os.path.isdir(result_path):
        os.mkdir(result_path)

    upload_path = os.path.join(app.config['UPLOAD_FOLDER'], session['username'])
    if not os.path.isdir(upload_path):
        os.mkdir(upload_path)

    user_path = os.path.join(result_path, session['username'])
    if not os.path.isdir(user_path):
        os.mkdir(user_path)

    source_folder = os.path.join(Path(__file__).parents[2], 'source_data')
    if not os.path.isdir(source_folder):
        os.mkdir(source_folder)

    dst = os.path.join(source_folder, session['username'])
    if not os.path.isdir(dst):
        os.mkdir(dst)
