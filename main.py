import json
import re
import time
from typing import Any
from urllib.parse import urljoin

from curl_cffi import requests

headers = {
    'accept': 'application/json, text/plain, */*',
    'accept-language': 'en-US,en;q=0.9,ur;q=0.8,hi;q=0.7',
    'dnt': '1',
    'priority': 'u=1, i',
    'referer': 'https://www.daraz.pk/',
    'sec-ch-ua': '"Chromium";v="158", "Not.A/Brand";v="24", "Google Chrome";v="158"',
    'sec-ch-ua-mobile': '?0',
    'sec-ch-ua-platform': '"macOS"',
    'sec-fetch-dest': 'empty',
    'sec-fetch-mode': 'cors',
    'sec-fetch-site': 'same-origin',
    'user-agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36',}



def search_products(q: str) -> list[dict[str, Any]]:
    params = {
        '_keyori': 'ss',
        'ajax': 'true',
        'from': 'search_history',
        'isFirstRequest': 'false',
        'q': q,
        'sugg': f'{q}_0_1',
    }

    pages: list[dict[str, Any]] = []
    products: list[dict[str, Any]] = []
    page_number = 1

    def save_pages() -> None:
        if pages:
            with open('response.json', 'w') as f:
                json.dump(pages, f, indent=4)

    def save_products() -> None:
        with open('result_output.json', 'w') as f:
            json.dump(products, f, indent=4)

    while True:
        params['page'] = str(page_number)
        if page_number > 1:
            time.sleep(2)
            params = {k: v for k, v in params.items() if k != 'isFirstRequest'}
        response = requests.get('https://www.daraz.pk/catalog/', params=params, headers=headers)
        print(f'Fetching page {page_number} for query {q!r} (HTTP {response.status_code})')
        print("Response content:", response.text)
        response.raise_for_status()
        try:
            data = response.json()
        except ValueError as error:
            save_pages()
            raise RuntimeError(
                f'Daraz returned non-JSON content for page {page_number} '
                f'(HTTP {response.status_code}, content type '
                f'{response.headers.get("Content-Type")!r}); '
                f'{len(pages)} earlier page response(s) are saved in response.json.'
            ) from error

        if not isinstance(data, dict):
            save_pages()
            raise RuntimeError(f'Daraz returned an unexpected response for page {page_number}.')

        pages.append(data)
        save_pages()

        mods = data.get('mods')
        if not isinstance(mods, dict) or not isinstance(mods.get('listItems'), list):
            main_info = data.get('mainInfo')
            if not isinstance(main_info, dict):
                main_info = {}
            save_pages()
            raise RuntimeError(
                f'Daraz response for page {page_number} has no mods.listItems '
                f'(bizCode={main_info.get("bizCode")!r}, '
                f'errorMsg={main_info.get("errorMsg")!r}); '
                f'{len(pages)} page response(s) saved in response.json.'
            )

        for item in mods['listItems']:
            item_url = urljoin('https://www.daraz.pk', item['itemUrl'])
            if not item_url.endswith('.html'):
                raise ValueError(f'Unexpected product URL format: {item_url}')
            product_url = f"{item_url[:-5]}-s{item['skuId']}.html"
            rating_score = item.get('ratingScore')
            try:
                rating = float(rating_score) if rating_score not in (None, '') else None
            except (TypeError, ValueError):
                rating = None
            try:
                review_count = int(item.get('review') or 0)
            except (TypeError, ValueError):
                review_count = 0

            products.append({
                'name': item.get('name', ''),
                'rating': rating,
                'price': item.get('priceShow') or item.get('price'),
                'review_count': review_count,
                'seller_name': item.get('sellerName', ''),
                'url': product_url,
            })
            save_products()

        if page_number == 1:
            total_results = int(data['mainInfo']['totalResults'])
            page_size = int(data['mainInfo']['pageSize'])
            if page_size <= 0:
                raise ValueError(f'Invalid page size: {page_size}')
            page_count = (total_results + page_size - 1) // page_size

        if page_number >= page_count:
            break
        page_number += 1

    return products


if __name__ == '__main__':
    products = search_products('headphones')
    with open('result_output.json', 'w') as f:
        json.dump(products, f, indent=4)
