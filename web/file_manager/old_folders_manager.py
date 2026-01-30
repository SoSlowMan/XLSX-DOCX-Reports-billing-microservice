import os
import yaml
from threading import Thread, Event
from pathlib import Path
import shutil
import datetime
import logging as log

basedir = os.path.abspath(os.path.dirname(__file__))
path_lang = os.path.join(basedir, 'manager_config.yaml')
with open(path_lang, encoding="UTF-8") as file:
    config = yaml.safe_load(file)

timer = config.get('clearing_thread', {'time': 86400})


def check_folders():
    data_folder = os.path.join(Path(basedir).parents[1], 'source_data')
    res_folder = os.path.join(Path(basedir).parents[1], 'results')
    delete_old_folders(data_folder)
    delete_old_folders(res_folder)


def delete_old_folders(directory):
    for dirpath, dirnames, filenames in os.walk(directory):
        for file in filenames:
            curpath = os.path.join(dirpath, file)
            file_modified = datetime.datetime.fromtimestamp(os.path.getmtime(curpath))
            if datetime.datetime.now() - file_modified > datetime.timedelta(hours=timer.get('time')):
                os.remove(curpath)


class MyThread(Thread):
    def __init__(self, event):
        Thread.__init__(self)
        self.stopped = event

    def run(self):
        while not self.stopped.wait(timer.get('time')*60*60):
            log.debug("checking for old files")
            check_folders()


def start_thread():
    stopFlag = Event()
    thread = MyThread(stopFlag)
    thread.start()
    # this will stop the timer
    # stopFlag.set()
