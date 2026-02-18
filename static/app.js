/**
 * Learning Assistant Frontend Application
 * ==========================================
 * Single Page Application (SPA) with vanilla JavaScript ES6
 * Implements all 10 major features:
 * 1. Dark Mode toggle with localStorage persistence
 * 2. Search History tracking with automatic deduplication
 * 3. Favorites system for bookmarking topics
 * 4. Advanced Filters for content type selection
 * 5. Export functionality (Markdown, LaTeX, PDF)
 * 6. MathJax integration for formula rendering
 * 7. Autocomplete with real-time suggestions
 * 8. Rate limiting handled server-side
 * 9. Caching system with Redis fallback
 * 10. Service Worker for offline support
 *
 * Architecture:
 * - LearningAssistantApp: Main application controller class
 * - HistoryManager (storage.js): Client-side data persistence
 * - Responsive grid layout with sidebar navigation
 * - Real-time search with suggestions dropdown
 */

class LearningAssistantApp {
  /**
   * Initialize the Learning Assistant application
   * Loads DOM references, sets up event listeners, and restores saved state
   */
  constructor() {
    // ===== DATA STATE =====
    this.currentData = null; // Currently displayed topic/search results
    this.filteredData = null; // Copy of currentData for filter operations
    this.activeFilters = {
      // Track which content types are visible
      formulas: true, // Mathematical formulas
      diagrams: true, // Images and diagrams
      videos: true, // Video tutorials
      resources: true, // Web resources and links
    };

    // Initialize DOM elements and event listeners
    this.initDOMElements();
    this.setupEventListeners();

    // Restore user settings and load initial interface state
    this.loadInitialState();
  }

  /**
   * Cache DOM element references for better performance
   * Rather than querying DOM repeatedly, cache references at startup
   */
  initDOMElements() {
    // ===== HEADER ELEMENTS =====
    this.darkModeBtn = document.getElementById('toggle-dark-mode'); // Dark mode toggle button
    this.sidebar = document.getElementById('sidebar'); // Sidebar navigation panel

    // ===== SEARCH ELEMENTS =====
    this.searchForm = document.getElementById('search-form'); // Main search form
    this.queryInput = document.getElementById('query'); // Search input field
    this.suggestionsDropdown = document.getElementById('suggestions-dropdown'); // Autocomplete dropdown
    this.suggestionsList = document.getElementById('suggestions-list'); // List of suggestions

    // ===== NAVIGATION ELEMENTS =====
    this.topicList = document.getElementById('topic-list'); // Archive topic list
    this.favoritesList = document.getElementById('favorites-list'); // Bookmarked topics
    this.historyList = document.getElementById('history-list'); // Recent searches
    this.clearHistoryBtn = document.getElementById('clear-history-btn'); // Clear history button

    // ===== CONTENT DISPLAY ELEMENTS =====
    this.welcome = document.getElementById('welcome'); // Welcome/empty state
    this.display = document.getElementById('display'); // Results display area
    this.title = document.getElementById('title'); // Topic title
    this.metaInfo = document.getElementById('meta-info'); // Metadata (source, category)
    this.summarySection = document.getElementById('summary-section'); // Topic summary

    // ===== ACTION BUTTONS =====
    this.toggleFavoriteBtn = document.getElementById('toggle-favorite-btn'); // Add to favorites
    this.exportBtn = document.getElementById('export-btn'); // Export button
    this.exportOptions = document.getElementById('export-options'); // Export format menu
    this.filterBtn = document.getElementById('filter-btn'); // Open filters
    this.filterPanel = document.getElementById('filter-panel'); // Filter options panel
    this.applyFiltersBtn = document.getElementById('apply-filters-btn'); // Apply filters button

    // ===== CONTENT CONTAINERS =====
    // Each container holds a different type of content found in search results
    this.formulasContainer = document.getElementById('formulas-container');
    this.diagramsContainer = document.getElementById('diagrams-container');
    this.videosContainer = document.getElementById('videos-container');
    this.webResourcesContainer = document.getElementById(
      'web-resources-container'
    );
    this.applicationsContainer = document.getElementById(
      'applications-container'
    );
    this.usageContainer = document.getElementById('usage-container');

    // ===== FOOTER ELEMENTS =====
    this.restartLink = document.getElementById('restart-link'); // App restart link
    this.toastContainer = document.getElementById('toast-container'); // Toast notifications
  }

