import json
import random

with open('faggots.json', encoding='utf-8') as f:
    countries = json.load(f)


def get_random_country():
    return random.choice(countries)
