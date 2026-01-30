## VK Billing Reports

This project collect and prepare data based on many bills from VK.

## Getting Started

<table>
<tr><th>Production</th><td><a href="http://vk-billing-reports.mons.ru">link</a></td></tr>
</table>

### GitLab
- [main branch](https://gitlab.korusconsulting.ru/ita/vk-billing-reports) - stable version
- [sandbox branch](https://gitlab.korusconsulting.ru/ita/vk-billing-reports/-/tree/sandbox) - the latest version

## Built With

The common library in development. All requirements signed in **Requirements** topic below

## Security

Login types:

- Login/password mode with Validation server

## Requirements

- Python 3.10
- other  [requirements.txt](https://gitlab.korusconsulting.ru/ita/vk-billing-reports/-/blob/main/requirements.txt)

## Contributing

Begore contributing to this repository, please, discuss the change you wish to make via Telegram or Teams with the
owners of this repository.

## Systems

- GitLab (code storage)

## Documentation and access

Documentation and additional information is available at
the [confluence page](https://confluence.korusconsulting.ru/display/RND/VK+billing+reports)

### Access

Access is granted to users by a login-password pair.

### Input

You can use a single .xlsx file or a zip archive with .xlsx files as input data

### Output

After Validation:
- Number of tenants
- List of tenants

After Generation:
- output.xlsx file download link
- all_reports.zip download link
- Separate download links for all .docx reports

## Authors

- Vladislav Razhnov - Initial work ([email](mailto:vrazhnov@korusconsulting.com?subject=[GitLab]%20VKbills))
- Manaev Konstantin - Initial work ([email](mailto:kmanaev@korusconsulting.com?subject=[GitLab]%20VKbills))
