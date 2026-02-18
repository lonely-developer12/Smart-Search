# 🧠 Smart-Search

> **An intelligent Smart-Search for knowledge discovery, math rendering, and multi-source research.**

Smart-Search combines data from Wikipedia, YouTube, and the Web to create rich, interactive learning materials. It features AI-powered explanations, LaTeX formula rendering, and export capabilities for students and researchers.

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![Status](https://img.shields.io/badge/status-active-success)

---

## ✨ Key Features

- 🔍 **Aggregated Search**: Unified results from Wikipedia, Web, and YouTube.
- 📐 **Math Support**: Automatic detection and rendering of LaTeX formulas (MathJax).
- 🤖 **AI Explanations**: (Optional) AI-powered breakdown of complex formulas and concepts.
- 📥 **Export Research**: Download your findings as **Markdown**, **LaTeX**, or **PDF**.
- 🌓 **Modern UI**: Dark mode, responsive design, and favorites system.
- ⚡ **Performance**: Multi-level caching (Redis/Local), autocomplete, and offline support.

## 🚀 Quick Start

### Prerequisites

- Python 3.10+
- (Optional) Redis for advanced caching

### Installation

```bash
# 1. Clone Repos
git clone https://github.com/lonely-developer12/smart-search.git
cd smart-search

# 2. Setup Virtual Environment
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# or venv\Scripts\activate  # Windows

# 3. Install Requirements
pip install -r requirements.txt

# 4. Run Server
python server.py
```

The application will be available at **http://localhost:8000**.

## 📖 Documentation

Detailed documentation is available in the following files:

- **[QUICKSTART.md](./QUICKSTART.md)**: Full installation and usage guide.
- **[FEATURES.md](./FEATURES_v1.1.0.md)**: detailed breakdown of all features (v1.1.0).
- **[CODE_DOCUMENTATION.md](./CODE_DOCUMENTATION.md)**: Technical architecture and implementation details.
- **[CORE_MODULES.md](./CORE_MODULES_DOCUMENTATION.md)**: Deep dive into the core processing modules.

## 🛠️ Technology Stack

- **Backend**: FastAPI (Python)
- **Frontend**: Vanilla JS, HTML5, CSS3 (No framework overhead)
- **Data Sources**: Wikipedia API, DuckDuckGo, YouTube (No-API)
- **Caching**: Redis / Local JSON

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the project
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 License

Distributed under the MIT License. See `LICENSE` for more information.
