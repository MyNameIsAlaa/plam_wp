const express = require("express");
const cors = require("cors");
const fs = require("fs");
const path = require("path");

const app = express();
const PORT = process.env.PORT || 3000;
const LISTINGS_FILE = path.join(__dirname, "..", "listings.json");

app.use(cors());
app.use(express.json());

function loadListings() {
  if (!fs.existsSync(LISTINGS_FILE)) {
    return [];
  }
  const raw = fs.readFileSync(LISTINGS_FILE, "utf-8");
  return JSON.parse(raw);
}

app.get("/api/listings", (req, res) => {
  let listings = loadListings();

  if (listings.length === 0) {
    return res.status(404).json({
      error: "No listings found. Run the scraper first.",
    });
  }

  const { min_price, max_price, location, limit, offset } = req.query;

  if (min_price) {
    const min = parseInt(min_price);
    listings = listings.filter((l) => l.price !== null && l.price >= min);
  }

  if (max_price) {
    const max = parseInt(max_price);
    listings = listings.filter((l) => l.price !== null && l.price <= max);
  }

  if (location) {
    const q = location.toLowerCase();
    listings = listings.filter(
      (l) => l.location && l.location.toLowerCase().includes(q)
    );
  }

  const total = listings.length;
  const start = parseInt(offset) || 0;
  const count = parseInt(limit) || 50;
  const paginated = listings.slice(start, start + count);

  res.json({
    total,
    count: paginated.length,
    offset: start,
    listings: paginated,
  });
});

app.get("/api/health", (_req, res) => {
  res.json({ status: "ok", timestamp: new Date().toISOString() });
});

app.listen(PORT, () => {
  console.log(`Listings API running at http://localhost:${PORT}`);
  console.log(`Endpoints:`);
  console.log(`  GET /api/listings`);
  console.log(`  GET /api/listings?min_price=100000&max_price=200000`);
  console.log(`  GET /api/listings?location=hull`);
  console.log(`  GET /api/health`);
});
