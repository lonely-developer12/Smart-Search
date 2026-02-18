/**
 * Client-Side Data Persistence Layer
 * ===================================
 * Manages all localStorage-based persistence:
 * - Search history tracking (with deduplication)
 * - Favorites/bookmarks management
 * - User settings (dark mode, preferences)
 * - Export formatting utilities
 * - Autocomplete suggestions
 *
 * All data is stored in browser's localStorage (typically ~5-10MB limit per domain)
 * Data persists across browser sessions until explicitly cleared
 */

/**
 * HistoryManager: Handles search history, favorites, and settings persistence
 * Uses localStorage keys prefixed with 'la_' (Learning Assistant)
 */
class HistoryManager {
  constructor() {
    // Maximum number of search history items to keep
    this.maxHistoryItems = 50;

    // ===== LOCALSTORAGE KEYS =====
    this.storageKey = 'la_search_history'; // Search query history
    this.favoritesKey = 'la_favorites'; // Bookmarked topics
    this.settingsKey = 'la_settings'; // User preferences
  }

  // ===== SEARCH HISTORY METHODS =====
  /**
   * Add a search query to history
   * Automatically deduplicates (moves recent instance to top)
   * Increments count for repeated searches
   *
   * Args: query - the search term to add
   */
  addToHistory(query) {
    const history = this.getHistory();
    // Insert new search at beginning with timestamp and count
    history.unshift({
      query: query,
      timestamp: new Date().toISOString(),
      count: (history.find((h) => h.query === query)?.count || 0) + 1,
    });

    // Remove duplicates, keeping only the most recent occurrence
    const unique = [];
    const seen = new Set();
    for (const item of history) {
      if (!seen.has(item.query)) {
        unique.push(item);
        seen.add(item.query);
      }
    }

    // Save to localStorage, keeping only the most recent items
    localStorage.setItem(
      this.storageKey,
      JSON.stringify(unique.slice(0, this.maxHistoryItems))
    );
  }

  /**
   * Retrieve full search history from localStorage
   * Returns: Array of history items with query, timestamp, and count
   */
  getHistory() {
    try {
      const history = localStorage.getItem(this.storageKey);
      return history ? JSON.parse(history) : [];
    } catch (e) {
      console.error('Error reading history:', e);
      return [];
    }
  }

  /**
   * Clear all search history
   * Removes the entire search history entry from localStorage
   */
  clearHistory() {
    localStorage.removeItem(this.storageKey);
  }

  // ===== FAVORITES =====
  addToFavorites(topic, subject, data) {
    const favorites = this.getFavorites();
    const favorite = {
      id: `${subject}/${topic}`,
      topic: topic,
      subject: subject,
      timestamp: new Date().toISOString(),
      summary: data?.summary?.substring(0, 200) || '',
    };

    // Remove if already exists, add to top
    const filtered = favorites.filter((f) => f.id !== favorite.id);
    filtered.unshift(favorite);

    localStorage.setItem(
      this.favoritesKey,
      JSON.stringify(filtered.slice(0, 100))
    );
  }

  removeFavorite(topicId) {
    const favorites = this.getFavorites().filter((f) => f.id !== topicId);
    localStorage.setItem(this.favoritesKey, JSON.stringify(favorites));
  }

  getFavorites() {
    try {
      const favorites = localStorage.getItem(this.favoritesKey);
      return favorites ? JSON.parse(favorites) : [];
    } catch (e) {
      console.error('Error reading favorites:', e);
      return [];
    }
  }

  isFavorite(topicId) {
    return this.getFavorites().some((f) => f.id === topicId);
  }

  // ===== SETTINGS =====
  updateSettings(settings) {
    const current = this.getSettings();
    const updated = { ...current, ...settings };
    localStorage.setItem(this.settingsKey, JSON.stringify(updated));
    return updated;
  }

  getSettings() {
    try {
      const settings = localStorage.getItem(this.settingsKey);
      return settings
        ? JSON.parse(settings)
        : {
            darkMode: false,
            autoSuggest: true,
            showMetadata: true,
            resultsPerPage: 10,
          };
    } catch (e) {
      console.error('Error reading settings:', e);
      return {};
    }
  }
}