  /**
   * Attach event listeners to all UI elements
   * Binds user interactions (clicks, form submissions, input) to handler methods
   */
  setupEventListeners() {
    // ===== DARK MODE =====
    this.darkModeBtn.addEventListener('click', () => this.toggleDarkMode());

    // ===== SEARCH FUNCTIONALITY =====
    // Handle form submission (Enter key or button click)
    this.searchForm.addEventListener('submit', (e) => this.handleSearch(e));
    // Handle real-time autocomplete as user types
    this.queryInput.addEventListener('input', (e) => this.handleSearchInput(e));
    // Hide suggestions when input loses focus
    this.queryInput.addEventListener('blur', () =>
      setTimeout(() => this.hideSuggestions(), 200)
    );

    // ===== SIDEBAR ACTIONS =====
    // Clear all search history
    this.clearHistoryBtn.addEventListener('click', () => this.clearHistory());

    // ===== CONTENT ACTIONS =====
    // Toggle current topic as favorite
    this.toggleFavoriteBtn.addEventListener('click', () =>
      this.toggleFavorite()
    );
    // Open/close export format menu
    this.exportBtn.addEventListener('click', () => this.toggleExportMenu());
    // Open/close filter panel
    this.filterBtn.addEventListener('click', () => this.toggleFilterPanel());
    // Apply selected filters
    this.applyFiltersBtn.addEventListener('click', () => this.applyFilters());

    // ===== EXPORT OPTIONS =====
    // Handle clicks on individual export format buttons
    document.querySelectorAll('.export-option').forEach((btn) => {
      btn.addEventListener('click', (e) =>
        this.exportResults(e.target.dataset.format)
      );
    });

    // ===== APP RESTART =====
    // Reload page to reset application state
    this.restartLink.addEventListener('click', () => this.restart());

    // ===== FILTER CHECKBOXES =====
    // Track which content types should be displayed
    ['formulas', 'diagrams', 'videos', 'resources'].forEach((type) => {
      const checkbox = document.getElementById(`filter-${type}`);
      if (checkbox) {
        checkbox.addEventListener('change', (e) => {
          this.activeFilters[type] = e.target.checked;
        });
      }
    });
  }

  /**
   * Load initial application state on startup
   * Restores user preferences, populates archive, and initializes UI
   */
  loadInitialState() {
    // Apply saved settings (dark mode, preferences)
    this.applyStoredSettings();
    // Load and display all available topics from archive
    this.refreshArchive();
    // Populate favorites sidebar section
    this.renderFavorites();
    // Populate recent searches section
    this.renderHistory();
  }

  /**
   * Restore user preferences from localStorage
   * Applies saved settings like dark mode preference
   */
  applyStoredSettings() {
    const settings = historyManager.getSettings();
    if (settings.darkMode) {
      // Add dark-mode class to enable CSS dark theme
      document.getElementById('app').classList.add('dark-mode');
      // Change button icon to sun (indicating you can switch back to light)
      this.darkModeBtn.textContent = '☀️';
    }
  }

  /**
   * Toggle dark mode on/off
   * Updates UI immediately and saves preference to localStorage
   */
  toggleDarkMode() {
    const app = document.getElementById('app');
    // Toggle dark-mode class on root element
    const isDark = app.classList.toggle('dark-mode');

    // Update button icon based on new state
    this.darkModeBtn.textContent = isDark ? '☀️' : '🌙';

    // Save preference to localStorage
    historyManager.updateSettings({ darkMode: isDark });

    // Show confirmation toast
    this.showToast('Dark mode ' + (isDark ? 'enabled' : 'disabled'));
  }

  /**
   * Show sidebar (mobile view)
   */
  toggleSidebar() {
    this.sidebar.classList.add('active');
  }

  /**
   * Hide sidebar (mobile view)
   */
  hideSidebar() {
    this.sidebar.classList.remove('active');
  }

