import datetime


def date_validation(date):
    try:
        datetime.datetime.strptime(date, "%d.%m.%Y")
        return True
    except ValueError:
        print({'code': 0, 'Error: ': 'date format is wrong: ' + date + ' It should be DD.MM.YYYY'})
        return False


def period_validation(period: str):
    try:
        datetime.datetime.strptime(period, "%m/%y")
        return True
    except ValueError:
        print({'code': 0, 'Error: ': 'Date format is wrong: ' + period + ' It should be MM/YY'})
        return False


def str_validation(string: str):
    if isinstance(string, str):
        return True
    elif (string is None) or (string == ''):
        print({'code': 0, 'Error: ': 'String not found'})
        return False
    else:
        print('This is not string: ' + str(string))
        return False


def int_validation(integer):
    if isinstance(integer, int):
        return True
    elif str.isdigit(integer):
        return True
    elif (integer is None) or (integer == ''):
        print('Integer not found')
        return False
    else:
        print('This is not integer: ' + str(integer))
        return False


def checks_generator(rep_inputs, full_pr_input):
    yield str_validation(rep_inputs[0])
    yield str_validation(rep_inputs[1])
    yield str_validation(rep_inputs[2])
    yield str_validation(rep_inputs[3])
    yield str_validation(full_pr_input[0])
    yield str_validation(full_pr_input[1])


def orion_inputs_check(rep_inputs, ord_inputs, full_pr_input):
    checks = [checks_generator(rep_inputs, full_pr_input)]

    for pos1 in range(len(ord_inputs)):
        for pos2 in range(len(ord_inputs[pos1])):
            if pos2 == 1:
                checks.append(period_validation(ord_inputs[pos1][pos2]))
            elif 0 <= pos2 <= 4:
                checks.append(str_validation(ord_inputs[pos1][pos2]))
            else:
                pass
    return checks
