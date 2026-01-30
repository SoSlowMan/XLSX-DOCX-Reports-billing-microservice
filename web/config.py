from pathlib import Path
import yaml
import os

path = Path(__file__).parents[0]
path = os.path.join(path, 'config.yaml')
with open(path) as f:
    file_config = yaml.safe_load(f)


class AppConfig:
    PROD = file_config['prod']

    if PROD:
        AD_URL = os.getenv('ad_host')
    else:
        AD_URL = file_config['ad_host']
