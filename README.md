# daraz-scraper

Use `search_products(q)` to search Daraz and get SKU-specific product URLs as a
list. The complete raw response for each page is saved together in
`response.json`:

```python
from main import search_products

urls = search_products("mac to hdmi connector")
```