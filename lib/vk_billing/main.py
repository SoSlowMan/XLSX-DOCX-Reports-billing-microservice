from os.path import isfile, join, basename
from pathlib import Path
from openpyxl import load_workbook
from datetime import datetime as dt
from lib.reports_maker.reports_maker import Maker as TemplateMaker
from zipfile import ZipFile
from flask import session
import logging as log
import xlsxwriter
import xlsxwriter.exceptions
import os
import yaml
import calendar
import datetime
import shutil
import secrets

# Get client list
basedir = os.path.abspath(os.path.dirname(__file__))
path_lang = os.path.join(basedir, 'tenante.yaml')
with open(path_lang, encoding="UTF-8") as file:
    clients = yaml.safe_load(file)


class Billing:
    base_path = Path(__file__).parents[2]

    def __init__(self, username):
        self.bills = {}
        self.tenantes = []
        self.reports = {}
        self.reports_zip = {}
        self.generate_success = False
        self.generate_error_messages = []
        self.username = username

    def __open_xlsx(self, p):
        try:
            global tenantes
            tenantes = []

            p = os.path.join(basedir, p)

            wb = load_workbook(p)

            for worksheet in wb.worksheets:
                tenante = worksheet.title

                self.bills[tenante] = []
                if tenante not in tenantes:
                    tenantes.append(tenante)

                for row in worksheet:
                    collected_data = []
                    for cell in row:
                        collected_data.append(cell.value)
                    self.bills[tenante].append(collected_data)
            return True
        except PermissionError:
            print("Can't read: {}".format(p.split('\\')[-1]))
            return True
        except xlsxwriter.exceptions.FileCreateError:
            print("Close opened output file or check permissions")
            return False

    def _extract_tenante_number(self, tenante_full_name: str):
        tenante_number = tenante_full_name.find('_mcs')
        if tenante_number == -1:
            tenante_number = tenante_full_name.find('-mcs')
        return tenante_full_name[tenante_number + 1:]

    def _worksheet_services(self, workbook, formats):
        worksheet = workbook.add_worksheet(name='Сервисы')
        row = 1
        additional_columns = ['Клиент (с НДС), ₽', 'Клиент (без НДС), ₽', 'НДС, ₽']
        worksheet.set_column(0, 0, 20)
        worksheet.set_column(1, 30, 15)

        for _, tenante in enumerate(self.bills):
            t = tenante
            worksheet.write(0, 0, 'Тенант', formats['b'])
            worksheet.write(0, 1, 'Клиент', formats['b'])

            col = 2
            for header in self.bills[t][0]:
                worksheet.write(0, col, header, formats['b'])
                col += 1

            for header in additional_columns:
                worksheet.write(0, col, header, formats['b'])
                col += 1

            break

        for n, tenante in enumerate(self.bills):
            t = tenante

            for row_current in range(len(self.bills[t])):
                if row_current == 0:
                    continue

                service_column = str(self.bills[t][row_current][0]).lower()
                if service_column.startswith('итого') \
                        or service_column.startswith('поступления') \
                        or service_column.startswith('при биллинге cdn') \
                        or service_column == 'none':
                    continue

                tenante_number = self._extract_tenante_number(tenante)
                worksheet.write(row, 0, tenante_number)

                client = clients.get(t, {'name': '', 'discount': 0})
                worksheet.write(row, 1, client['name'])

                col = 2
                for cell in self.bills[t][row_current]:
                    if type(cell) is float and cell < 0:
                        cell = abs(cell)
                        worksheet.write(row, col, cell, formats['currency'])
                    else:
                        worksheet.write(row, col, cell)
                    col += 1

                total_money = self.bills[t][row_current][-1]
                client_nds = total_money - total_money * client.get('discount', 0) / 100
                client_wo_nds = client_nds / 1.2
                nds_total = client_nds - client_wo_nds

                client_nds = abs(client_nds)
                client_wo_nds = abs(client_wo_nds)
                nds_total = abs(nds_total)

                worksheet.write(row, col, client_nds, formats['currency'])
                worksheet.write(row, col + 1, client_wo_nds, formats['currency'])
                worksheet.write(row, col + 2, nds_total, formats['currency'])

                row += 1

    def _worksheet_total(self, workbook, formats):
        worksheet = workbook.add_worksheet(name='Итого')

        row = 1
        header = ['Тенант', 'Клиент', 'Рынок (с НДС), ₽', 'Вход (с НДС), ₽', 'Клиент (с НДС), ₽', 'Вход (без НДС), ₽',
                  'Клиент (без НДС), ₽', 'Размер скидки, %']

        for h in range(len(header)):
            worksheet.write(0, h, header[h], formats['b'])

        for n, tenante in enumerate(self.bills):
            t = tenante

            for row_current in range(len(self.bills[t])):
                if row_current == 0:
                    continue

                service_column = str(self.bills[t][row_current][0]).lower()
                if service_column != 'итого по всем сервисам' \
                        or self.bills[t][row_current][0] is None:
                    continue

                worksheet.set_column(0, 0, 30)
                worksheet.set_column(1, 30, 20)
                client = clients.get(t, {'name': '', 'discount': 0})

                total_money = self.bills[t][row_current][-1]
                enter_nds = total_money * 0.75
                enter_wo_nds = enter_nds / 1.2
                if client.get('discount', 0) != 0:
                    client_nds = total_money - total_money * client.get('discount', 0) / 100
                    client_wo_nds = client_nds / 1.2

                    client_nds = abs(client_nds)
                    client_wo_nds = abs(client_wo_nds)
                else:
                    client_nds = ''
                    client_wo_nds = ''

                total_money = abs(total_money)
                enter_nds = abs(enter_nds)
                enter_wo_nds = abs(enter_wo_nds)

                tenante_number = self._extract_tenante_number(tenante)
                worksheet.write(row, 0, tenante_number)
                worksheet.write(row, 1, client['name'])
                worksheet.write(row, 2, total_money, formats['no_kop'])
                worksheet.write(row, 3, enter_nds, formats['no_kop'])
                worksheet.write(row, 4, client_nds, formats['no_kop'])
                worksheet.write(row, 5, enter_wo_nds, formats['no_kop'])
                worksheet.write(row, 6, client_wo_nds, formats['no_kop'])

                discount = '' if client.get('discount') == 0 else client.get('discount')
                worksheet.write(row, 7, discount)

                row += 1

    def _worksheet_clients(self, workbook, formats):
        worksheet = workbook.add_worksheet(name='Инфо - клиенты')
        worksheet.set_column(0, 1, 30)
        worksheet.set_column(2, 2, 10)
        row = 1

        header = ['Тенант', 'Наименование', 'Скидка, %']
        for i in range(len(header)):
            worksheet.write(0, i, header[i], formats['b'])

        for t in tenantes:
            client = clients.get(t, {})
            worksheet.write(row, 0, t)
            worksheet.write(row, 1, client.get('name', ''))
            worksheet.write(row, 2, client.get('discount', ''))
            row += 1

    def _worksheet_info(self, workbook, formats):
        worksheet = workbook.add_worksheet(name='Инфо - формулы')
        worksheet.set_column(0, 1, 30)
        row = 1

        formulas = [
            ['Вход (с НДС)', 'ИТОГО * 0.75'],
            ['Вход (без НДС)', 'Вход (с НДС) / 1.2'],
            ['Клиент (с НДС)', 'ИТОГО - ИТОГО * КЛИЕНТ_СКИДКА / 100'],
            ['Клиент (без НДС)', 'Клиент (с НДС) / 1.2'],
            ['НДС', 'Клиент (с НДС) - Клиент (без НДС)']
        ]

        header = ['Колонка', 'Формула']
        for i in range(len(header)):
            worksheet.write(0, i, header[i], formats['b'])

        for f in formulas:
            worksheet.write(row, 0, f[0])
            worksheet.write(row, 1, f[1])
            row += 1

        info_message = 'Все расчётные значения взяты по модулю и округлены до сотых'
        worksheet.write(row + 1, 0, info_message, formats['b'])

    def __reports_by_template(self):
        saved_reports = 0
        output_path = ''

        for _, t in enumerate(self.bills):
            client = clients.get(t, {'template_name': ''})
            template_name = client.get('template_name', '')

            if template_name == '':
                continue
            else:
                r_i, o_i, f_i = self.__prepare_data(t)
                template = TemplateMaker(r_i, o_i, f_i, template_name)
                status, output_path = template.create_report(self.username)
                if status:
                    saved_reports += 1

        output_path = output_path.split("\\")[:-1]

        log.info("Created reports: {}".format(saved_reports))
        return "/".join(output_path), saved_reports

    def __prepare_data(self, t):
        order_inputs, full_pr_inputs, rep_inputs = [], [], []
        price, count = 0, 0
        start_date = ''
        service_column = str(self.bills[t][1][1])
        client = clients.get(t, {'name': '', 'discount': 0, 'nds_client': True})

        for row_current in range(len(self.bills[t])):
            if row_current == 0 or self.bills[t][row_current][0] is None \
                    or str(self.bills[t][row_current][0]) == 'ИТОГО по {}'.format(self.bills[t][row_current - 1][0]):
                continue
            elif self.bills[t][row_current][0] != 'ИТОГО по всем сервисам':
                start_date = dt.strptime(self.bills[t][row_current][3], "%d.%m.%Y")

            current_column = str(self.bills[t][row_current][1])
            if service_column != current_column or self.bills[t][row_current][0] == 'ИТОГО по всем сервисам':
                period = start_date.strftime("%m/%y")
                price = self.__nds_recount(price, client)
                price = "{:.2f}".format(abs(price))
                price = price.replace('.', ',')

                if client.get('order_num'):
                    order_num = client.get('order_num')
                else:
                    order_num = ''

                if t == 'rusagro_mcs3831683016' \
                        or t == 'bi_mcs1803547969':
                    order_inputs.append([str(count + 1),
                                         period,
                                         service_column,
                                         price])
                else:
                    order_inputs.append([str(count + 1),
                                         period,
                                         order_num,
                                         service_column,
                                         price])

                service_column = current_column
                count += 1
                price = 0
                price += self.bills[t][row_current][-1]
            else:
                price += self.bills[t][row_current][-1]

            if self.bills[t][row_current][0] == 'ИТОГО по всем сервисам':
                full_price = abs(self.bills[t][row_current][-1])
                full_price = self.__nds_recount(full_price, client)

                nds = "{:.2f}".format(full_price / 1.2 * 0.2)
                full_price = "{:.2f}".format(full_price)
                nds = nds.replace('.', ',')
                full_price = full_price.replace('.', ',')

                full_pr_inputs = [str(full_price),
                                  str(full_price),
                                  str(nds)]
                break

        start_date, end_date = self.__create_date(start_date)
        if client.get('contract_num') and client.get('contract_date'):
            report_name, report_date = client.get('contract_num'), client.get('contract_date')
        else:
            report_name, report_date = '', ''
        rep_inputs = [start_date,
                      end_date,
                      report_name,
                      report_date]

        return rep_inputs, order_inputs, full_pr_inputs

    def __nds_recount(self, price, client):
        price = price - price * client.get('discount', 0) / 100
        if client.get('nds_client'):
            price = price / 1.2
        return price

    def __create_date(self, date):
        _, num_days = calendar.monthrange(date.year, date.month)
        first_day = datetime.date(date.year, date.month, 1)
        last_day = datetime.date(date.year, date.month, num_days)
        return str(first_day), str(last_day)

    def __save_to_xlsx(self):
        new_file_path = os.path.join(self.base_path, 'output.xlsx')
        workbook = xlsxwriter.Workbook(new_file_path)
        formats = {
            'b': workbook.add_format({'bold': True}),
            'num': workbook.add_format({'num_format': '# ##0.00'}),
            'currency': workbook.add_format({'num_format': '# ##0.00 ₽'}),
            'no_kop': workbook.add_format({'num_format': '# ##0 ₽'})
        }

        self._worksheet_services(workbook, formats)
        self._worksheet_total(workbook, formats)
        self._worksheet_info(workbook, formats)
        self._worksheet_clients(workbook, formats)

        try:
            workbook.close()
        except xlsxwriter.exceptions.FileCreateError:
            print("Can't save the file")

        xlsx_path = os.path.join(self.base_path, 'output.xlsx')
        new_xlsx_path = os.path.join(self.base_path, 'results', session['username'], 'output.xlsx')
        shutil.copyfile(xlsx_path, new_xlsx_path)
        os.remove(xlsx_path)

        log.info('Generate was completed (output.xlsx file was created)')

        return new_xlsx_path

    def __read_file(self, selected_file):
        base_folder = os.path.join(self.base_path, 'source_data', session['username'])
        file_path = os.path.join(base_folder, selected_file)
        return self.__open_xlsx(file_path)

    def __create_all_reports_zip(self):
        rep_folder = os.path.join(self.base_path, 'results', session['username'], 'output_reports')

        with ZipFile('all_reports.zip', 'w') as zipObj:
            for folderName, subfolders, filenames in os.walk(rep_folder):
                for filename in filenames:
                    filePath = os.path.join(folderName, filename)
                    zipObj.write(filePath, basename(filePath))

        zip_path = os.path.join(self.base_path, 'all_reports.zip')
        new_zip_path = os.path.join(self.base_path, 'results', session['username'], 'all_reports.zip')
        shutil.copyfile(zip_path, new_zip_path)
        os.remove(zip_path)
        return new_zip_path

    def __get_output_files_name(self):
        out_paths = []
        base_out_folder = os.path.join(self.base_path, 'results', session['username'], 'output_reports')

        if not os.path.isdir(base_out_folder):
            os.mkdir(base_out_folder)

        files_list = [f for f in os.listdir(base_out_folder) if isfile(join(base_out_folder, f))]

        for f in range(len(files_list)):
            out_paths.append([
                files_list[f].split(' ')[1],
                os.path.join(base_out_folder, files_list[f]),
                secrets.token_hex(6)
            ])

        return out_paths

    def get_tenantes(self):
        log.info("Read and get tenantes")

        base_folder = os.path.join(self.base_path, 'source_data', session['username'])

        files_list = [f for f in os.listdir(base_folder) if isfile(join(base_folder, f))]

        for report_file in files_list:
            self.__read_file(report_file)

        show_tenantes = []

        for t in tenantes:
            client = clients.get(t, {})
            template = True if client.get('template_name', False) else False
            tenante_name = t.split('_')[-1].split('-')[-1]
            show_tenantes.append({'name': tenante_name, 'report': template})

        return show_tenantes

    def get_output_file_path(self, file_id):
        if file_id == self.reports['xlsx_id']:
            return self.reports['path_total_report'], self.reports['xlsx_name']

        if file_id == self.reports_zip['id']:
            return self.reports_zip['path'], self.reports_zip['name']

        docx_file = [path for path in self.reports['paths'] if file_id == path[2]]
        if len(docx_file) == 1:
            return docx_file[0][1], "{}.docx".format(docx_file[0][0])
        else:
            return '', ''

    def make_reports(self):
        self.bills = {}
        self.generate_success = False
        self.generate_error_messages.clear()

        base_folder = os.path.join(self.base_path, 'source_data', session['username'])
        files_list = [f for f in os.listdir(base_folder) if isfile(join(base_folder, f))]
        success_parse_xlsx = False

        log.info('Prepare VK Cloud (billing) data\n')

        if len(files_list) == 0:
            log.debug("Error: 'source_data' folder is empty")
            exit()
        log.info('Found {} files:'.format(len(files_list)))
        for f in range(len(files_list)):
            log.info("{}. {}".format(f + 1, files_list[f]))

        log.info("Automatically check and get all tenants from files...")
        log.debug("Be sure that you haven't duplicate tenants inside files")

        for file in files_list:
            success_parse_xlsx = self.__read_file(file)
            if not success_parse_xlsx:
                log.info("Error: Can't save or modify the output file")
                break

        log.info("Founded {} tenants:".format(len(tenantes)))
        for t in range(len(tenantes)):
            log.debug("{}. {}".format(t + 1, tenantes[t]))

        if not success_parse_xlsx:
            self.generate_error_messages.append('Error: Generate reports')
            shutil.rmtree(base_folder)
            return

        self.generate_success = True

        path_report, count_report = self.__reports_by_template()

        self.reports = {'path_total_report': self.__save_to_xlsx(),
                        'xlsx_id': secrets.token_hex(6),
                        'xlsx_name': 'total_report.xlsx',
                        'path_report': path_report,
                        'count_report': count_report,
                        'paths': self.__get_output_files_name()
                        }

        self.reports_zip = {
            'path': self.__create_all_reports_zip(),
            'name': 'all_reports.zip',
            'id': secrets.token_hex(6)
        }

        shutil.rmtree(base_folder)


class UserBillings(Billing):
    users = {}

    def create_billing(self):
        log.info('Add billing for {}'.format(session['username']))
        self.users[session['username']] = Billing(session['username'])

    def remove_billing(self, username):
        log.info('Remove billing for {}'.format(username))
        del self.users[username]

    def get_billing(self) -> Billing:
        return self.users.get(session.get('username'))


usr_billings = UserBillings('')