/**
 * Export Manager
 * Handles exporting results in various formats
 */
class ExportManager {
  constructor() {
    this.baseUrl = '/api/export';
  }

  async exportMarkdown(query) {
    return this._export(query, 'markdown');
  }

  async exportLatex(query) {
    return this._export(query, 'latex');
  }

  async exportPDF(query) {
    return this._export(query, 'pdf');
  }

  async _export(query, format) {
    try {
      const response = await fetch(this.baseUrl, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ query, format }),
      });

      if (!response.ok) {
        throw new Error(`Export failed: ${response.statusText}`);
      }

      const result = await response.json();
      this._downloadFile(result.content, result.filename, format);
      return result;
    } catch (error) {
      console.error('Export error:', error);
      throw error;
    }
  }

  _downloadFile(content, filename, format) {
    const element = document.createElement('a');
    let mimeType = 'text/plain';

    if (format === 'markdown') {
      mimeType = 'text/markdown';
    } else if (format === 'latex') {
      mimeType = 'text/x-tex';
    } else if (format === 'pdf') {
      mimeType = 'application/pdf';
    }

    element.setAttribute(
      'href',
      `data:${mimeType};charset=utf-8,${encodeURIComponent(content)}`
    );
    element.setAttribute('download', filename);
    element.style.display = 'none';

    document.body.appendChild(element);
    element.click();
    document.body.removeChild(element);
  }

  /**
   * Convert results to Markdown format (client-side)
   */
  formatAsMarkdown(data) {
    let markdown = `# ${data.topic}\n\n`;
    markdown += `**Source:** ${data.from_cache ? 'Local Cache' : 'Wikipedia'}\n\n`;

    if (data.summary) {
      markdown += `## Summary\n${data.summary}\n\n`;
    }

    if (data.formulas && data.formulas.length > 0) {
      markdown += `## Formulas (${data.formulas.length})\n`;
      data.formulas.forEach((f, i) => {
        markdown += `\n### ${i + 1}. ${f.description || 'Formula'}\n`;
        markdown += `\`\`\`latex\n${f.latex}\n\`\`\`\n`;
      });
    }

    if (data.web_resources && data.web_resources.length > 0) {
      markdown += `\n## Web Resources\n`;
      data.web_resources.forEach((r) => {
        markdown += `- [${r.title}](${r.url})\n`;
      });
    }

    return markdown;
  }

  /**
   * Convert results to LaTeX format (client-side)
   */
  formatAsLatex(data) {
    let latex = `\\documentclass{article}\n`;
    latex += `\\usepackage{amsmath}\n`;
    latex += `\\usepackage{amssymb}\n`;
    latex += `\\usepackage{hyperref}\n`;
    latex += `\\begin{document}\n\n`;
    latex += `\\section*{${data.topic}}\n\n`;

    if (data.summary) {
      latex += `${data.summary}\n\n`;
    }

    if (data.formulas && data.formulas.length > 0) {
      latex += `\\subsection*{Mathematical Formulas}\n`;
      data.formulas.forEach((f, i) => {
        latex += `\\subsubsection*{${i + 1}. ${f.description || 'Formula'}}\n`;
        latex += `\\[\n${f.latex}\n\\]\n\n`;
      });
    }

    latex += `\\end{document}`;
    return latex;
  }
}

/**
 * Autocomplete / Suggestions Manager
 */
class SuggestionsManager {
  constructor() {
    this.suggestionsUrl = '/api/suggestions';
    this.debounceTimer = null;
  }

  async getSuggestions(query) {
    if (query.length < 2) return [];

    try {
      const response = await fetch(
        `${this.suggestionsUrl}?q=${encodeURIComponent(query)}`
      );
      if (!response.ok) throw new Error('Failed to fetch suggestions');
      const data = await response.json();
      return data.suggestions || [];
    } catch (error) {
      console.error('Suggestions error:', error);
      return [];
    }
  }

  displaySuggestions(suggestions, callback) {
    // This will be called with a callback to insert suggestions into the DOM
    if (callback && typeof callback === 'function') {
      callback(suggestions);
    }
  }
}

// Global instances
const historyManager = new HistoryManager();
const exportManager = new ExportManager();
const suggestionsManager = new SuggestionsManager();
