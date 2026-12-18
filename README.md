# daraz-scraper

Running `python main.py` searches Daraz for the configured query and saves each
product's name, rating, price, review count, seller name, and URL to
`result_output.json`. It then fetches the first five reviews for each product
and saves the responses in `reviews.json`. The complete raw search response for
each page is saved together in `response.json`.

```python
import json
from main import fetch_reviews, search_products

products = search_products("mac to hdmi connector")
reviews_by_item_id = fetch_reviews([product["url"] for product in products])
```