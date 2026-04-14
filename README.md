# Property Listings Scraper & API

A two-part tool for collecting and serving repossessed property listings from [Edifice Group](https://repossessedhousesforsale.com/properties/).

## Project Structure

```
.
├── scraper/
│   ├── scraper.py           # Python scraper
│   └── requirements.txt     # Python dependencies
├── api/
│   ├── server.js            # Express API server
│   └── package.json         # Node dependencies
├── listings.json             # Scraped data (generated)
└── README.md
```

## Prerequisites

- Python 3.8+
- Node.js 18+

## Step 1: Run the Scraper

```bash
cd scraper
pip install -r requirements.txt
python scraper.py
```

By default it scrapes **5 pages** of listings. You can pass a number to scrape more:

```bash
python scraper.py 10
```

This generates `listings.json` in the project root with entries like:

```json
{
  "title": "2 bedroom bungalow for sale in Hotton Close, Hull, HU9",
  "price": 85000,
  "location": "Hotton Close, Hull, East Riding of Yorkshire, HU9",
  "link": "https://repossessedhousesforsale.com/properties/174349085"
}
```

## Step 2: Start the API

```bash
cd api
npm install
npm start
```

The server runs on `http://localhost:3000` by default. Set `PORT` env var to change it.

## API Endpoints

### `GET /api/listings`

Returns all scraped listings with optional filtering.

**Query Parameters:**

| Param       | Type   | Description                        |
|-------------|--------|------------------------------------|
| `min_price` | number | Minimum price filter               |
| `max_price` | number | Maximum price filter               |
| `location`  | string | Case-insensitive location search   |
| `limit`     | number | Results per page (default: 50)     |
| `offset`    | number | Skip N results for pagination      |

**Examples:**

```bash
# All listings
curl http://localhost:3000/api/listings

# Properties under £150k in Hull
curl "http://localhost:3000/api/listings?max_price=150000&location=hull"

# Price range with pagination
curl "http://localhost:3000/api/listings?min_price=80000&max_price=200000&limit=10&offset=0"
```

**Response format:**

```json
{
  "total": 42,
  "count": 10,
  "offset": 0,
  "listings": [...]
}
```

### `GET /api/health`

Health check endpoint.

## Notes

- The scraper adds a 1.5s delay between page requests to be polite to the server
- Prices may be `null` for some listings where the price isn't publicly displayed
- Run the scraper periodically to keep the data fresh
