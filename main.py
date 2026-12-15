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



def search_products(q: str) -> list[str]:
    params = {
        '_keyori': 'ss',
        'ajax': 'true',
        'from': 'search_history',
        'isFirstRequest': 'false',
        'q': q,
        'sugg': f'{q}_0_1',
    }

    pages: list[dict[str, Any]] = []
    urls: list[str] = []
    page_number = 1

    def save_pages() -> None:
        if pages:
            with open('response.json', 'w') as f:
                json.dump(pages, f, indent=4)

    while True:
        params['page'] = str(page_number)
        if page_number > 1:
            time.sleep(2)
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
            urls.append(f"{item_url[:-5]}-s{item['skuId']}.html")

        if page_number == 1:
            total_results = int(data['mainInfo']['totalResults'])
            page_size = int(data['mainInfo']['pageSize'])
            if page_size <= 0:
                raise ValueError(f'Invalid page size: {page_size}')
            page_count = (total_results + page_size - 1) // page_size

        if page_number >= page_count:
            break
        page_number += 1

    save_pages()
    return urls


def fetch_reviews(
    product_urls: list[str],
    page_no: int = 1,
    page_size: int = 5,
) -> dict[str, Any]:
    if page_no < 1:
        raise ValueError(f'Page number must be at least 1: {page_no}')
    if page_size < 1:
        raise ValueError(f'Page size must be at least 1: {page_size}')

    reviews_by_item_id: dict[str, Any] = {}
    for product_url in product_urls:
        match = re.search(r'-i(\d+)-s\d+\.html$', product_url)
        if match is None:
            raise ValueError(f'Unexpected Daraz product URL format: {product_url}')

        item_id = match.group(1)
        response = requests.get(
            'https://my.daraz.pk/pdp/review/getReviewList',
            params={
                'itemId': item_id,
                'pageSize': page_size,
                'filter': 0,
                'sort': 0,
                'pageNo': page_no,
            },
            headers=headers,
            timeout=30,
        )
        response.raise_for_status()
        reviews_by_item_id[item_id] = response.json()

    return reviews_by_item_id


if __name__ == '__main__':
    product_urls = search_products('headphones')
    with open('result_output.json', 'w') as f:
        json.dump(product_urls, f, indent=4)

    reviews_by_item_id = fetch_reviews(product_urls)
    with open('reviews.json', 'w') as f:
        json.dump(reviews_by_item_id, f, indent=4)