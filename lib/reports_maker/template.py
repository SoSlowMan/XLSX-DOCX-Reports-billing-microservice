from pathlib import Path
from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_PARAGRAPH_ALIGNMENT
from docx.shared import Mm, Cm
from num_to_rus import Converter
import datetime
import os
import inflect
import yaml
import json


class Builder:
    def __init__(self, report_inputs, order_inputs, full_price_inputs, is_example, template_name):
        '''report_inputs: str list, order_inputs: str list, full_price_inputs: int list'''

        basedir = os.path.abspath(os.path.dirname(__file__))
        path_lang = os.path.join(basedir, 'template.yaml')
        path_json = os.path.join(basedir, 'template.json')
        with open(path_lang, encoding="UTF-8") as file:
            self.clients = yaml.safe_load(file)

        with open(path_json, "r") as json_file:
            self.json_strings = json.load(json_file)

        self.r_i, self.o_i, self.f_i, self.t_name = report_inputs, order_inputs, full_price_inputs, template_name
        self.isExample = is_example

        self.conv = Converter()
        self.font_name = 'Calibri'
        self.has_ord_num = \
            self.has_nds = \
            self.has_eng = \
            self.has_signs = \
            self.has_contract = \
            self.has_addit_aggr = False
        self.has_kopecks = False
        self.filename = self.path = ''
        self.date_now = str(datetime.date.today().strftime("%d.%m.%Y"))
        self.last_day = (datetime.datetime.strptime(self.r_i[1], "%Y-%m-%d")).strftime("%d.%m.%Y")
        self.widths = [0.75, 2.25, 1.75, 7.75, 4.75]
        self.short_widths = [0.75, 2.25, 9, 4.75]

        self._bools_assigner()

        self.doc = Document()
        self.top = self.doc.add_table(rows=1, cols=2)
        self._create_doc_blocks()

    def _bools_assigner(self):
        match self.t_name:
            case 'orion' | 'bmsng' | 'prada' | 'ecolife' | 'bmsng' | 'laredoute':
                self.has_ord_num = \
                    self.has_nds = \
                    self.has_signs = \
                    self.has_contract = True
            case 'bi' | 'rusagro':
                self.has_ord_num = \
                    self.has_nds = \
                    self.has_eng = \
                    self.has_signs = \
                    self.has_contract = \
                    self.has_addit_aggr = False
            case 'geox':
                self.has_ord_num = \
                    self.has_nds = \
                    self.has_signs = \
                    self.has_eng = \
                    self.has_contract = True
            case 'pradakz' | 'loreal':
                self.has_ord_num = \
                    self.has_nds = \
                    self.has_signs = \
                    self.has_addit_aggr = \
                    self.has_contract = True
            case 'sap' | 'epm':
                self.has_ord_num = True
            case _:
                return False

    def _generate_file_name(self):
        year = datetime.date.today().strftime("%Y")
        month = datetime.date.today().strftime("%m")
        client = self.clients.get(self.t_name, {})
        self.filename = '{}.{} {} Отчёт_{}'.format(year, month, client.get('name', ''), self.date_now)

    def _generate_path(self, username):
        base_path = Path(__file__).parents[2]
        self.path = os.path.join(base_path, 'results', username, 'output_reports')
        if not os.path.isdir(self.path):
            os.mkdir(self.path)

    def _create_doc_blocks(self):
        self._top_left_side()
        self._top_right_side()
        cols = 5 if self.has_ord_num else 4
        self.middle = self.doc.add_table(rows=1, cols=cols, style='Table Grid')  # добавляем первую строку
        self._fill_middle()
        self._fill_full_price()

        if self.has_signs:
            self.bottom = self.doc.add_table(rows=1, cols=2)
            self._bottom_left_side()
            self._bottom_right_side()

        self.__stylize()

    def _top_left_side(self):
        '''top: document paragraph, report_inputs: str list'''
        top_cell = self.top.cell(0, 0)
        top_cell.width = Cm(10.5)
        top_cell.paragraphs[0].style.font.name = self.font_name
        top_cell.paragraphs[0].alignment = WD_PARAGRAPH_ALIGNMENT.LEFT

        if self.has_eng:
            period_string = self.json_strings['period_eng']
        else:
            period_string = self.json_strings['period']

        top_cell.paragraphs[0].add_run(period_string.format(self.r_i[0], self.r_i[1])).bold = True
        if self.has_contract:

            if self.has_addit_aggr:
                client = self.clients.get(self.t_name, {'add_agree_num': ''})
                addit_aggr = client.get('add_agree_num', '')
                top_cell.paragraphs[0].add_run("\nпо Дополнительному Соглашению {}".format(addit_aggr))
            if self.has_eng:
                contract_string = self.json_strings['contract_eng']
            else:
                contract_string = self.json_strings['contract']

            if self.t_name == 'laredoute':
                top_cell.width = Cm(11)
                contract_string = "{} от {}"
                top_cell.paragraphs[0].add_run("\n\nК Договору ")
                top_cell.paragraphs[0].add_run(contract_string.format(self.r_i[2], self.r_i[3])).bold = True
            else:
                top_cell.paragraphs[0].add_run(contract_string.format(self.r_i[2], self.r_i[3]))

    def _top_right_side(self):
        '''top: document paragraph, date_now: today's date formatted to DD.MM.YYYY'''
        top_cell = self.top.cell(0, 1)
        if self.has_eng:
            top_cell.width = Cm(10)
            text = self.json_strings['issue_date_eng'].format(self.last_day)
            top_cell.paragraphs[0].alignment = WD_PARAGRAPH_ALIGNMENT.JUSTIFY
        else:
            text = self.json_strings['issue_date'].format(self.last_day)
            top_cell.paragraphs[0].alignment = WD_PARAGRAPH_ALIGNMENT.RIGHT
        top_cell.paragraphs[0].add_run(text)

    def _fill_middle_first_row(self):  # не красится в серый цвет, взамен bold текст
        '''middle: document paragraph'''
        self.middle.rows[0].height = Cm(1.08)
        for column in range(0, len(self.middle.columns)):
            cell = self.middle.cell(0, column)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            if self.has_eng:
                column_names = self.json_strings['eng_columns']
            else:
                column_names = self.json_strings['columns']
            cell.paragraphs[0].add_run(column_names[column]).bold = True
            cell.paragraphs[0].alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
            if column == 3:
                cell.paragraphs[0].alignment = WD_PARAGRAPH_ALIGNMENT.LEFT

            cell.width = self.widths[column]

    def _fill_middle_first_row_cut(self):
        '''middle: document paragraph'''
        self.middle.rows[0].height = Cm(1.08)
        for column in range(0, len(self.middle.columns)):
            cell = self.middle.cell(0, column)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER

            column_names = self.json_strings['columns_short']
            cell.paragraphs[0].add_run(column_names[column]).bold = True
            cell.paragraphs[0].alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
            if column == 2:
                cell.paragraphs[0].alignment = WD_PARAGRAPH_ALIGNMENT.LEFT

            cell.width = self.short_widths[column]

    def _fill_middle(self):
        '''middle: document paragraph, full_pri_input: int list, ord_inputs: str list'''
        if self.has_ord_num:
            self._fill_middle_first_row()
        else:
            self._fill_middle_first_row_cut()
        row_amount = len(self.o_i)

        for amount in range(row_amount):
            self.middle.add_row()

        for row in range(1, len(self.middle.rows)):
            self.middle.rows[row].height = Cm(0.72)
            list1 = self.o_i[row - 1]

            for cell in range(0, len(self.middle.columns)):
                self.middle.cell(row, cell).vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
                self.middle.cell(row, cell).text = list1[cell]
                alignment = WD_PARAGRAPH_ALIGNMENT.CENTER

                if self.has_ord_num:
                    indexes = [3, 4]
                else:
                    indexes = [2, 3]

                if cell == indexes[0]:
                        alignment = WD_PARAGRAPH_ALIGNMENT.LEFT
                elif cell == indexes[1]:
                        alignment = WD_PARAGRAPH_ALIGNMENT.RIGHT
                        price = self._price_builder(list1[cell])
                        self.middle.cell(row, cell).text = price

                if self.has_ord_num:
                    self.middle.cell(row, cell).width = Cm(self.widths[cell])
                else:
                    self.middle.cell(row, cell).width = Cm(self.short_widths[cell])

                self.middle.cell(row, cell).paragraphs[0].alignment = alignment

        if self.has_ord_num:
            self._fill_middle_last_row()
        else:
            self._fill_middle_last_row_cut()

    def _price_builder(self, price):
        '''price: str'''
        if price.find(',') != -1:
            price = '{0:,.2f}'.format(float(price.replace(',', '.')))
            price = price.replace('.', ',')
            count = price.count(',') - 1
            price = price.replace(',', ' ', count)
        else:
            price = '{0:,}'.format(int(price))
            price = price.replace(',', ' ')
        price = '{} ₽'.format(price)
        return price

    def _fill_middle_last_row(self):
        '''middle: document paragraph, full_price_input: int list'''
        self.middle.add_row()
        row = self.middle.rows[len(self.middle.rows) - 1]
        row.height = Cm(0.65)

        if self.t_name != 'laredoute':
            a, b, c, d = row.cells[:4]
            a.merge(b)
            a.merge(c)
            a.merge(d)

        for column in range(3, len(self.middle.columns)):
            cell = self.middle.cell(len(self.middle.rows) - 1, column)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER

            match column:
                case (3):
                    if self.has_eng:
                        cell.paragraphs[0].add_run('Итого / Total:').bold = True
                    else:
                        cell.paragraphs[0].add_run('Итого:').bold = True
                    cell.paragraphs[0].alignment = WD_PARAGRAPH_ALIGNMENT.RIGHT
                case (4):
                    cell.paragraphs[0].add_run(self._price_builder(self.f_i[0])).bold = True
                    cell.paragraphs[0].alignment = WD_PARAGRAPH_ALIGNMENT.RIGHT
                case _:
                    return False

    def _fill_middle_last_row_cut(self):
        '''middle: document paragraph, full_price_input: int list'''
        self.middle.add_row()
        row = self.middle.rows[len(self.middle.rows) - 1]
        row.height = Cm(0.65)
        a, b, c = row.cells[:3]
        a.merge(b)
        a.merge(c)

        for column in range(2, len(self.middle.columns)):
            cell = self.middle.cell(len(self.middle.rows) - 1, column)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER

            match column:
                case (2):
                    cell.paragraphs[0].add_run('Итого:').bold = True
                    cell.paragraphs[0].alignment = WD_PARAGRAPH_ALIGNMENT.RIGHT
                case (3):
                    cell.paragraphs[0].add_run(self._price_builder(self.f_i[0])).bold = True
                    cell.paragraphs[0].alignment = WD_PARAGRAPH_ALIGNMENT.RIGHT
                case _:
                    return False

    def _fill_full_price(self):
        self._check_kopecks()

        if self.has_eng:
            self._full_price_eng()
            return

        if self.has_nds:
            self._full_price_nds()
        else:
            self._full_price_no_nds()

    def _full_price_nds(self):
        paragraph = self.doc.add_paragraph()

        if self.has_kopecks:
            paragraph.add_run(self.json_strings['total'])
            run = paragraph.add_run(self._price_builder(self.f_i[1][:-3]))
            run.bold = True
            if self.t_name == 'bmsng' or self.t_name == 'laredoute':
                run.bold = False

            paragraph.add_run(self.json_strings['total_rub_kop'].format(
                self.conv.convert(int(self.f_i[1][:-3])),
                self.f_i[1][-2:]))

            run = paragraph.add_run(self._price_builder(self.f_i[2]))
            run.bold = True
            if self.t_name == 'bmsng' or self.t_name == 'laredoute':
                run.bold = False

            paragraph.add_run(' руб.')
        else:
            paragraph.add_run(self.json_strings['total'])

            run = paragraph.add_run(self._price_builder(self.f_i[1]))
            run.bold = True
            if self.t_name == 'bmsng' or self.t_name == 'laredoute':
                run.bold = False

            paragraph.add_run(self.json_strings['total_rub'].format(self.conv.convert(int(self.f_i[1]))))

            run = paragraph.add_run(self._price_builder(self.f_i[2]))
            run.bold = True
            if self.t_name == 'bmsng' or self.t_name == 'laredoute':
                run.bold = False

            paragraph.add_run(' руб.\n\n\n')

    def _full_price_no_nds(self):
        paragraph = self.doc.add_paragraph()

        if self.has_kopecks:
            paragraph.add_run(self.json_strings['total'])
            paragraph.add_run(self._price_builder(self.f_i[1][:-3])).bold = True
            paragraph.add_run(' ({}) '.format(self.conv.convert(int(self.f_i[1][:-3]))))
            paragraph.add_run('рублей ')
            paragraph.add_run(self.f_i[1][-2:])
            paragraph.add_run(' копеек, без учета НДС\n\n\n')
        else:
            paragraph.add_run(self.json_strings['total'])
            paragraph.add_run(self._price_builder(self.f_i[1]))
            paragraph.add_run(' рублей, без учета НДС\n\n\n')

    def _full_price_eng(self):
        self.full_price_table = self.doc.add_table(rows=1, cols=2)
        self.full_price_table.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER

        paragraph = self.full_price_table.cell(0, 0).paragraphs[0]
        paragraph.alignment = WD_PARAGRAPH_ALIGNMENT.JUSTIFY
        self._full_price_eng_left(paragraph)

        paragraph = self.full_price_table.cell(0, 1).paragraphs[0]
        paragraph.alignment = WD_PARAGRAPH_ALIGNMENT.JUSTIFY
        self._full_price_eng_right(paragraph)

    def _full_price_eng_left(self, paragraph):
        i = inflect.engine()
        if self.has_kopecks:
            paragraph.add_run('\n' + self.json_strings['total'])
            paragraph.add_run('{}'.format(int(self.f_i[1][:-3])))
            paragraph.add_run(' ({}) '.format(self.conv.convert(int(self.f_i[1][:-3]))))
            paragraph.add_run(' рублей ')
            paragraph.add_run(self.f_i[1][-2:])
            paragraph.add_run(' копеек, в том числе НДС (20%) ')
            paragraph.add_run(self._price_builder(self.f_i[2]))
            paragraph.add_run(' руб.')
        else:
            paragraph.add_run('\n' + self.json_strings['total'])
            paragraph.add_run('{}'.format(int(self.f_i[1])))
            paragraph.add_run(' ({}) '.format(self.conv.convert(int(self.f_i[1]))))
            paragraph.add_run(' рублей, в том числе НДС (20%) ')
            paragraph.add_run(self._price_builder(self.f_i[2]))
            paragraph.add_run(' руб.')

    def _full_price_eng_right(self, paragraph):
        num_to_eng = inflect.engine()
        if self.has_kopecks:
            paragraph.add_run(self.json_strings['total_eng'])
            paragraph.add_run('{}'.format(int(self.f_i[1][:-3])))
            paragraph.add_run(' ({}) '.format(num_to_eng.number_to_words(int(self.f_i[1][:-3]))))
            paragraph.add_run(' rubles and ')
            paragraph.add_run(self.f_i[1][-2:])
            paragraph.add_run(' kopecks including VAT (20%) ')
            paragraph.add_run(self._price_builder(self.f_i[2]))
            paragraph.add_run(' rubles.')
        else:
            paragraph.add_run(self.json_strings['total_eng'])
            paragraph.add_run('{}'.format(int(self.f_i[1])))
            paragraph.add_run(' ({}) '.format(num_to_eng.number_to_words(int(self.f_i[1]))))
            paragraph.add_run(' rubles including VAT (20%) ')
            paragraph.add_run(self._price_builder(self.f_i[2]))
            paragraph.add_run(' rubles.')

    def _bottom_left_side(self):
        self.bottom.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
        paragraph = self.bottom.cell(0, 0).paragraphs[0]
        self.bottom.cell(0, 0).width = Cm(8.5)
        paragraph.alignment = WD_PARAGRAPH_ALIGNMENT.LEFT

        company_name, job_name, director_name = self._assign_company()
        if self.has_eng:
            paragraph.add_run('\n\n\nКлиент / The Client\n').bold = True
            paragraph.add_run('{}\n{}\n\n'.format(job_name, company_name))
            paragraph.add_run('\n{}'.format(director_name)).bold = True
        else:
            paragraph.add_run('\n\n\nКлиент\n').bold = True
            paragraph.add_run('{}\n{}\n'.format(job_name, company_name))
            paragraph.add_run('\n_______________ / {}/'.format(director_name)).bold = True

    def _assign_company(self):
        client = self.clients.get(self.t_name, {'company_name': '', 'job_name': '', 'director_name': ''})
        company_name = client.get('company_name', '')
        job_name = client.get('job_name', '')
        director_name = client.get('director_name', '')

        if self.t_name == 'geox':
            director_name = self.json_strings['geox_director']

        return company_name, job_name, director_name

    def _bottom_right_side(self):
        paragraph = self.bottom.cell(0, 1).paragraphs[0]
        self.bottom.cell(0, 1).width = Cm(8.5)

        if self.has_eng:
            paragraph.alignment = WD_PARAGRAPH_ALIGNMENT.LEFT
            paragraph.add_run(self.json_strings['company_eng']).bold = True
            paragraph.add_run(self.json_strings['korus_sign_eng'])
            paragraph.add_run(self.json_strings['korus_director_eng']).bold = True
            paragraph.runs[2].alignment = WD_PARAGRAPH_ALIGNMENT.RIGHT
        else:
            paragraph.alignment = WD_PARAGRAPH_ALIGNMENT.RIGHT
            paragraph.add_run(self.json_strings['company']).bold = True
            paragraph.add_run(self.json_strings['korus_director'])
            paragraph.add_run(self.json_strings['korus_sign']).bold = True

    def _check_kopecks(self):
        self.has_kopecks = True

        if self.f_i[1].find(',') < 0:
            self.has_kopecks = False

    def __stylize(self):
        style = self.doc.styles['Normal']
        style.paragraph_format.line_spacing = 1

        section = self.doc.sections[0]

        section.page_height = Cm(29.7)
        section.page_width = Cm(21.0)

        section.left_margin = Mm(30)
        section.right_margin = Mm(15)
        section.top_margin = Mm(20)
        section.bottom_margin = Mm(20)

    def save_file(self, username):
        self._generate_file_name()
        self._generate_path(username)

        if self.isExample:
            result_path = os.path.join(self.path, "template_{}.docx".format(self.filename))
            self.doc.save(result_path)
        else:
            result_path = os.path.join(self.path, "{}.docx".format(self.filename))
            self.doc.save(result_path)

        status = 1

        return status, result_path
