# Quickstart Guide - Smart-Search v1.1.0

## 📋 System Requirements

- Python 3.10+
- Node.js (optional, for frontend development)
- Redis (optional, for advanced caching features)

## 🚀 Installation & Start

### 1. Clone Repository

```bash
cd /path/to/smart-search
```

### 2. Create Virtual Environment

```bash
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# or
venv\Scripts\activate  # Windows
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables (Optional)

```bash
# Create `.env` file with:
REDIS_HOST=localhost
REDIS_PORT=6379
WIKIPEDIA_LANG=en
GOOGLE_API_KEY=your_api_key
YOUTUBE_API_KEY=your_api_key
```

### 5. Start Server

```bash
python server.py
```

The server is now running at: **http://localhost:8000**

---

## 🎨 Frontend available at:

- **Main App**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs (Swagger UI)
- **API Schema**: http://localhost:8000/openapi.json

---

## 📝 CLI Usage (Optional)

```bash
# Simple search
python main.py "Pythagoras Theorem"

# With AI explanations (slower, but more detailed)
python main.py --ai "Quantum Mechanics"

# Without local caching (always fresh from Wikipedia)
python main.py --no-cache "Relativity"

# With export
python main.py --export markdown "Linear Algebra"
```

---

## 🔧 Configuration

### Server Configuration

**File**: `server.py`

```python
# Adjust Rate Limiting
max_requests = 30  # Per hour
window_seconds = 3600

# Adjust Cache TTL
TTL_HOURS = 24  # Cache duration
```

### Enable Caching with Redis

```python
# In server.py:
from core.utils.cache_manager import CacheManager
cache_manager = CacheManager(use_redis=True)
```

### Adjust Logging Level

```python
# In core/utils/logger.py:
self.logger.setLevel(logging.DEBUG)  # or INFO, WARNING, ERROR
```

---

## 📊 Available Endpoints

### Search & Data

```bash
# Search
POST /api/search
Body: { "query": "Pythagoras" }

# Autocomplete Suggestions
GET /api/suggestions?q=Pytha

# All Topics
GET /api/topics

# Specific Topic
GET /api/topics/mathematics/pythagoras_theorem

# Search History (Server-side)
GET /api/search-history?limit=20
```

### Export

```bash
# Export Results
POST /api/export
Body: {
  "query": "Pythagoras",
  "format": "markdown|latex|pdf"
}
```

### Admin

```bash
# Cache Statistics
GET /api/cache/stats

# Clear Cache
POST /api/cache/clear

# Health Check
GET /api/health
```

---

## 🎯 Test Main Features

### 1. **Test Search**

Enter a search term:

- "Pythagoras" → Mathematics
- "Ohm's Law" → Physics
- "Algorithm" → Computer Science

### 2. **Favorites**

- Click ⭐ button → Add to favorites
- Sidebar → Show/manage "Favorites"

### 3. **Dark Mode**

- Click 🌙 button top right
- Setting is saved

### 4. **Export**

- 📥 Export Button → Choose format
- File is downloaded

### 5. **Filter**

- 🔍 Filter Button
- Filter by type: Formulas, Videos, etc.

### 6. **Autocomplete**

- Type in search field
- Suggestions are displayed

---

## 📁 Project Structure

```
smart-search/
├── core/
│   ├── builder/          # KnowledgeBuilder Orchestrator
│   ├── classification/   # Classification & Routing
│   ├── formulas/         # Formula Processing
│   ├── translation/      # Translation Support
│   ├── utils/            # Utilities (Logger, Cache, Error)
│   ├── web/              # Web Scraping
│   ├── wikipedia/        # Wikipedia API
│   └── youtube/          # YouTube Search
├── static/
│   ├── index.html        # Main Page
│   ├── app.js            # Frontend Logic
│   ├── storage.js        # History, Favorites, Export
│   ├── service-worker.js # Offline Support
│   └── style.css         # Styling (Dark Mode ready)
├── data/                 # Local JSON Database
├── logs/                 # Log Files
├── cache/                # Cache Files
├── server.py             # FastAPI Server
├── main.py               # CLI Interface
└── FEATURES_v1.1.0.md    # Feature Documentation
```

---

## 🐛 Common Issues & Solutions

### Issue: "ModuleNotFoundError: No module named 'fastapi'"

**Solution**:

```bash
pip install -r requirements.txt
```

### Issue: "Port 8000 already in use"

**Solution**:

```bash
# Use another port:
python server.py --port 8001

# Or kill existing process:
lsof -ti:8000 | xargs kill -9
```

### Issue: "Service Worker not registered"

**Solution**:

```javascript
// Check in Browser Console:
navigator.serviceWorker.getRegistrations().then((r) => console.log(r));
```

### Issue: "Cache not working"

**Solution**:

```bash
# Clear cache:
curl -X POST http://localhost:8000/api/cache/clear

# Or manually:
rm -rf cache/*.json
```

### Issue: "LocalStorage data disappeared"

**Solution**:

```bash
# LocalStorage is browser-specific, try:
1. Close Private/Incognito window
2. Do not clear browser cache
3. Check extension problems (ad-blockers)
```

---

## 🚀 Production Deployment

### With Docker

```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
CMD ["python", "server.py"]
```

### With Gunicorn

```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:8000 server:app
```

### With Nginx Reverse Proxy

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

---

## 📈 Performance Tips

1. **Enable Redis**: Faster caching
2. **Use CDN**: For images/assets
3. **Index Database**: If PostgreSQL is used
4. **Gzip Compression**: In Nginx/Gunicorn
5. **Service Worker**: For offline & fast loading

---

## 🧪 Testing

```bash
# Test API with curl
curl -X POST http://localhost:8000/api/search \
  -H "Content-Type: application/json" \
  -d '{"query": "Pythagoras"}'

# With jq (JSON Formatting)
curl http://localhost:8000/api/health | jq
```

---

## 📞 Support & Updates

- **Logs**: `logs/app_*.log`
- **Errors**: `logs/errors_*.log`
- **Docs**: See [FEATURES_v1.1.0.md](./FEATURES_v1.1.0.md)

---

## **Ready to go!** 🎉
For questions or issues, see Logs or Browser Console (F12).
