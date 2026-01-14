import requests


def test_example():
    url = 'https://simple-books-api.click'
    response = requests.get(url=url)
    print(response)

test_example()