import requests
from xml.etree import ElementTree

cbr_url = 'https://www.cbr.ru/scripts/XML_daily.asp'


# Функция парсинга данных по курсу валют с сайти ЦБР с xml-содержимым
def get_exchange_rates():
    try:
        response = requests.get(cbr_url, timeout=10)  # Парсим страницу с xml содержимым
        tree = ElementTree.fromstring(response.content)  # Конвертируем из строки в дерево
        date = tree.attrib['Date']
        rates = {}
        for valute in tree.findall('Valute'):
            code = valute.find('CharCode').text
            if code in ('USD', 'EUR', 'GEL', 'KZT'):
                val = float(valute.find('Value').text.replace(',', '.'))
                rates[code] = f'{val:.2f}'
        return rates['USD'], rates['EUR'], rates['GEL'], rates['KZT'], date
    except Exception as get_exchange_rates_error:
        return get_exchange_rates_error