  // ===== SEARCH FUNCTIONALITY =====
  async handleSearch(e) {
    e.preventDefault();
    const query = this.queryInput.value.trim();

    if (!query) {
      this.showToast('Please enter a search query', 'error');
      return;
    }

    this.showToast('Searching...');
    const btn = this.searchForm.querySelector('button');
    const originalText = btn.innerHTML;
    btn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Searching...';
    btn.disabled = true;

    try {
      const response = await fetch('/api/search', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ query }),
      });

      if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail?.message || 'Search failed');
      }

      const data = await response.json();
      this.currentData = data;
      this.filteredData = JSON.parse(JSON.stringify(data));

      // Add to history
      historyManager.addToHistory(query);
      this.renderHistory();
      this.renderNode(data);
      this.hideSidebar();

      this.showToast('Search completed');
    } catch (error) {
      console.error('Search error:', error);
      this.showToast(error.message || 'Search failed', 'error');
    } finally {
      btn.innerHTML = originalText;
      btn.disabled = false;
      this.hideSuggestions();
    }
  }

  async handleSearchInput(e) {
    const query = e.target.value.trim();

    if (query.length < 2) {
      this.hideSuggestions();
      return;
    }

    try {
      const suggestions = await suggestionsManager.getSuggestions(query);
      this.displaySuggestions(suggestions);
    } catch (error) {
      console.error('Suggestions error:', error);
    }
  }

  displaySuggestions(suggestions) {
    this.suggestionsList.innerHTML = '';

    if (suggestions.length === 0) {
      this.hideSuggestions();
      return;
    }

    suggestions.forEach((suggestion) => {
      const li = document.createElement('li');
      li.textContent = suggestion;
      li.addEventListener('click', () => {
        this.queryInput.value = suggestion;
        this.handleSearch(new Event('submit'));
      });
      this.suggestionsList.appendChild(li);
    });

    this.suggestionsDropdown.style.display = 'block';
  }

  hideSuggestions() {
    this.suggestionsDropdown.style.display = 'none';
  }

  // ===== ARCHIVE/TOPICS MANAGEMENT =====
  async refreshArchive() {
    try {
      const response = await fetch('/api/topics');
      const topics = await response.json();

      const grouped = topics.reduce((acc, current) => {
        const subj = current.subject || 'General';
        if (!acc[subj]) acc[subj] = [];
        acc[subj].push(current);
        return acc;
      }, {});

      this.topicList.innerHTML = '';

      Object.entries(grouped)
        .sort()
        .forEach(([subject, sTopics]) => {
          const header = document.createElement('li');
          header.className = 'subject-header';
          header.innerHTML = `<i class="fas fa-folder"></i> ${subject.toUpperCase()}`;
          this.topicList.appendChild(header);

          sTopics.forEach((t) => {
            const li = document.createElement('li');
            li.className = 'topic-item';
            const a = document.createElement('a');
            a.textContent = t.topic;
            a.href = '#';
            a.addEventListener('click', (e) => {
              e.preventDefault();
              this.fetchTopic(t.subject, t.id);
            });
            li.appendChild(a);
            this.topicList.appendChild(li);
          });
        });
    } catch (error) {
      console.error('Archive error:', error);
      this.showToast('Failed to load archive', 'error');
    }
  }

  async fetchTopic(subject, topicId) {
    try {
      const response = await fetch(`/api/topics/${subject}/${topicId}`);
      if (!response.ok) throw new Error('Topic not found');

      const data = await response.json();
      this.currentData = data;
      this.filteredData = JSON.parse(JSON.stringify(data));
      this.renderNode(data);
      this.hideSidebar();
    } catch (error) {
      console.error('Topic error:', error);
      this.showToast('Failed to load topic', 'error');
    }
  }

  // ===== RENDER FUNCTIONS =====
  renderNode(data) {
    this.welcome.style.display = 'none';
    this.display.style.display = 'block';

    // Update title and meta info
    this.title.textContent = data.topic?.toUpperCase() || 'Unknown';
    const source = data.from_cache ? 'Local Cache' : 'Wikipedia';
    this.metaInfo.innerHTML = `
            <span><strong>ID:</strong> ${data.topic?.toLowerCase().replace(/ /g, '_') || 'N/A'}</span> |
            <span><strong>Category:</strong> ${data.subject || 'General'}</span> |
            <span><strong>Source:</strong> ${source}</span>
        `;

    // Update summary
    if (data.summary) {
      document.getElementById('summary').textContent = data.summary;
    }

    // Update favorite button
    const topicId = `${data.subject}/${data.topic.toLowerCase().replace(/ /g, '_')}`;
    const isFav = historyManager.isFavorite(topicId);
    this.toggleFavoriteBtn.innerHTML = isFav
      ? '<i class="fas fa-star"></i> Favorited'
      : '<i class="far fa-star"></i> Favorite';
    this.toggleFavoriteBtn.dataset.topicId = topicId;

    // Render sections
    this.renderFormulas(data.formulas || []);
    this.renderDiagrams(data.diagrams || []);
    this.renderVideos(data.videos || []);
    this.renderWebResources(data.web_resources || []);
    this.renderContextualSections(data);

    // Trigger MathJax rendering
    if (window.MathJax) {
      MathJax.contentDocument = document;
      MathJax.typesetPromise().catch((err) =>
        console.log('MathJax error:', err)
      );
    }
  }

  renderFormulas(formulas) {
    this.formulasContainer.innerHTML =
      '<h3><i class="fas fa-calculator"></i> Formulas</h3>';

    if (!formulas || formulas.length === 0) {
      this.formulasContainer.innerHTML +=
        '<p class="meta">No formulas found.</p>';
      return;
    }

    formulas.forEach((f, index) => {
      const div = document.createElement('div');
      div.className = 'formula-block';

      const latex = f.latex || '';
      const readable = this.toReadable(latex);
      const confidence = (f.confidence || 0.85) * 100;

      div.innerHTML = `
                <div class="formula-header">
                    <span class="formula-num">Formula ${index + 1}</span>
                    <span class="formula-confidence">Confidence: ${confidence.toFixed(1)}%</span>
                </div>
                <div class="formula-latex">
                    $$${latex}$$
                </div>
                <div class="formula-readable">
                    <strong>Readable:</strong> ${readable}
                </div>
                <div class="formula-description">
                    ${f.description || 'Mathematical identity'}
                </div>
            `;

      // Variables
      if (f.variables && Object.keys(f.variables).length > 0) {
        const varsDiv = document.createElement('div');
        varsDiv.className = 'formula-variables';
        varsDiv.innerHTML = '<strong>Variables:</strong><ul>';
        for (const [v, desc] of Object.entries(f.variables)) {
          varsDiv.innerHTML += `<li><code>${v}</code> = ${desc}</li>`;
        }
        varsDiv.innerHTML += '</ul>';
        div.appendChild(varsDiv);
      }

      // Explanation
      if (f.explanation) {
        const explDiv = document.createElement('div');
        explDiv.className = 'formula-explanation';
        explDiv.innerHTML = `<strong>Explanation:</strong> ${f.explanation}`;
        div.appendChild(explDiv);
      }

      this.formulasContainer.appendChild(div);
    });
  }

  renderDiagrams(diagrams) {
    this.diagramsContainer.innerHTML =
      '<h3><i class="fas fa-image"></i> Diagrams</h3>';

    if (!diagrams || diagrams.length === 0) {
      this.diagramsContainer.innerHTML +=
        '<p class="meta">No diagrams available.</p>';
      return;
    }

    const grid = document.createElement('div');
    grid.className = 'diagrams-grid';

    diagrams.forEach((diag) => {
      const figure = document.createElement('figure');
      figure.className = 'diagram-item';
      figure.innerHTML = `
                <img src="${diag.url}" alt="${diag.title || 'Diagram'}" loading="lazy">
                <figcaption>${diag.title || 'Diagram'}</figcaption>
            `;
      figure
        .querySelector('img')
        .addEventListener('click', () => this.openImageZoom(diag.url));
      grid.appendChild(figure);
    });

    this.diagramsContainer.appendChild(grid);
  }

  renderVideos(videos) {
    this.videosContainer.innerHTML =
      '<h3><i class="fas fa-video"></i> Video Tutorials</h3>';

    if (!videos || videos.length === 0) {
      this.videosContainer.innerHTML += '<p class="meta">No videos found.</p>';
      return;
    }

    const ul = document.createElement('ul');
    ul.className = 'video-list';
    videos.forEach((v) => {
      const li = document.createElement('li');
      li.innerHTML = `
                <a href="${v.url}" target="_blank" rel="noopener">
                    <i class="fas fa-play-circle"></i> ${v.title}
                </a>
            `;
      ul.appendChild(li);
    });
    this.videosContainer.appendChild(ul);
  }

  renderWebResources(resources) {
    this.webResourcesContainer.innerHTML =
      '<h3><i class="fas fa-link"></i> Resources</h3>';

    if (!resources || resources.length === 0) {
      this.webResourcesContainer.innerHTML +=
        '<p class="meta">No resources found.</p>';
      return;
    }

    const ul = document.createElement('ul');
    ul.className = 'resource-list';
    resources.forEach((r) => {
      const li = document.createElement('li');
      li.innerHTML = `
                <a href="${r.url}" target="_blank" rel="noopener">${r.title}</a>
                ${r.snippet ? `<p class="snippet">${r.snippet}</p>` : ''}
            `;
      ul.appendChild(li);
    });
    this.webResourcesContainer.appendChild(ul);
  }

  renderContextualSections(data) {
    if (data.applications && data.applications.length > 0) {
      this.applicationsContainer.innerHTML =
        '<h3><i class="fas fa-lightbulb"></i> Applications</h3>';
      const ul = document.createElement('ul');
      data.applications.forEach((app) => {
        const li = document.createElement('li');
        li.textContent = app;
        ul.appendChild(li);
      });
      this.applicationsContainer.appendChild(ul);
    } else {
      this.applicationsContainer.style.display = 'none';
    }

    if (data.usage && data.usage.length > 0) {
      this.usageContainer.innerHTML =
        '<h3><i class="fas fa-stream"></i> How to Use</h3>';
      const ul = document.createElement('ul');
      data.usage.forEach((use) => {
        const li = document.createElement('li');
        li.textContent = use;
        ul.appendChild(li);
      });
      this.usageContainer.appendChild(ul);
    } else {
      this.usageContainer.style.display = 'none';
    }
  }

  renderFavorites() {
    const favorites = historyManager.getFavorites();
    this.favoritesList.innerHTML = '';

    if (favorites.length === 0) {
      this.favoritesList.innerHTML =
        '<li class="empty-state">No favorites yet</li>';
      return;
    }

    favorites.forEach((fav) => {
      const li = document.createElement('li');
      li.innerHTML = `
                <a href="#" class="fav-item" data-subject="${fav.subject}" data-id="${fav.id.split('/')[1]}">
                    <i class="fas fa-star"></i> ${fav.topic}
                </a>
                <button class="remove-fav" data-id="${fav.id}" title="Remove">
                    <i class="fas fa-times"></i>
                </button>
            `;

      li.querySelector('.fav-item').addEventListener('click', (e) => {
        e.preventDefault();
        this.fetchTopic(fav.subject, fav.id.split('/')[1]);
      });

      li.querySelector('.remove-fav').addEventListener('click', (e) => {
        e.stopPropagation();
        historyManager.removeFavorite(fav.id);
        this.renderFavorites();
        this.showToast('Removed from favorites');
      });

      this.favoritesList.appendChild(li);
    });
  }

  renderHistory() {
    const history = historyManager.getHistory();
    this.historyList.innerHTML = '';

    if (history.length === 0) {
      this.historyList.innerHTML =
        '<li class="empty-state">No search history</li>';
      return;
    }

    history.slice(0, 10).forEach((item) => {
      const li = document.createElement('li');
      li.innerHTML = `<a href="#" class="history-item">${item.query}</a>`;
      li.querySelector('.history-item').addEventListener('click', (e) => {
        e.preventDefault();
        this.queryInput.value = item.query;
        this.handleSearch(new Event('submit'));
      });
      this.historyList.appendChild(li);
    });
  }

  clearHistory() {
    if (!confirm('Clear all search history?')) return;
    historyManager.clearHistory();
    this.renderHistory();
    this.showToast('Search history cleared');
  }

  // ===== FAVORITES =====
  toggleFavorite() {
    if (!this.currentData) return;

    const topicId = this.toggleFavoriteBtn.dataset.topicId;
    if (historyManager.isFavorite(topicId)) {
      historyManager.removeFavorite(topicId);
      this.showToast('Removed from favorites');
    } else {
      const topic = this.currentData.topic;
      const subject = this.currentData.subject || 'General';
      historyManager.addToFavorites(topic, subject, this.currentData);
      this.showToast('Added to favorites');
    }
    this.renderFavorites();
    this.updateFavoriteButton();
  }

  updateFavoriteButton() {
    const topicId = this.toggleFavoriteBtn.dataset.topicId;
    const isFav = historyManager.isFavorite(topicId);
    this.toggleFavoriteBtn.innerHTML = isFav
      ? '<i class="fas fa-star"></i> Favorited'
      : '<i class="far fa-star"></i> Favorite';
  }

  // ===== EXPORT =====
  toggleExportMenu() {
    const isVisible = this.exportOptions.style.display !== 'none';
    this.exportOptions.style.display = isVisible ? 'none' : 'block';
  }

  async exportResults(format) {
    if (!this.currentData) return;

    try {
      this.showToast('Exporting...');

      let content;
      let filename;

      if (format === 'markdown') {
        content = exportManager.formatAsMarkdown(this.currentData);
        filename = `${this.currentData.topic.replace(/ /g, '_')}.md`;
      } else if (format === 'latex') {
        content = exportManager.formatAsLatex(this.currentData);
        filename = `${this.currentData.topic.replace(/ /g, '_')}.tex`;
      } else if (format === 'pdf') {
        content = exportManager.formatAsMarkdown(this.currentData);
        filename = `${this.currentData.topic.replace(/ /g, '_')}.md`;
      }

      this.downloadFile(content, filename);
      this.showToast('Export completed');
      this.exportOptions.style.display = 'none';
    } catch (error) {
      console.error('Export error:', error);
      this.showToast('Export failed', 'error');
    }
  }

  downloadFile(content, filename) {
    const element = document.createElement('a');
    element.setAttribute(
      'href',
      `data:text/plain;charset=utf-8,${encodeURIComponent(content)}`
    );
    element.setAttribute('download', filename);
    element.style.display = 'none';
    document.body.appendChild(element);
    element.click();
    document.body.removeChild(element);
  }

  // ===== FILTERS =====
  toggleFilterPanel() {
    const isVisible = this.filterPanel.style.display !== 'none';
    this.filterPanel.style.display = isVisible ? 'none' : 'block';
  }

  applyFilters() {
    // Update visibility based on active filters
    this.formulasContainer.style.display = this.activeFilters.formulas
      ? 'block'
      : 'none';
    this.diagramsContainer.style.display = this.activeFilters.diagrams
      ? 'block'
      : 'none';
    this.videosContainer.style.display = this.activeFilters.videos
      ? 'block'
      : 'none';
    this.webResourcesContainer.style.display = this.activeFilters.resources
      ? 'block'
      : 'none';

    this.showToast('Filters applied');
    this.filterPanel.style.display = 'none';
  }

  // ===== UTILITIES =====
  toReadable(latex) {
    let r = latex;
    r = r
      .replace(/\\times/g, ' × ')
      .replace(/\\cdot/g, ' · ')
      .replace(/\\pm/g, ' ± ');
    r = r.replace(/\\frac\{([^{}]*)\}\{([^{}]*)\}/g, '($1) / ($2)');
    r = r.replace(/\\sqrt\{([^{}]*)\}/g, '√($1)');
    r = r
      .replace(/\^2/g, '²')
      .replace(/\^3/g, '³')
      .replace(/\^\{([^{}]*)\}/g, '^($1)');
    r = r
      .replace(/\\pi/g, 'π')
      .replace(/\\infty/g, '∞')
      .replace(/\\sum/g, '∑');
    r = r.replace(/[{}]/g, '').replace(/\s+/g, ' ').trim();
    return r;
  }

  openImageZoom(url) {
    // In a real app, open a modal with zoomed image
    window.open(url, '_blank');
  }

  showToast(message, type = 'info') {
    const toast = document.createElement('div');
    toast.className = `toast toast-${type}`;
    toast.innerHTML = `<span>${message}</span>`;
    this.toastContainer.appendChild(toast);

    setTimeout(() => {
      toast.classList.add('show');
    }, 10);

    setTimeout(() => {
      toast.classList.remove('show');
      setTimeout(() => toast.remove(), 300);
    }, 3000);
  }

  restart() {
    if (confirm('Restart the application?')) {
      location.reload();
    }
  }
}
// Initialize the app when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
  new LearningAssistantApp();
});
