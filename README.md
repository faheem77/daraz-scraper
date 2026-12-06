# daraz-scraper

Running `python main.py` searches Daraz for the configured query, saves the
product URLs to `output.json`, fetches the first five reviews for each product,
and saves the responses in `reviews.json`. The complete raw search response for
each page is saved together in `response.json`.

```python
import json
from main import fetch_reviews, search_products

product_urls = search_products("mac to hdmi connector")
reviews_by_item_id = fetch_reviews(product_urls)
```