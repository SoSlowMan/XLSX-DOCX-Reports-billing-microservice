from collections import defaultdict
from web.config import AppConfig
import logging as log
import datetime
import requests
import json


class AuthProvider:
    def __init__(self):
        self.login_tries = defaultdict(int)
        self.timeout_sec = 120
        self.fail_tries = 4
        self.timeout = {}

    def __security(self, username):
        if self.login_tries[username] >= self.fail_tries:
            self.timeout[username] = datetime.datetime.now() + datetime.timedelta(seconds=self.timeout_sec)
            return {'code': 0, 'data': "Blocking login: {} sec".format(self.timeout_sec)}

        self.login_tries[username] += 1
        return {'code': 1}

    def _do_ad_login(self, username, password):
        try:
            url_ad = AppConfig.AD_URL
            headers = {
                "Content-Type": "application/json",
                "X-API-KEY": "456"
            }
            post_data = {
                "name": "{}@korusconsulting.ru".format(username),
                "password": password
            }

            r = requests.post(url_ad, data=json.dumps(post_data), headers=headers)
            if r.status_code == 200:
                return {'code': 1, 'data': json.loads(r.text)}
            else:
                error_text = "{0}".format(r.text)
                log.error(error_text)
                return {'code': 0, 'data': error_text}
        except requests.exceptions.ConnectionError:
            error_text = "No connection (timeout)"
            log.error(error_text)
            return {'code': 0, 'data': error_text}

    def login_ad(self, username: str, password: str):
        if username in self.timeout:
            if self.timeout[username] < datetime.datetime.now():
                del self.timeout[username]
                self.login_tries[username] = 0
            else:
                time_left = self.timeout[username] - datetime.datetime.now()
                time_left = round(time_left.total_seconds())
                return {'code': 0, 'data': "Timeout: {} sec".format(time_left)}

        resp = self._do_ad_login(username, password)
        if resp['code'] != 1:
            return resp

        if resp['data'].get('Verify'):
            return {'code': 1, 'data': {}}
        else:
            protect = self.__security(username)
            if protect['code'] == 0:
                return protect

            error_text = "{0}. Block after: {1} attempts".format(resp['data'].get('Message'),
                                                                 self.fail_tries - self.login_tries[username] + 1)
            log.error(error_text)
            return {'code': 0, 'data': error_text}
