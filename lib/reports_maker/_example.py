import string
import random
from lib.reports_maker.template import Builder
import uuid

filename = 'template_' + str(uuid.uuid4())


def generate_random_string(length):
    letters = string.ascii_uppercase
    rand_string = ''.join(random.choice(letters) for i in range(length))
    return rand_string


# def template_example(names: list):
#     r_i = [generate_random_string(4) for _ in range(4)]
#     o_i = [[generate_random_string(4) for _ in range(6)]]
#     f_i = [generate_random_string(4) for _ in range(3)]
#
#     for name in names:
#         match name:
#             case 'orion':
#                 orion = Builder(r_i, o_i, f_i, True)  # template name
#                 status, output_file_path = orion.save_file()
#                 print({'code': status, 'path': output_file_path, 'error': 'None'})
#             case _:
#                 return 'no template name was given'

# template_example(['orion'])
