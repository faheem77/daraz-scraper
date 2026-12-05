import json
from typing import Any
from urllib.parse import urljoin

import requests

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
    'user-agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36',
    # 'x-csrf-token': 'be8b73e79647',
    # 'cookie': 't_fv=1766334944471; t_uid=oXiS51oZ0MHlAztnCg7y2eaxNf23MySN; lwrid=AgGbQcRWgBZ8E9Z3FJbGxe5uI13Q; lzd_cid=78bec316-34ff-4e36-8671-25dfcc94a269; cna=4Q/PIU4JgyICAUj/B0LlDl++; G_ENABLED_IDPS=google; lzd_login_lastlogintype=GOOGLE; _scid=2DUbYeMnT-NYXXQRBc7ICOtK1-QxKY1b; _fbp=fb.1.1766334987358.921743059657565348; _tt_enable_cookie=1; _ttp=01KD0W9ZDGGQFJQZ0TKARRYQCW_.tt.1; __itrace_wid=9e1f41cb-11a4-4104-940f-a9d83bdb89fd; __wpkreporterwid_=eeb20e2e-022e-48ad-8564-3fcaeb483847; _sctr=1%7C1793646000000; isg=BEhIJDaptoLLQNmnkOH44zr2GbBa8az7cSsbGgL5rkO23ehHqgA2i--eUK2tUGTT; hng=PK|en-PK|PKR|586; hng.sig=r_toJjRA4mFWv1tBW2q9fT0zCsISiUO2tGwT3abEM2c; lzd_sid=12d0119679c28ffa28dc8efd4968802c; _tb_token_=be8b73e79647; _ga=GA1.1.1531945487.1766334987; _scid_r=57UbYeMnT-NYXXQRBc7ICOtK1-QxKY1bwLbVmA; _fbc=fb.1.1795858094194.IwY2xjawV3ffdleHRuA2FlbQEwAHBkb2YFYWRpZAGrNcUgGOBdc3J0YwZhcHBfaWQQMjIyMDM5MTc4ODIwMDg5MgABH1tTlZgNyYbuzy_csDNb9HVCNj83TerlKK0F17sT719ubf-ViIq0i-S43a7Z_aem_-LGYRvs0V_emsw-QfNeVQg; ttcsid=1795858095153::kwM0p7TNQ78FUFtlIJx8.22.1795858095414.0::1.-6798.0::0.0.0.0::0.0.0; ttcsid_CHSTK53C77U4209V2DOG=1795858095151::9_7cI5YZNFMUPuIN5trz.21.1795858095414.0; _ga_5L4FRV3KPW=GS2.1.s1795858093$o29$g0$t1795858097$j56$l0$h0; _ga_C6SBBPVWWK=GS2.1.s1795858093$o29$g0$t1795858097$j56$l0$h0; t_sid=iCsuOzN2MnoooUXGhoOk4hsUIF1xz5Hp; utm_channel=SEO; _m_h5_tk=88ae2100b3ca5ef1826c7dd035599dd9_1796244804923; _m_h5_tk_enc=77181a395488f4265273f1992f5248a7; xlly_s=1; lwrtk=AAIEaxDVbVDHTuZSGxJRKnn155Pv4IpFx6THyxTebc5WGERxdOqsWCE=; g_state={"i_l":0,"i_ll":1796236526057,"i_e":{"enable_itp_optimization":24},"i_et":1796236526057}; lzd_uid=3888343; lzd_b_csg=29986c75; utm_origin=https://www.daraz.pk/; lzd_uti=%7B%22fpd%22%3A%222026-06-16%22%2C%22lpd%22%3A%222026-06-19%22%2C%22cnt%22%3A%226%22%7D; tfstk=gjZoB6bvCjO_xNOVjBo5tYyhNS_vN0iIWWKK9DhFujlXwQK8Lvm3KWvK8DF8ijm7DzKKw_i3L5nh61IOX8wmVD5O6J819loZpL8y94l20DHnZl39n8wSAK9vTNU4F60QsDkEYWoq3vHtYQlEUtmqFAme42-yuIljLDoEaXS43AD6aQ-rzt2qGvoETWoFnqljLDlUTDl_jBhg8rqVPXcx1CFMmoHorfyrZWFL0BgyP-lDYHoTE4cNvjxeYSDzLSzkc3SigzUU2mrPgCi4CrFrncjHKx4g30kuOGtS4Ry484qhJdGQo-ztor9RFxquIkDiuIWoOuFux4ZN6nGzooZn2rCkXXgUkug_2s-obPw-2yPVLHl3uvSrcE8wHUxI39E2RegrhxcOsVVu4xcX9CXcnF9mzxM5BtXDRpurhxcOntYaI4kjFOC..; epssw=14*A-IXkWrDDyOlBDDadznDDDRglYd1jaqoDudPUsJYoa5DDDIDoXo1jF3dwKxdDzDD-OgoOzzZQAlRRmXexlE1azDDZwjAY_uSDbunvTYO4cBqTTwngAFsaaL28UrrOaKGDRt9sAZL-1MWmdkv-NNzNfjryHcmY4nBWk2VqZR_WoQ1DoLMxfIqetq5YH25YHrDD60PxpQ3BKrXDDSwOH8ZeJisMRCn67vljRiZd5YKV2ODDPzvoo82MzuPoo1iCYmPMZ3rDqZdBxXsOQAw-gqtN9L4nl4jlq5YCrpsVWfKHsRMy7_-SwpjMqKCHshXjzDD2f6Vi_yNMKAr-f-OCXALtxeIHK2LBR9h2KALPWCxMKi_i_W-n93d',
}


def search_products(q: str) -> list[str]:
    params = {
        '_keyori': 'ss',
        'ajax': 'true',
        'from': 'search_history',
        'isFirstRequest': 'true',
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
        response = requests.get('https://www.daraz.pk/catalog/', params=params, headers=headers)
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


if __name__ == '__main__':
    result = search_products('mac to hdmi connector')
    with open('output.json', 'w') as f:
        json.dump(result, f, indent=4)