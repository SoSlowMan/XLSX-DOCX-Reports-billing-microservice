from lib.reports_maker import validations, template


class Maker:
    def __init__(self, rep_inputs: list, ord_inputs: list, full_pr_input: list, template_name: str):
        self.rep_inputs = rep_inputs
        self.ord_inputs = ord_inputs
        self.full_pr_input = full_pr_input
        self.template_name = template_name
        self.validation_passed = False
        self.status = False
        self.output_file_path = ''

        self._validation()

    def _validation(self):
        self.validation_passed = validations.orion_inputs_check(self.rep_inputs, self.ord_inputs, self.full_pr_input)

    def create_report(self, username, show_template=False):
        report = template.Builder(self.rep_inputs, self.ord_inputs, self.full_pr_input,
                                  show_template, self.template_name)
        self.status, self.output_file_path = report.save_file(username)
        return self.status, self.output_file_path


if __name__ == '__main__':
    def inputs_example():
        example_rep_inputs = ['01.12.2022', '31.12.2022', '№3512-0622/RND_CLD', '01.08.2022', ]
        example_ord_inputs = [['1', '12/22', '1', 'Виртуальные серверы', '1 ' + '₽'],
                              ['2', '12/22', '1', 'Внешние IP', '1 ' + '₽'],
                              ['3', '12/22', '1', 'Диски виртуальных серверов', '1 ' + '₽'],
                              ['4', '12/22', '1', 'Снимки дисков', '1 ' + '₽'],
                              ['5', '12/22', '1', 'Хранение данных в Icebox', '1 ' + '₽'],
                              ['6', '12/22', '1', 'Хранение данных резервного копирования', '1 ' + '₽']]
        example_full_pr_input = ['6', '6 (шесть) рубля 00 копеек', '1 руб.']
        return example_rep_inputs, example_ord_inputs, example_full_pr_input


    rep, ord, full_pr = inputs_example()
    mk = Maker(rep, ord, full_pr, 'orion')
    path = mk.create_report('tmp_user')

    print({'code': mk.status, 'path': mk.output_file_path, 'error': 'None'})
