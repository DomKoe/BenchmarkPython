"""The categories, as generator/categories.yaml lists them."""
from pathlib import Path

import yaml


def load_categories():
    path = Path(__file__).resolve().parent / 'categories.yaml'
    return yaml.safe_load(path.read_text(encoding='utf-8'))
