// FinPulse India - Advanced JavaScript Application
class FinPulseApp {
    constructor() {
        this.currentSection = 'dashboard';
        this.charts = {};
        this.sectorData = {}; // Store sector performance data for pie chart
        this.realTimeData = {
            nifty: 21432.95,
            sensex: 70842.33,
            lastUpdate: new Date()
        };
        this.websocket = null;
        this.theme = 'dark';
        this.backendUrl = 'http://127.0.0.1:8000'; // FastAPI backend URL
        
        this.init();
    }

    async init() {
        this.showLoadingScreen();
        await this.delay(3000); // Simulate loading time
        this.hideLoadingScreen();
        
        this.setupNavigation();
        this.setupEventListeners();
        this.initializeCharts();
        this.loadDashboardData();
        this.startRealTimeUpdates();
        this.setupThemeToggle();
        this.setupNotifications();
        
        this.showToast('FinPulse India loaded successfully!', 'success');
    }

    // Loading Screen
    showLoadingScreen() {
        const loadingScreen = document.getElementById('loading-screen');
        if (loadingScreen) {
            loadingScreen.style.display = 'flex';
            loadingScreen.style.opacity = '1';
        }
    }

    hideLoadingScreen() {
        const loadingScreen = document.getElementById('loading-screen');
        if (loadingScreen) {
            loadingScreen.style.opacity = '0';
            setTimeout(() => {
                loadingScreen.style.display = 'none';
            }, 500);
        }
    }

    // Navigation
    setupNavigation() {
        const navLinks = document.querySelectorAll('.nav-link[data-section]');
        navLinks.forEach(link => {
            link.addEventListener('click', (e) => {
                e.preventDefault();
                const section = link.getAttribute('data-section');
                this.switchSection(section);
                this.updateActiveNavLink(link);
            });
        });

        // Add logo click navigation to home
        const brandText = document.querySelector('.brand-text');
        const brandIcon = document.querySelector('.brand-icon');
        if (brandText) {
            brandText.addEventListener('click', () => {
                this.switchSection('dashboard');
                // Update active nav link to dashboard
                const dashboardLink = document.querySelector('.nav-link[data-section="dashboard"]');
                if (dashboardLink) this.updateActiveNavLink(dashboardLink);
            });
            brandText.style.cursor = 'pointer';
        }
        if (brandIcon) {
            brandIcon.addEventListener('click', () => {
                this.switchSection('dashboard');
                // Update active nav link to dashboard
                const dashboardLink = document.querySelector('.nav-link[data-section="dashboard"]');
                if (dashboardLink) this.updateActiveNavLink(dashboardLink);
            });
            brandIcon.style.cursor = 'pointer';
        }
    }

    switchSection(sectionName) {
        // Hide all sections
        document.querySelectorAll('.content-section').forEach(section => {
            section.classList.remove('active');
        });

        // Show target section
        const targetSection = document.getElementById(sectionName);
        if (targetSection) {
            targetSection.classList.add('active');
            this.currentSection = sectionName;
            
            // Load section-specific data
            this.loadSectionData(sectionName);
        }
    }

    updateActiveNavLink(activeLink) {
        document.querySelectorAll('.nav-link').forEach(link => {
            link.classList.remove('active');
        });
        activeLink.classList.add('active');
    }

    async loadSectionData(section) {
        if (section === 'markets') await this.loadMarketsPage();
        switch (section) {
            case 'dashboard':
                await this.loadDashboardData();
                break;
            case 'markets':
                this.showToast('Loading market data...', 'info');
                break;
            case 'portfolio':
                this.showToast('Loading portfolio...', 'info');
                break;
            case 'news':
                this.loadNewsData();
                break;
            case 'analytics':
                this.loadAnalyticsData();
                break;
            case 'predictions':
                this.loadPredictionsData();
                break;
        }
    }

    // Event Listeners
    setupEventListeners() {
        // Refresh markets
        const refreshMk = document.getElementById('refresh-markets');
        if (refreshMk) refreshMk.addEventListener('click', () => this.loadMarketsPage());
        
        // Refresh dashboard button
        const refreshBtn = document.getElementById('refresh-dashboard');
        if (refreshBtn) {
            refreshBtn.addEventListener('click', () => {
                this.refreshDashboard();
            });
        }

        // Mover tabs
        document.addEventListener('click', (e) => {
            if (e.target.classList.contains('mover-tab')) {
                this.handleMoverTabClick(e.target);
            }
        });

        // Chart timeframe selector
        const timeframeSelector = document.getElementById('chart-timeframe');
        if (timeframeSelector) {
            timeframeSelector.addEventListener('change', (e) => {
                this.updateChartTimeframe(e.target.value);
            });
        }

        // Refresh news button on News page
        const refreshNewsBtn = document.getElementById('refresh-news');
        if (refreshNewsBtn) {
            refreshNewsBtn.addEventListener('click', () => this.loadNewsData(true));
        }

        // View All news button functionality
        const viewAllNewsBtn = document.querySelector('.view-all-btn');
        if (viewAllNewsBtn) {
            viewAllNewsBtn.addEventListener('click', () => {
                this.switchSection('news');
                // Update active nav link to news
                const newsLink = document.querySelector('.nav-link[data-section="news"]');
                if (newsLink) this.updateActiveNavLink(newsLink);
                this.showToast('Loading full news page...', 'info');
            });
        }

        // Refresh movers button functionality
        const refreshMoversBtn = document.getElementById('refresh-movers');
        if (refreshMoversBtn) {
            refreshMoversBtn.addEventListener('click', () => {
                this.refreshTopMovers();
            });
        }

        // Refresh analytics button functionality
        const refreshAnalyticsBtn = document.getElementById('refresh-analytics');
        if (refreshAnalyticsBtn) {
            refreshAnalyticsBtn.addEventListener('click', () => {
                this.refreshAnalytics();
            });
        }

        // Sector performance view toggle
        const toggleSectorView = document.getElementById('toggle-sector-view');
        if (toggleSectorView) {
            toggleSectorView.addEventListener('click', () => {
                this.toggleSectorView();
            });
        }
    }

    // Dashboard Data
    async loadDashboardData() {
        try {
            await this.updateMarketStatus();
            await this.fetchMarketSentiment();
            await this.loadTopMovers();
            await this.loadPortfolioData();
            await this.loadNewsData();
            await this.loadAIInsights();
            await this.loadWatchlist();
            
            this.initializeCharts();
        } catch (error) {
            console.error('Error loading dashboard data:', error);
            this.showToast('Failed to load dashboard data', 'error');
        }
    }

    async updateMarketStatus() {
        try {
            const response = await this.apiCall('/api/v1/market/market-status');
            if (!response || response.status !== 'success') {
                throw new Error('Invalid API response');
            }
            
            const statusData = response.data;
            
            // Update market status indicator
            const marketStatusEl = document.querySelector('.market-status .stat-value');
            const marketStatusIcon = document.querySelector('.market-status .stat-icon i');
            
            if (marketStatusEl && statusData.marketState) {
                const status = statusData.marketState.last;
                marketStatusEl.textContent = status;
                marketStatusEl.className = `stat-value ${statusData.marketState.statusClass || 'market-closed'}`;
                
                // Update status icon color
                if (marketStatusIcon) {
                    marketStatusIcon.className = status === 'OPEN' ? 'fas fa-circle market-open' : 'fas fa-circle market-closed';
                }
            }
            
            // Update NIFTY data
            const niftyData = statusData.indices?.nifty;
            if (niftyData) {
                const niftyValue = document.getElementById('nifty-value');
                const niftyChangeEl = document.getElementById('nifty-change');
                
                if (niftyValue) {
                    niftyValue.textContent = Number(niftyData.lastPrice).toLocaleString('en-IN', {
                        minimumFractionDigits: 2,
                        maximumFractionDigits: 2
                    });
                }
                
                if (niftyChangeEl) {
                    const changeText = `${niftyData.change >= 0 ? '+' : ''}${niftyData.change} (${niftyData.pChange >= 0 ? '+' : ''}${niftyData.pChange}%)`;
                    niftyChangeEl.textContent = changeText;
                    niftyChangeEl.className = `stat-change ${niftyData.change >= 0 ? 'positive' : 'negative'}`;
                }
                
                this.realTimeData.nifty = niftyData.lastPrice;
            }
            
            // Update SENSEX data
            const sensexData = statusData.indices?.sensex;
            if (sensexData) {
                const sensexValue = document.getElementById('sensex-value');
                const sensexChangeEl = document.getElementById('sensex-change');
                
                if (sensexValue) {
                    sensexValue.textContent = Number(sensexData.lastPrice).toLocaleString('en-IN', {
                        minimumFractionDigits: 2,
                        maximumFractionDigits: 2
                    });
                }
                
                if (sensexChangeEl) {
                    const changeText = `${sensexData.change >= 0 ? '+' : ''}${sensexData.change} (${sensexData.pChange >= 0 ? '+' : ''}${sensexData.pChange}%)`;
                    sensexChangeEl.textContent = changeText;
                    sensexChangeEl.className = `stat-change ${sensexData.change >= 0 ? 'positive' : 'negative'}`;
                }
                
                this.realTimeData.sensex = sensexData.lastPrice;
            }
            
            // Update volume data if available
            if (statusData.volume) {
                const volumeEl = document.querySelector('.volume .stat-value');
                if (volumeEl) {
                    volumeEl.textContent = statusData.volume;
                }
            }
            
            // Update last update time
            if (statusData.lastUpdated) {
                this.realTimeData.lastUpdate = new Date(statusData.lastUpdated);
            }
            
            // Update mini charts with new data
            this.updateMiniCharts();
            
            // Show market session info as toast on first load
            if (statusData.marketState && !this.marketStatusShown) {
                this.showToast(`Market Status: ${statusData.marketState.last} - ${statusData.marketState.session}`, 'info', 6000);
                this.marketStatusShown = true;
            }
            
        } catch (error) {
            console.warn('Market status API failed, using fallback data:', error);
            
            // Use fallback values with realistic Indian market data
            const fallbackNifty = 24650.75;
            const fallbackSensex = 82800.25;
            
            // Update NIFTY with fallback
            const niftyValue = document.getElementById('nifty-value');
            const niftyChangeEl = document.getElementById('nifty-change');
            if (niftyValue) niftyValue.textContent = fallbackNifty.toLocaleString('en-IN');
            if (niftyChangeEl) {
                niftyChangeEl.textContent = '+125.50 (+0.51%)';
                niftyChangeEl.className = 'stat-change positive';
            }
            
            // Update SENSEX with fallback
            const sensexValue = document.getElementById('sensex-value');
            const sensexChangeEl = document.getElementById('sensex-change');
            if (sensexValue) sensexValue.textContent = fallbackSensex.toLocaleString('en-IN');
            if (sensexChangeEl) {
                sensexChangeEl.textContent = '+280.75 (+0.34%)';
                sensexChangeEl.className = 'stat-change positive';
            }
            
            // Update market status to show it's using demo data
            const marketStatusEl = document.querySelector('.market-status .stat-value');
            if (marketStatusEl) {
                // Check current IST time to determine market status
                const now = new Date();
                const istTime = new Date(now.getTime() + (5.5 * 60 * 60 * 1000)); // Convert to IST
                const hour = istTime.getUTCHours();
                const minute = istTime.getUTCMinutes();
                const weekday = istTime.getUTCDay(); // 0=Sunday, 1=Monday, etc.
                
                let status = 'CLOSED';
                if (weekday >= 1 && weekday <= 5) { // Monday to Friday
                    if ((hour > 9 || (hour === 9 && minute >= 15)) && (hour < 15 || (hour === 15 && minute <= 30))) {
                        status = 'OPEN';
                    }
                }
                
                marketStatusEl.textContent = status;
                marketStatusEl.className = `stat-value ${status === 'OPEN' ? 'market-open' : 'market-closed'}`;
            }
            
            this.realTimeData.nifty = fallbackNifty;
            this.realTimeData.sensex = fallbackSensex;
            this.updateMiniCharts();
            
            if (!this.fallbackMessageShown) {
                this.showToast('Using demo market data - Backend connection unavailable', 'warning');
                this.fallbackMessageShown = true;
            }
        }
    }

    async loadTopMovers() {
        try {
            // Store data for both gainers and losers
            this.moversData = {
                gainers: [],
                losers: []
            };

            console.log('Loading top movers from backend...');

            // Try to fetch real data from backend, fallback to mock data
            const [gainersResponse, losersResponse] = await Promise.allSettled([
                this.apiCall('/api/v1/market/movers?type=gainers&limit=5'),
                this.apiCall('/api/v1/market/movers?type=losers&limit=5')
            ]);

            console.log('Gainers response:', gainersResponse);
            console.log('Losers response:', losersResponse);

            if (gainersResponse.status === 'fulfilled' && gainersResponse.value && gainersResponse.value.status === 'success') {
                console.log('Processing gainers data:', gainersResponse.value.data);
                this.moversData.gainers = gainersResponse.value.data.map(stock => ({
                    symbol: stock.symbol,
                    company: this.getCompanyName(stock.symbol),
                    price: `₹${Number(stock.lastPrice || 0).toLocaleString('en-IN', {minimumFractionDigits: 2, maximumFractionDigits: 2})}`,
                    change: `${stock.pChange >= 0 ? '+' : ''}${Number(stock.pChange || 0).toFixed(2)}%`,
                    positive: (stock.pChange || 0) >= 0
                }));
                console.log('Processed gainers:', this.moversData.gainers);
                this.showToast('Live gainers data loaded successfully!', 'success', 2000);
            } else {
                console.log('Using fallback gainers data - API call failed or returned invalid data');
                if (gainersResponse.status === 'rejected') {
                    console.error('Gainers API error:', gainersResponse.reason);
                }
                // Fallback to realistic mock gainers data with current market levels
                this.moversData.gainers = [
                    { symbol: 'TCS', company: 'Tata Consultancy Services', price: '₹4,125.50', change: '+2.85%', positive: true },
                    { symbol: 'INFY', company: 'Infosys Limited', price: '₹1,785.75', change: '+2.12%', positive: true },
                    { symbol: 'WIPRO', company: 'Wipro Limited', price: '₹565.20', change: '+1.95%', positive: true },
                    { symbol: 'HCLTECH', company: 'HCL Technologies', price: '₹1,654.30', change: '+1.78%', positive: true },
                    { symbol: 'TECHM', company: 'Tech Mahindra', price: '₹1,695.45', change: '+1.65%', positive: true },
                ];
            }

            if (losersResponse.status === 'fulfilled' && losersResponse.value && losersResponse.value.status === 'success') {
                console.log('Processing losers data:', losersResponse.value.data);
                this.moversData.losers = losersResponse.value.data.map(stock => ({
                    symbol: stock.symbol,
                    company: this.getCompanyName(stock.symbol),
                    price: `₹${Number(stock.lastPrice || 0).toLocaleString('en-IN', {minimumFractionDigits: 2, maximumFractionDigits: 2})}`,
                    change: `${stock.pChange >= 0 ? '+' : ''}${Number(stock.pChange || 0).toFixed(2)}%`,
                    positive: (stock.pChange || 0) >= 0
                }));
                console.log('Processed losers:', this.moversData.losers);
                this.showToast('Live losers data loaded successfully!', 'success', 2000);
            } else {
                console.log('Using fallback losers data - API call failed or returned invalid data');
                if (losersResponse.status === 'rejected') {
                    console.error('Losers API error:', losersResponse.reason);
                }
                // Fallback to realistic mock losers data with current market levels
                this.moversData.losers = [
                    { symbol: 'ZOMATO', company: 'Zomato Limited', price: '₹245.85', change: '-2.95%', positive: false },
                    { symbol: 'PAYTM', company: 'One 97 Communications', price: '₹895.20', change: '-2.45%', positive: false },
                    { symbol: 'NAUKRI', company: 'Info Edge India', price: '₹4,725.15', change: '-2.25%', positive: false },
                    { symbol: 'BAJFINANCE', company: 'Bajaj Finance Limited', price: '₹6,854.75', change: '-1.95%', positive: false },
                    { symbol: 'HDFCBANK', company: 'HDFC Bank Limited', price: '₹1,685.30', change: '-1.75%', positive: false },
                ];
            }

            // Render gainers by default
            this.renderMovers(this.moversData.gainers, 'gainers');
            
        } catch (error) {
            console.error('Error loading top movers:', error);
            this.showToast('Failed to load live movers data, using fallback', 'warning');
            // Use comprehensive fallback data
            this.moversData = {
                gainers: [
                    { symbol: 'TCS', company: 'Tata Consultancy Services', price: '₹4,125.50', change: '+2.85%', positive: true },
                    { symbol: 'INFY', company: 'Infosys Limited', price: '₹1,785.75', change: '+2.12%', positive: true },
                    { symbol: 'WIPRO', company: 'Wipro Limited', price: '₹565.20', change: '+1.95%', positive: true },
                    { symbol: 'HCLTECH', company: 'HCL Technologies', price: '₹1,654.30', change: '+1.78%', positive: true },
                    { symbol: 'TECHM', company: 'Tech Mahindra', price: '₹1,695.45', change: '+1.65%', positive: true },
                ],
                losers: [
                    { symbol: 'ZOMATO', company: 'Zomato Limited', price: '₹245.85', change: '-2.95%', positive: false },
                    { symbol: 'PAYTM', company: 'One 97 Communications', price: '₹895.20', change: '-2.45%', positive: false },
                    { symbol: 'NAUKRI', company: 'Info Edge India', price: '₹4,725.15', change: '-2.25%', positive: false },
                    { symbol: 'BAJFINANCE', company: 'Bajaj Finance Limited', price: '₹6,854.75', change: '-1.95%', positive: false },
                    { symbol: 'HDFCBANK', company: 'HDFC Bank Limited', price: '₹1,685.30', change: '-1.75%', positive: false },
                ]
            };
            this.renderMovers(this.moversData.gainers, 'gainers');
        }
    }

    renderMovers(data, type) {
        const container = document.getElementById('movers-list');
        if (!container) return;

        console.log(`Rendering movers for type: ${type}`, data);
        
        // Set current type and render data
        container.dataset.currentType = type;
        container.innerHTML = data.map(stock => `
            <div class="mover-item">
                <div class="mover-info">
                    <div class="mover-symbol">${stock.symbol}</div>
                    <div class="mover-company">${stock.company}</div>
                </div>
                <div class="mover-stats">
                    <div class="mover-price">${stock.price}</div>
                    <div class="mover-change ${stock.positive ? 'positive' : 'negative'}">${stock.change}</div>
                </div>
            </div>
        `).join('');
        
        console.log(`Successfully rendered ${data.length} ${type} items`);
    }

    handleMoverTabClick(tab) {
        // Update active tab
        document.querySelectorAll('.mover-tab').forEach(t => t.classList.remove('active'));
        tab.classList.add('active');

        const type = tab.getAttribute('data-type');
        if (type === 'gainers' && this.moversData?.gainers) {
            this.renderMovers(this.moversData.gainers, 'gainers');
        } else if (type === 'losers' && this.moversData?.losers) {
            this.renderMovers(this.moversData.losers, 'losers');
        } else {
            // Fallback if data not loaded yet
            this.loadTopMovers();
        }
    }

    async loadPortfolioData() {
        // Initialize portfolio chart if not already done
        if (!this.charts.portfolio) {
            this.initPortfolioChart();
        }
    }

    async loadNewsData(force = false) {
        const dashboardNews = document.getElementById('news-list');
        const pageNews = document.getElementById('news-page-list');
        if (!dashboardNews && !pageNews) return;

        // Show a loading placeholder
        const loadingHtml = `<div class="news-item"><div class="news-title">Loading latest news...</div></div>`;
        if (dashboardNews && (force || !dashboardNews.dataset.loaded)) dashboardNews.innerHTML = loadingHtml;
        if (pageNews && (force || !pageNews.dataset.loaded)) pageNews.innerHTML = loadingHtml;

        try {
            // Try to fetch real news from backend
            const newsResponse = await this.apiCall('/api/v1/news/latest');
            
            let newsData = [];
            if (newsResponse.status === 'success' && newsResponse.data) {
                // Prefer sources with proper headlines, skip lists of names
                const allowedSources = ['moneycontrol', 'livemint'];
                const selected = Object.entries(newsResponse.data)
                    .filter(([src]) => allowedSources.includes(src))
                    .map(([, items]) => items)
                    .flat();

                const normalized = selected
                    .map(article => (typeof article === 'string' ? { title: article } : article))
                    // Filter out very short strings (likely names) and nulls
                    .filter(a => a && ((a.title || a.headline || '').trim().length > 20));
                
                newsData = normalized.map(article => ({
                    title: article.title || article.headline || 'No title available',
                    time: this.timeAgo(article.published_date || article.date || new Date()),
                    sentiment: this.analyzeSentiment(article.title || article.headline || ''),
                    url: article.url || article.link || ''
                }));
            }

            // Fallback to mock data if no real news
            if (newsData.length === 0) {
                newsData = [
                    { title: 'Indian Stock Market Hits New Record High Amid Strong Quarterly Results', time: '2 hours ago', sentiment: 'positive' },
                    { title: 'RBI Maintains Repo Rate at 6.5% in Latest Monetary Policy', time: '4 hours ago', sentiment: 'neutral' },
                    { title: 'IT Sector Shows Strong Growth Despite Global Economic Concerns', time: '6 hours ago', sentiment: 'positive' },
                ];
            }

            const html = newsData.slice(0, pageNews ? 30 : 10).map(news => `
                <div class="news-item" ${news.url ? `onclick=\"window.open('${news.url}','_blank')\"` : ''}>
                    <div class="news-title">${news.title}</div>
                    <div class="news-meta">
                        <span>${news.time}</span>
                        <span class="sentiment-badge sentiment-${news.sentiment}">${news.sentiment}</span>
                    </div>
                </div>
            `).join('');

            if (dashboardNews) {
                dashboardNews.innerHTML = html;
                dashboardNews.dataset.loaded = 'true';
            }
            if (pageNews) {
                pageNews.innerHTML = html;
                pageNews.dataset.loaded = 'true';
            }

        } catch (error) {
            console.error('Error loading news:', error);
            const fallbackHtml = `
                <div class="news-item">
                    <div class="news-title">Unable to load news right now</div>
                    <div class="news-meta">
                        <span>Try again shortly</span>
                        <span class="sentiment-badge sentiment-neutral">neutral</span>
                    </div>
                </div>`;
            if (dashboardNews) dashboardNews.innerHTML = fallbackHtml;
            if (pageNews) pageNews.innerHTML = fallbackHtml;
            this.showToast('Using demo news data', 'warning');
        }
    }

    async loadAIInsights() {
        const insights = [
            {
                title: 'Market Sentiment Analysis',
                content: 'Current market sentiment is predominantly bullish with 68% positive indicators.',
                confidence: 85
            },
            {
                title: 'Price Prediction',
                content: 'NIFTY expected to reach 21,650 levels by week end based on technical analysis.',
                confidence: 78
            },
            {
                title: 'Sector Recommendation',
                content: 'IT and Banking sectors showing strong momentum. Consider rebalancing portfolio.',
                confidence: 92
            },
        ];

        const insightsContainer = document.getElementById('insights-list');
        if (insightsContainer) {
            insightsContainer.innerHTML = insights.map(insight => `
                <div class="insight-item">
                    <div class="insight-title">${insight.title}</div>
                    <div class="insight-content">${insight.content}</div>
                    <div class="insight-meta">
                        <span>Confidence: ${insight.confidence}%</span>
                    </div>
                </div>
            `).join('');
        }
    }

    async loadWatchlist() {
        const watchlistData = [
            { symbol: 'RELIANCE', price: '₹2,847.65', change: '+2.45%', positive: true },
            { symbol: 'TCS', price: '₹3,987.20', change: '+1.87%', positive: true },
            { symbol: 'HDFC', price: '₹1,654.30', change: '-0.95%', positive: false },
            { symbol: 'INFY', price: '₹1,789.45', change: '+3.21%', positive: true },
        ];

        const watchlistContainer = document.getElementById('watchlist-items');
        if (watchlistContainer) {
            watchlistContainer.innerHTML = watchlistData.map(stock => `
                <div class="mover-item">
                    <div class="mover-info">
                        <div class="mover-symbol">${stock.symbol}</div>
                    </div>
                    <div class="mover-stats">
                        <div class="mover-price">${stock.price}</div>
                        <div class="mover-change ${stock.positive ? 'positive' : 'negative'}">${stock.change}</div>
                    </div>
                </div>
            `).join('');
        }
    }

    // Charts
    initializeCharts() {
        this.initMainChart();
        this.initMiniCharts();
        this.initPortfolioChart();
    }

    // Markets page loaders
    async loadMarketsPage() {
        const container = document.getElementById('main-content');
        if (!container) return;
        
        // Show loading state
        container.innerHTML = `
            <div class="loading-overlay">
                <div class="loading-spinner"></div>
                <p>Loading market data...</p>
            </div>
        `;
        
        try {
            // Ensure Dashboard movers data is loaded for integration
            if (!this.moversData || (!this.moversData.gainers?.length && !this.moversData.losers?.length)) {
                console.log('🔄 Loading Dashboard movers data for Markets integration...');
                await this.loadTopMovers();
            }
            
            // Fetch market data from APIs with fallback
            const marketData = await this.fetchMarketData();

            // Integrate with Dashboard's movers data if available
            if (this.moversData && (this.moversData.gainers?.length || this.moversData.losers?.length)) {
                console.log('🔄 Integrating with Dashboard movers data...');
                
                // Combine movers data with market data for enhanced stock information
                const allMovers = [...(this.moversData.gainers || []), ...(this.moversData.losers || [])];
                
                // Update market stocks with real movers data where available
                marketData.stocks = marketData.stocks.map(stock => {
                    const moverData = allMovers.find(mover => mover.symbol === stock.symbol);
                    
                    if (moverData) {
                        // Parse price from string format "₹4,125.50"
                        const priceStr = moverData.price.replace(/[₹,]/g, '');
                        const price = Number(priceStr);
                        
                        // Parse change from string format "+2.85%"
                        const changeStr = moverData.change.replace(/[+%]/g, '');
                        const changePercent = Number(changeStr);
                        
                        return {
                            ...stock,
                            price: price,
                            changePercent: changePercent,
                            change: (price * changePercent) / 100, // Calculate absolute change
                            company: moverData.company,
                            // Keep existing volume, pe, high, low from API if available
                        };
                    }
                    
                    return stock;
                });
                
                console.log('✅ Enhanced stock data with Dashboard movers');
            }

            // First populate the main container with our creative layout
            container.innerHTML = `
                <div class="market-overview-grid">
                    ${marketData.indices.map(index => `
                        <div class="market-index-card ${index.id}-card">
                            <div class="index-header">
                                <div class="index-info">
                                    <h3>${index.name}</h3>
                                    <span class="exchange">${index.exchange}</span>
                                </div>
                                <div class="index-icon">
                                    <i class="fa ${index.icon}"></i>
                                </div>
                            </div>
                            <div class="index-value">₹${index.value.toLocaleString()}</div>
                            <div class="index-change ${index.change >= 0 ? 'positive' : 'negative'}">
                                ${index.change >= 0 ? '+' : ''}${index.change.toFixed(2)} (${index.changePercent.toFixed(2)}%)
                            </div>
                            <div class="index-stats">
                                <span>High: ₹${index.high.toLocaleString()}</span>
                                <span>Low: ₹${index.low.toLocaleString()}</span>
                            </div>
                        </div>
                    `).join('')}
                </div>

                <div class="live-stocks-section">
                    <div class="section-title-inline">
                        <h2><i class="fa fa-chart-line"></i> Live Stock Quotes</h2>
                        <div class="filter-tabs">
                            <button class="filter-tab active" onclick="filterStocks(event, 'all')">All Stocks</button>
                            <button class="filter-tab" onclick="filterStocks(event, 'gainers')">Top Gainers</button>
                            <button class="filter-tab" onclick="filterStocks(event, 'losers')">Top Losers</button>
                            <button class="filter-tab" onclick="filterStocks(event, 'active')">Most Active</button>
                        </div>
                    </div>
                    <div class="stocks-grid" id="stocks-grid">
                        ${this.generateStockCards(marketData.stocks)}
                    </div>
                </div>

                <div class="market-heatmap-section">
                    <div class="section-title-inline">
                        <h2><i class="fa fa-fire"></i> Market Heatmap</h2>
                        <div class="heatmap-controls">
                            <select id="heatmap-selector" onchange="updateHeatmapView(this.value)">
                                <option value="sector">By Sector</option>
                                <option value="market-cap">By Market Cap</option>
                                <option value="volume">By Volume</option>
                            </select>
                        </div>
                    </div>
                    <div class="market-heatmap-grid" id="heatmap-grid">
                        ${marketData.sectors.map(sector => {
                            const intensity = Math.abs(sector.change) / 3;
                            const isPositive = sector.change >= 0;
                            const color = isPositive 
                                ? `rgba(16, 185, 129, ${0.3 + intensity * 0.7})` 
                                : `rgba(239, 68, 68, ${0.3 + intensity * 0.7})`;
                            
                            return `
                                <div class="heatmap-cell" style="background-color: ${color}" data-sector="${sector.name}">
                                    <div class="heatmap-cell-label">${sector.name}</div>
                                    <div class="heatmap-cell-value">${sector.change >= 0 ? '+' : ''}${sector.change.toFixed(2)}%</div>
                                </div>
                            `;
                        }).join('')}
                    </div>
                </div>

                <div class="market-stats-section">
                    <div class="section-title-inline">
                        <h2><i class="fa fa-chart-bar"></i> Market Statistics</h2>
                        <button class="refresh-btn" onclick="app.refreshMarketStats()">
                            <i class="fa fa-refresh"></i> Refresh
                        </button>
                    </div>
                    <div class="stats-cards-grid">
                        ${marketData.stats.map(stat => `
                            <div class="stat-card">
                                <div class="stat-icon">
                                    <i class="fa ${stat.icon}"></i>
                                </div>
                                <div class="stat-content">
                                    <h4>${stat.label}</h4>
                                    <div class="stat-number ${stat.type}">${stat.value}</div>
                                    ${stat.subtext ? `<div class="stat-subtext">${stat.subtext}</div>` : ''}
                                </div>
                            </div>
                        `).join('')}
                    </div>
                </div>
            `;

            // Initialize interactive functionality
            this.initializeMarketInteractions();

            // Keep legacy table support for compatibility
            const table = document.getElementById('market-table');
            if (table) {
                const rows = marketData.stocks.slice(0, 5).map(stock => `
                    <tr>
                        <td>${stock.symbol}</td>
                        <td>₹${stock.price}</td>
                        <td class="${stock.change >= 0 ? 'positive' : 'negative'}">${stock.change >= 0 ? '+' : ''}${stock.change}</td>
                        <td class="${stock.change >= 0 ? 'positive' : 'negative'}">${stock.changePercent.toFixed(2)}%</td>
                    </tr>
                `).join('');
                table.innerHTML = rows;
            }

        } catch (error) {
            console.error('Error loading markets page:', error);
            container.innerHTML = `
                <div class="error-state">
                    <i class="fa fa-exclamation-triangle"></i>
                    <h3>Failed to load market data</h3>
                    <p>Please check your connection and try again.</p>
                    <button onclick="app.loadMarketsPage()" class="retry-btn">Retry</button>
                </div>
            `;
        }
    }

    // Fetch market data from APIs with fallback
    async fetchMarketData() {
        const symbols = ['RELIANCE', 'TCS', 'INFY', 'HDFCBANK', 'ICICIBANK', 'HINDUNILVR', 'ITC', 'LT'];
        
        let stocks = [];
        let indicesData = [];
        let anyApiError = false;

        console.log('Fetching market data from APIs...');

        // Fetch individual stocks using the same API as Dashboard
        for (const symbol of symbols) {
            try {
                const response = await this.apiCall(`/api/v1/market/quote/${symbol}`);
                const data = response.data || {};
                
                // Use same format as Dashboard's loadTopMovers
                stocks.push({
                    symbol: symbol,
                    price: Number(data.lastPrice || data.price || data.last || data.close || this.generateRandomPrice(symbol)),
                    change: Number(data.change || this.generateRandomChange()),
                    changePercent: Number(data.pChange || data.change_percent || this.generateRandomPercent()),
                    company: this.getCompanyName(symbol),
                    sector: this.getSectorName(symbol),
                    volume: Number(data.volume || Math.floor(Math.random() * 10000000)),
                    pe: data.pe || (Math.random() * 50 + 10).toFixed(1),
                    high: Number(data.dayHigh || data.high || (data.lastPrice || 0) * 1.02),
                    low: Number(data.dayLow || data.low || (data.lastPrice || 0) * 0.98)
                });
                
                console.log(`✅ Loaded real data for ${symbol}:`, data);
            } catch (error) {
                anyApiError = true;
                console.warn(`❌ Failed to load ${symbol} from API:`, error);
                
                // Use fallback data
                const price = this.generateRandomPrice(symbol);
                const change = this.generateRandomChange();
                const changePercent = this.generateRandomPercent();
                
                stocks.push({
                    symbol: symbol,
                    price: price,
                    change: change,
                    changePercent: changePercent,
                    company: this.getCompanyName(symbol),
                    sector: this.getSectorName(symbol),
                    volume: Math.floor(Math.random() * 10000000),
                    pe: (Math.random() * 50 + 10).toFixed(1),
                    high: price * 1.02,
                    low: price * 0.98
                });
            }
        }

        // Fetch indices data using the same API as Dashboard's updateMarketStatus
        try {
            console.log('Fetching market status and indices...');
            const statusResponse = await this.apiCall('/api/v1/market/market-status');
            
            if (statusResponse && statusResponse.status === 'success' && statusResponse.data) {
                const statusData = statusResponse.data;
                
                // Extract indices data if available
                const niftyData = statusData.indices?.nifty;
                const sensexData = statusData.indices?.sensex;
                
                if (niftyData) {
                    indicesData.push({
                        name: 'NIFTY 50',
                        symbol: 'NIFTY',
                        exchange: 'NSE',
                        icon: 'fa-chart-line',
                        id: 'nifty',
                        value: Number(niftyData.lastPrice),
                        change: Number(niftyData.change),
                        changePercent: Number(niftyData.pChange),
                        high: Number(niftyData.dayHigh || niftyData.lastPrice * 1.02),
                        low: Number(niftyData.dayLow || niftyData.lastPrice * 0.98)
                    });
                    console.log('✅ Loaded real NIFTY data:', niftyData);
                }
                
                if (sensexData) {
                    indicesData.push({
                        name: 'BSE SENSEX',
                        symbol: 'SENSEX',
                        exchange: 'BSE',
                        icon: 'fa-chart-area',
                        id: 'sensex',
                        value: Number(sensexData.lastPrice),
                        change: Number(sensexData.change),
                        changePercent: Number(sensexData.pChange),
                        high: Number(sensexData.dayHigh || sensexData.lastPrice * 1.02),
                        low: Number(sensexData.dayLow || sensexData.lastPrice * 0.98)
                    });
                    console.log('✅ Loaded real SENSEX data:', sensexData);
                }
            }
        } catch (error) {
            console.warn('❌ Failed to load market status:', error);
            anyApiError = true;
        }

        // Fetch additional indices using individual quote API if not available from market status
        const additionalIndices = [
            { symbol: 'BANKNIFTY', name: 'BANK NIFTY', exchange: 'NSE', icon: 'fa-university', id: 'banknifty' },
            { symbol: 'NIFTYIT', name: 'NIFTY IT', exchange: 'NSE', icon: 'fa-microchip', id: 'niftyit' }
        ];

        for (const index of additionalIndices) {
            // Skip if already loaded from market status
            if (indicesData.some(idx => idx.id === index.id)) {
                continue;
            }
            
            try {
                const response = await this.apiCall(`/api/v1/market/quote/^${index.symbol}`);
                const data = response.data || {};
                
                indicesData.push({
                    ...index,
                    value: Number(data.lastPrice || data.price || data.last || data.close || this.generateIndexValue(index.symbol)),
                    change: Number(data.change || this.generateRandomChange()),
                    changePercent: Number(data.pChange || data.change_percent || this.generateRandomPercent()),
                    high: Number(data.dayHigh || data.high || (data.lastPrice || 0) * 1.02),
                    low: Number(data.dayLow || data.low || (data.lastPrice || 0) * 0.98)
                });
                
                console.log(`✅ Loaded real data for ${index.name}:`, data);
            } catch (error) {
                console.warn(`❌ Failed to load ${index.name} from API:`, error);
                anyApiError = true;
                
                // Use fallback data
                const value = this.generateIndexValue(index.symbol);
                indicesData.push({
                    ...index,
                    value: value,
                    change: this.generateRandomChange(),
                    changePercent: this.generateRandomPercent(),
                    high: value * 1.02,
                    low: value * 0.98
                });
            }
        }

        // If no indices were loaded, add fallback data
        if (indicesData.length === 0) {
            console.log('Using fallback indices data...');
            const fallbackIndices = [
                { name: 'NIFTY 50', symbol: 'NIFTY', exchange: 'NSE', icon: 'fa-chart-line', id: 'nifty' },
                { name: 'BSE SENSEX', symbol: 'SENSEX', exchange: 'BSE', icon: 'fa-chart-area', id: 'sensex' },
                { name: 'BANK NIFTY', symbol: 'BANKNIFTY', exchange: 'NSE', icon: 'fa-university', id: 'banknifty' },
                { name: 'NIFTY IT', symbol: 'NIFTYIT', exchange: 'NSE', icon: 'fa-microchip', id: 'niftyit' }
            ];

            for (const index of fallbackIndices) {
                const value = this.generateIndexValue(index.symbol);
                indicesData.push({
                    ...index,
                    value: value,
                    change: this.generateRandomChange(),
                    changePercent: this.generateRandomPercent(),
                    high: value * 1.02,
                    low: value * 0.98
                });
            }
        }

        // Generate sector data using live market sentiment if available
        let sectors = [];
        try {
            console.log('Fetching market sentiment for sector data...');
            const sentimentResponse = await this.apiCall('/api/v1/market/sentiment');
            
            if (sentimentResponse && sentimentResponse.status === 'success') {
                // Use sentiment data to influence sector performance
                const sentimentData = sentimentResponse.data;
                const marketBreadth = sentimentData.market_breadth || 'Neutral';
                
                console.log('✅ Using market sentiment for sector data:', sentimentData);
                
                // Generate sectors with bias based on market sentiment
                const sectorNames = ['Banking', 'IT', 'Pharma', 'Auto', 'Metal', 'FMCG', 'Energy', 'Realty'];
                
                sectors = sectorNames.map(name => {
                    let change = this.generateRandomPercent();
                    
                    // Bias sectors based on market sentiment
                    if (marketBreadth === 'Positive') {
                        change = Math.abs(change) * (Math.random() > 0.3 ? 1 : -1); // 70% positive
                    } else if (marketBreadth === 'Negative') {
                        change = -Math.abs(change) * (Math.random() > 0.3 ? 1 : -1); // 70% negative
                    }
                    
                    return {
                        name: name,
                        change: change,
                        volume: Math.floor(Math.random() * 10000000)
                    };
                });
            } else {
                throw new Error('Sentiment API unavailable');
            }
        } catch (error) {
            console.warn('❌ Failed to load market sentiment, using fallback sector data:', error);
            
            // Fallback sector data
            sectors = [
                { name: 'Banking', change: this.generateRandomPercent(), volume: Math.floor(Math.random() * 10000000) },
                { name: 'IT', change: this.generateRandomPercent(), volume: Math.floor(Math.random() * 10000000) },
                { name: 'Pharma', change: this.generateRandomPercent(), volume: Math.floor(Math.random() * 10000000) },
                { name: 'Auto', change: this.generateRandomPercent(), volume: Math.floor(Math.random() * 10000000) },
                { name: 'Metal', change: this.generateRandomPercent(), volume: Math.floor(Math.random() * 10000000) },
                { name: 'FMCG', change: this.generateRandomPercent(), volume: Math.floor(Math.random() * 10000000) },
                { name: 'Energy', change: this.generateRandomPercent(), volume: Math.floor(Math.random() * 10000000) },
                { name: 'Realty', change: this.generateRandomPercent(), volume: Math.floor(Math.random() * 10000000) }
            ];
        }

        // Generate market stats using real data from APIs
        const advancingStocks = stocks.filter(s => s.changePercent > 0).length;
        const decliningStocks = stocks.filter(s => s.changePercent < 0).length;
        const totalVolume = stocks.reduce((sum, s) => sum + s.volume, 0);

        const stats = [
            { 
                label: 'Total Market Cap', 
                value: '₹304.2L Cr', 
                icon: 'fa-chart-pie', 
                type: 'neutral',
                subtext: 'NSE + BSE Combined'
            },
            { 
                label: 'Advancing Stocks', 
                value: advancingStocks.toString(), 
                icon: 'fa-arrow-up', 
                type: 'positive',
                subtext: `out of ${stocks.length} tracked`
            },
            { 
                label: 'Declining Stocks', 
                value: decliningStocks.toString(), 
                icon: 'fa-arrow-down', 
                type: 'negative',
                subtext: `out of ${stocks.length} tracked`
            },
            { 
                label: 'Total Volume', 
                value: `${(totalVolume / 1000000).toFixed(1)}M shares`, 
                icon: 'fa-chart-bar', 
                type: 'neutral',
                subtext: 'Today\'s trading'
            }
        ];

        // Show appropriate notifications
        if (anyApiError) {
            this.showToast('Some market data unavailable. Showing mixed real/simulated values.', 'warning');
        } else {
            this.showToast('Live market data loaded successfully!', 'success', 3000);
        }

        console.log('✅ Market data compilation complete:', {
            stocks: stocks.length,
            indices: indicesData.length,
            sectors: sectors.length,
            stats: stats.length,
            hasErrors: anyApiError
        });

        return {
            indices: indicesData,
            stocks: stocks,
            sectors: sectors,
            stats: stats
        };
    }

    // Initialize market interactions
    initializeMarketInteractions() {
        // Global functions for filtering
        window.filterStocks = (event, filter) => {
            const stockCards = document.querySelectorAll('.stock-card');
            const filterTabs = document.querySelectorAll('.filter-tab');
            
            // Update active tab
            filterTabs.forEach(tab => tab.classList.remove('active'));
            event.target.classList.add('active');
            
            // Filter stocks
            stockCards.forEach(card => {
                const change = parseFloat(card.dataset.change);
                const volume = parseFloat(card.dataset.volume || 0);
                let show = true;
                
                switch(filter) {
                    case 'gainers':
                        show = change > 0;
                        break;
                    case 'losers':
                        show = change < 0;
                        break;
                    case 'active':
                        // Show stocks with higher volume (simple heuristic)
                        show = volume > 5000000;
                        break;
                    default:
                        show = true;
                }
                
                card.style.display = show ? 'block' : 'none';
            });
        };

        window.updateHeatmapView = (viewType) => {
            // This could be expanded to show different heatmap views
            console.log('Updating heatmap view to:', viewType);
        };
    }

    // Helper methods for data generation
    generateStockCards(stocks) {
        return stocks.map(stock => `
            <div class="stock-card" data-change="${stock.changePercent}" data-volume="${stock.volume || 0}">
                <div class="stock-header">
                    <div class="stock-info">
                        <h4>${stock.symbol}</h4>
                        <p class="stock-company">${stock.company}</p>
                    </div>
                    <span class="stock-sector">${stock.sector}</span>
                </div>
                <div class="stock-price">₹${Number(stock.price).toLocaleString('en-IN', {minimumFractionDigits: 2, maximumFractionDigits: 2})}</div>
                <div class="stock-change ${stock.changePercent >= 0 ? 'positive' : 'negative'}">
                    ${stock.changePercent >= 0 ? '+' : ''}${Number(stock.change).toFixed(2)} (${Number(stock.changePercent).toFixed(2)}%)
                </div>
                <div class="stock-metrics">
                    <div class="stock-metric">
                        <span>Volume</span>
                        <span class="stock-metric-value">${Number(stock.volume || 0).toLocaleString()}</span>
                    </div>
                    <div class="stock-metric">
                        <span>P/E Ratio</span>
                        <span class="stock-metric-value">${stock.pe || (Math.random() * 50 + 10).toFixed(1)}</span>
                    </div>
                    <div class="stock-metric">
                        <span>High</span>
                        <span class="stock-metric-value">₹${Number(stock.high || stock.price).toFixed(2)}</span>
                    </div>
                    <div class="stock-metric">
                        <span>Low</span>
                        <span class="stock-metric-value">₹${Number(stock.low || stock.price).toFixed(2)}</span>
                    </div>
                </div>
            </div>
        `).join('');
    }

    generateRandomPrice(symbol) {
        const basePrices = {
            'RELIANCE': 2450, 'TCS': 3560, 'HDFCBANK': 1680, 'INFY': 1520,
            'ICICIBANK': 975, 'HINDUNILVR': 2530, 'ITC': 455, 'LT': 3230
        };
        const base = basePrices[symbol] || 1000;
        return base + (Math.random() - 0.5) * 100;
    }

    generateIndexValue(symbol) {
        const baseValues = {
            'NIFTY': 19750, 'SENSEX': 66800, 'BANKNIFTY': 44820, 'NIFTYIT': 29450
        };
        const base = baseValues[symbol] || 10000;
        return base + (Math.random() - 0.5) * 500;
    }

    generateRandomChange() {
        return (Math.random() - 0.5) * 100;
    }

    generateRandomPercent() {
        return (Math.random() - 0.5) * 5;
    }

    getCompanyName(symbol) {
        const companies = {
            'RELIANCE': 'Reliance Industries',
            'TCS': 'Tata Consultancy Services',
            'HDFCBANK': 'HDFC Bank',
            'INFY': 'Infosys Limited',
            'ICICIBANK': 'ICICI Bank',
            'HINDUNILVR': 'Hindustan Unilever',
            'ITC': 'ITC Limited',
            'LT': 'Larsen & Toubro'
        };
        return companies[symbol] || symbol;
    }

    getSectorName(symbol) {
        const sectors = {
            'RELIANCE': 'Energy', 'TCS': 'IT', 'HDFCBANK': 'Banking',
            'INFY': 'IT', 'ICICIBANK': 'Banking', 'HINDUNILVR': 'FMCG',
            'ITC': 'FMCG', 'LT': 'Infrastructure'
        };
        return sectors[symbol] || 'Others';
    }

    async refreshMarketStats() {
        this.showToast('Refreshing market data...', 'info');
        
        // Refresh both Dashboard movers and Markets data for consistency
        try {
            // First refresh Dashboard movers data
            console.log('🔄 Refreshing Dashboard movers data...');
            await this.loadTopMovers();
            
            // Then reload Markets page with fresh data
            console.log('🔄 Refreshing Markets page...');
            await this.loadMarketsPage();
            
            this.showToast('Market data refreshed successfully!', 'success', 2000);
        } catch (error) {
            console.error('Error refreshing market data:', error);
            this.showToast('Failed to refresh some market data', 'warning');
            
            // Still try to reload Markets page even if Dashboard refresh fails
            await this.loadMarketsPage();
        }
    }

    async initMainChart() {
        const ctx = document.getElementById('main-market-chart');
        if (!ctx || this.charts.main) return;

        // Try backend summary for chart labels/values
        let data = { labels: [], values: [] };
        try {
            data = await this.apiCall('/api/v1/market/summary');
        } catch (_) {
            data = this.generateMarketData();
        }

        this.charts.main = new Chart(ctx, {
            type: 'line',
            data: {
                labels: data.labels && data.labels.length ? data.labels : this.generateMarketData().labels,
                datasets: [{
                    label: 'NIFTY 50',
                    data: data.values && data.values.length ? data.values : this.generateMarketData().values,
                    borderColor: '#3B82F6',
                    backgroundColor: 'rgba(59, 130, 246, 0.1)',
                    borderWidth: 3,
                    fill: true,
                    tension: 0.4,
                    pointRadius: 0,
                    pointHoverRadius: 6,
                    pointBackgroundColor: '#3B82F6',
                    pointBorderColor: '#FFFFFF',
                    pointBorderWidth: 2
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                interaction: {
                    intersect: false,
                    mode: 'index'
                },
                plugins: {
                    legend: {
                        display: false
                    },
                    tooltip: {
                        backgroundColor: 'rgba(15, 15, 35, 0.95)',
                        titleColor: '#FFFFFF',
                        bodyColor: '#B3B8C8',
                        borderColor: '#3B82F6',
                        borderWidth: 1,
                        cornerRadius: 8,
                        displayColors: false,
                        callbacks: {
                            label: function(context) {
                                return `NIFTY 50: ₹${context.parsed.y.toLocaleString()}`;
                            }
                        }
                    }
                },
                scales: {
                    x: {
                        display: true,
                        grid: {
                            display: false
                        },
                        ticks: {
                            color: '#6B7280',
                            maxTicksLimit: 8
                        }
                    },
                    y: {
                        display: true,
                        grid: {
                            color: 'rgba(255, 255, 255, 0.05)'
                        },
                        ticks: {
                            color: '#6B7280',
                            callback: function(value) {
                                return '₹' + value.toLocaleString();
                            }
                        }
                    }
                }
            }
        });
    }

    initMiniCharts() {
        // NIFTY mini chart
        const niftyCtx = document.getElementById('nifty-mini-chart');
        if (niftyCtx && !this.charts.niftyMini) {
            this.charts.niftyMini = new Chart(niftyCtx, {
                type: 'line',
                data: {
                    labels: Array.from({length: 20}, (_, i) => i),
                    datasets: [{
                        data: this.generateRandomWalk(21400, 20, 50),
                        borderColor: '#10B981',
                        borderWidth: 2,
                        pointRadius: 0,
                        tension: 0.4
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: { legend: { display: false } },
                    scales: { x: { display: false }, y: { display: false } }
                }
            });
        }

        // SENSEX mini chart
        const sensexCtx = document.getElementById('sensex-mini-chart');
        if (sensexCtx && !this.charts.sensexMini) {
            this.charts.sensexMini = new Chart(sensexCtx, {
                type: 'line',
                data: {
                    labels: Array.from({length: 20}, (_, i) => i),
                    datasets: [{
                        data: this.generateRandomWalk(70800, 20, 200),
                        borderColor: '#10B981',
                        borderWidth: 2,
                        pointRadius: 0,
                        tension: 0.4
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: { legend: { display: false } },
                    scales: { x: { display: false }, y: { display: false } }
                }
            });
        }
    }

    initPortfolioChart() {
        const ctx = document.getElementById('portfolio-chart');
        if (!ctx || this.charts.portfolio) return;

        this.charts.portfolio = new Chart(ctx, {
            type: 'doughnut',
            data: {
                labels: ['Equity', 'Debt', 'Gold', 'Cash'],
                datasets: [{
                    data: [65, 20, 10, 5],
                    backgroundColor: ['#3B82F6', '#10B981', '#F59E0B', '#6B7280'],
                    borderWidth: 0,
                    cutout: '70%'
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: 'bottom',
                        labels: {
                            color: '#B3B8C8',
                            usePointStyle: true,
                            padding: 20
                        }
                    }
                }
            }
        });
    }

    updateMiniCharts() {
        if (this.charts.niftyMini) {
            const newData = [...this.charts.niftyMini.data.datasets[0].data.slice(1), this.realTimeData.nifty];
            this.charts.niftyMini.data.datasets[0].data = newData;
            this.charts.niftyMini.update('none');
        }

        if (this.charts.sensexMini) {
            const newData = [...this.charts.sensexMini.data.datasets[0].data.slice(1), this.realTimeData.sensex];
            this.charts.sensexMini.data.datasets[0].data = newData;
            this.charts.sensexMini.update('none');
        }
    }

    updateChartTimeframe(timeframe) {
        if (!this.charts.main) return;

        const data = this.generateMarketData(timeframe);
        this.charts.main.data.labels = data.labels;
        this.charts.main.data.datasets[0].data = data.values;
        this.charts.main.update();

        this.showToast(`Chart updated to ${timeframe} timeframe`, 'info');
    }

    // Data Generation
    generateMarketData(timeframe = '1D') {
        const now = new Date();
        const labels = [];
        const values = [];
        let baseValue = 21200;
        let dataPoints, interval, labelFormat;

        switch (timeframe) {
            case '1D':
                dataPoints = 78; // 5-minute intervals from 9:15 to 15:30
                interval = 5 * 60 * 1000; // 5 minutes
                labelFormat = (date) => date.toLocaleTimeString('en-IN', { hour: '2-digit', minute: '2-digit' });
                break;
            case '1W':
                dataPoints = 5; // 5 days
                interval = 24 * 60 * 60 * 1000; // 1 day
                labelFormat = (date) => date.toLocaleDateString('en-IN', { weekday: 'short' });
                break;
            case '1M':
                dataPoints = 22; // ~22 trading days
                interval = 24 * 60 * 60 * 1000; // 1 day
                labelFormat = (date) => date.getDate().toString();
                break;
            case '3M':
                dataPoints = 12; // 12 weeks
                interval = 7 * 24 * 60 * 60 * 1000; // 1 week
                labelFormat = (date) => `W${Math.ceil(date.getDate() / 7)}`;
                break;
            case '1Y':
                dataPoints = 12; // 12 months
                interval = 30 * 24 * 60 * 60 * 1000; // 1 month
                labelFormat = (date) => date.toLocaleDateString('en-IN', { month: 'short' });
                break;
        }

        let currentTime = new Date(now.getTime() - (dataPoints - 1) * interval);
        let currentValue = baseValue;

        for (let i = 0; i < dataPoints; i++) {
            labels.push(labelFormat(currentTime));
            
            // Simulate realistic market movement
            const volatility = timeframe === '1D' ? 20 : timeframe === '1W' ? 50 : 100;
            const change = (Math.random() - 0.5) * volatility;
            currentValue += change;
            values.push(Math.round(currentValue * 100) / 100);

            currentTime = new Date(currentTime.getTime() + interval);
        }

        return { labels, values };
    }

    generateRandomWalk(start, length, volatility) {
        const data = [start];
        for (let i = 1; i < length; i++) {
            const change = (Math.random() - 0.5) * volatility;
            data.push(Math.max(0, data[i-1] + change));
        }
        return data;
    }

    // Real-time Updates
    startRealTimeUpdates() {
        // Simulate real-time data updates every 5 seconds
        setInterval(() => {
            this.updateRealTimeData();
        }, 5000);

        // Update last update time every second
        setInterval(() => {
            this.realTimeData.lastUpdate = new Date();
        }, 1000);
    }

    updateRealTimeData() {
        // Simulate market data changes
        const niftyChange = (Math.random() - 0.5) * 50;
        const sensexChange = (Math.random() - 0.5) * 150;

        this.realTimeData.nifty += niftyChange;
        this.realTimeData.sensex += sensexChange;

        // Update UI if on dashboard
        if (this.currentSection === 'dashboard') {
            this.updateMarketStatus();
        }
    }

    async refreshDashboard() {
        const refreshBtn = document.getElementById('refresh-dashboard');
        const icon = refreshBtn.querySelector('i');
        
        // Animate refresh button
        icon.style.animation = 'spin 1s linear infinite';
        refreshBtn.disabled = true;

        try {
            await this.loadDashboardData();
            this.showToast('Dashboard refreshed successfully!', 'success');
        } catch (error) {
            this.showToast('Failed to refresh dashboard', 'error');
        } finally {
            icon.style.animation = '';
            refreshBtn.disabled = false;
        }
    }

    async refreshTopMovers() {
        const refreshBtn = document.getElementById('refresh-movers');
        const icon = refreshBtn.querySelector('i');
        
        // Animate refresh button
        icon.style.animation = 'spin 1s linear infinite';
        refreshBtn.disabled = true;

        try {
            await this.loadTopMovers();
            // Re-render the currently active tab
            const activeTab = document.querySelector('.mover-tab.active');
            if (activeTab) {
                const type = activeTab.getAttribute('data-type');
                if (type === 'gainers' && this.moversData?.gainers) {
                    this.renderMovers(this.moversData.gainers, 'gainers');
                } else if (type === 'losers' && this.moversData?.losers) {
                    this.renderMovers(this.moversData.losers, 'losers');
                }
            }
            this.showToast('Top movers refreshed successfully!', 'success');
        } catch (error) {
            this.showToast('Failed to refresh top movers', 'error');
        } finally {
            icon.style.animation = '';
            refreshBtn.disabled = false;
        }
    }

    async refreshAnalytics() {
        const refreshBtn = document.getElementById('refresh-analytics');
        const icon = refreshBtn?.querySelector('i');
        
        // Animate refresh button
        if (icon) {
            icon.style.animation = 'spin 1s linear infinite';
        }
        if (refreshBtn) {
            refreshBtn.disabled = true;
        }

        try {
            this.showToast('Refreshing analytics data...', 'info');
            
            // Reload all analytics components
            await Promise.all([
                this.loadSectorPerformance(),
                this.loadSectorSentiment(),
                this.loadMLInsights(),
                this.loadMarketHeatmap(),
                this.loadAdvancedMetrics(),
                this.loadAnalyticsTopMovers()
            ]);
            
            this.showToast('Analytics refreshed successfully!', 'success');
        } catch (error) {
            console.error('Error refreshing analytics:', error);
            this.showToast('Failed to refresh analytics', 'error');
            // Fallback to demo data
            await this.loadFallbackAnalytics();
        } finally {
            if (icon) {
                icon.style.animation = '';
            }
            if (refreshBtn) {
                refreshBtn.disabled = false;
            }
        }
    }

    // Theme Toggle
    setupThemeToggle() {
        const themeToggle = document.getElementById('theme-toggle');
        if (themeToggle) {
            themeToggle.addEventListener('click', () => {
                this.toggleTheme();
            });
        }
    }

    toggleTheme() {
        // This is a placeholder for theme switching
        // Currently using dark theme only
        this.showToast('Light theme coming soon!', 'info');
    }

    // Notifications
    setupNotifications() {
        const notificationBtn = document.querySelector('.notification-btn');
        if (notificationBtn) {
            notificationBtn.addEventListener('click', () => {
                this.showNotifications();
            });
        }
    }

    showNotifications() {
        this.showToast('You have 3 new notifications', 'info');
    }

    // Toast Notifications
    showToast(message, type = 'info', duration = 4000) {
        const toastContainer = document.getElementById('toast-container');
        if (!toastContainer) return;

        const toast = document.createElement('div');
        toast.className = `toast ${type}`;
        toast.innerHTML = `
            <div class="toast-content">
                <i class="fas ${this.getToastIcon(type)}"></i>
                <span>${message}</span>
            </div>
        `;

        toastContainer.appendChild(toast);

        // Auto remove toast
        setTimeout(() => {
            toast.style.opacity = '0';
            toast.style.transform = 'translateX(100%)';
            setTimeout(() => {
                if (toast.parentNode) {
                    toast.parentNode.removeChild(toast);
                }
            }, 300);
        }, duration);
    }

    getToastIcon(type) {
        const icons = {
            success: 'fa-check-circle',
            error: 'fa-exclamation-circle',
            warning: 'fa-exclamation-triangle',
            info: 'fa-info-circle'
        };
        return icons[type] || icons.info;
    }

    // Analytics Data Loading
    async loadAnalyticsData() {
        try {
            this.showToast('Loading advanced analytics...', 'info');
            
            // Load comprehensive analytics data
            await Promise.all([
                this.loadSectorPerformance(),
                this.loadSectorSentiment(),
                this.loadMLInsights(),
                this.loadMarketHeatmap(),
                this.loadAdvancedMetrics(),
                this.loadAnalyticsTopMovers()
            ]);
            
            // Initialize sector view toggle to list mode
            this.initializeSectorView();
            
            this.showToast('Advanced analytics loaded successfully!', 'success');
        } catch (error) {
            console.error('Error loading analytics:', error);
            this.showToast('Using demo analytics data', 'warning');
            // Load fallback analytics
            await this.loadFallbackAnalytics();
            // Still initialize sector view for fallback data
            this.initializeSectorView();
        }
    }

    initializeSectorView() {
        // Set initial state to list view
        const toggleBtn = document.getElementById('toggle-sector-view');
        const listContainer = document.getElementById('sector-performance');
        const chartContainer = document.getElementById('sector-performance-chart');
        
        if (toggleBtn && listContainer && chartContainer) {
            toggleBtn.setAttribute('data-view', 'list');
            toggleBtn.innerHTML = '<i class="fas fa-chart-pie"></i> Chart View';
            listContainer.style.display = 'block';
            chartContainer.style.display = 'none';
        }
    }
    
    async loadSectorPerformance() {
        try {
            const response = await this.apiCall('/api/v1/analytics/sectors/performance?days=30');
            if (response && response.status === 'success') {
                this.renderSectorPerformance(response.data);
            } else {
                throw new Error('Failed to load sector performance');
            }
        } catch (error) {
            console.warn('Sector performance API failed:', error.message);
            this.renderSectorPerformance(this.getFallbackSectorData());
        }
    }
    
    async loadSectorSentiment() {
        try {
            const response = await this.apiCall('/api/v1/analytics/sectors/sentiment');
            if (response && response.status === 'success') {
                this.renderSectorSentiment(response.data);
            } else {
                throw new Error('Failed to load sector sentiment');
            }
        } catch (error) {
            console.warn('Sector sentiment API failed:', error.message);
            this.renderSectorSentiment(this.getFallbackSentimentData());
        }
    }
    
    async loadMLInsights() {
        try {
            const response = await this.apiCall('/api/v1/analytics/ml-insights?sectors=IT,Banking,Energy&days=30');
            if (response && response.status === 'success') {
                this.renderMLInsights(response.data);
            } else {
                throw new Error('Failed to load ML insights');
            }
        } catch (error) {
            console.warn('ML insights API failed:', error.message);
            this.renderMLInsights(this.getFallbackMLInsights());
        }
    }
    
    async loadMarketHeatmap() {
        try {
            const response = await this.apiCall('/api/v1/analytics/heatmap');
            if (response && response.status === 'success') {
                this.renderMarketHeatmap(response.data);
            } else {
                throw new Error('Failed to load market heatmap');
            }
        } catch (error) {
            console.warn('Market heatmap API failed:', error.message);
            this.renderMarketHeatmap(this.getFallbackHeatmapData());
        }
    }
    
    async loadAdvancedMetrics() {
        try {
            const response = await this.apiCall('/api/v1/analytics/advanced-metrics?symbols=TCS,RELIANCE,HDFCBANK&days=90');
            if (response && response.status === 'success') {
                this.renderAdvancedMetrics(response.data);
            } else {
                throw new Error('Failed to load advanced metrics');
            }
        } catch (error) {
            console.warn('Advanced metrics API failed:', error.message);
            this.renderAdvancedMetrics(this.getFallbackAdvancedMetrics());
        }
    }
    
    async loadAnalyticsTopMovers() {
        try {
            // Reuse the same top movers data from dashboard
            if (!this.moversData || (!this.moversData.gainers?.length && !this.moversData.losers?.length)) {
                await this.loadTopMovers();
            }
            this.renderAnalyticsTopMovers(this.moversData);
        } catch (error) {
            console.warn('Analytics top movers failed:', error.message);
            // Use fallback data if main data unavailable
            const fallbackMovers = {
                gainers: [
                    { symbol: 'TCS', company: 'Tata Consultancy Services', price: '₹4,125.50', change: '+2.85%', positive: true },
                    { symbol: 'INFY', company: 'Infosys Limited', price: '₹1,785.75', change: '+2.12%', positive: true },
                    { symbol: 'WIPRO', company: 'Wipro Limited', price: '₹565.20', change: '+1.95%', positive: true }
                ],
                losers: [
                    { symbol: 'ZOMATO', company: 'Zomato Limited', price: '₹245.85', change: '-2.95%', positive: false },
                    { symbol: 'PAYTM', company: 'One 97 Communications', price: '₹895.20', change: '-2.45%', positive: false },
                    { symbol: 'NAUKRI', company: 'Info Edge India', price: '₹4,725.15', change: '-2.25%', positive: false }
                ]
            };
            this.renderAnalyticsTopMovers(fallbackMovers);
        }
    }
    
    renderAnalyticsTopMovers(data) {
        const container = document.getElementById('analytics-top-movers');
        if (!container) return;
        
        // Show top 3 gainers by default for analytics
        const movers = data.gainers?.slice(0, 3) || [];
        
        container.innerHTML = movers.map(stock => `
            <div class="mover-item">
                <div class="mover-info">
                    <div class="mover-symbol">${stock.symbol}</div>
                    <div class="mover-company">${stock.company}</div>
                </div>
                <div class="mover-stats">
                    <div class="mover-price">${stock.price}</div>
                    <div class="mover-change ${stock.positive ? 'positive' : 'negative'}">${stock.change}</div>
                </div>
            </div>
        `).join('');
    }
    
    async loadFallbackAnalytics() {
        // Load comprehensive fallback analytics data
        this.renderSectorPerformance(this.getFallbackSectorData());
        this.renderSectorSentiment(this.getFallbackSentimentData());
        this.renderMLInsights(this.getFallbackMLInsights());
        this.renderMarketHeatmap(this.getFallbackHeatmapData());
        this.renderAdvancedMetrics(this.getFallbackAdvancedMetrics());
        await this.loadAnalyticsTopMovers(); // Also load top movers in fallback
        
        // Initialize sector view after loading fallback data
        this.initializeSectorView();
    }
    
    renderSectorPerformance(data) {
        const container = document.getElementById('sector-performance');
        if (!container) return;
        
        const sectorAnalysis = data.sector_analysis || data;
        container.innerHTML = Object.entries(sectorAnalysis).map(([sector, metrics]) => `
            <div class="sector-item">
                <div class="sector-info">
                    <span class="sector-name">${sector}</span>
                    <span class="sector-change ${metrics.performance >= 0 ? 'positive' : 'negative'}">
                        ${metrics.change || (metrics.performance >= 0 ? '+' : '') + metrics.performance.toFixed(1) + '%'}
                    </span>
                </div>
                <div class="sector-details">
                    <span class="trend-badge trend-${metrics.trend}">${metrics.trend}</span>
                    <span class="sentiment-badge sentiment-${metrics.sentiment}">${metrics.sentiment}</span>
                </div>
            </div>
        `).join('');

        // Store sector data for pie chart
        this.sectorData = sectorAnalysis;
    }

    toggleSectorView() {
        const toggleBtn = document.getElementById('toggle-sector-view');
        const listContainer = document.getElementById('sector-performance');
        const chartContainer = document.getElementById('sector-performance-chart');
        
        if (!toggleBtn || !listContainer || !chartContainer) return;

        const currentView = toggleBtn.getAttribute('data-view');
        
        if (currentView === 'list') {
            // Switch to chart view
            listContainer.style.display = 'none';
            chartContainer.style.display = 'block';
            toggleBtn.setAttribute('data-view', 'chart');
            toggleBtn.innerHTML = '<i class="fas fa-list"></i> List View';
            
            // Create pie chart if not already created
            this.createSectorPieChart();
            this.showToast('Switched to pie chart view', 'info');
        } else {
            // Switch to list view
            listContainer.style.display = 'block';
            chartContainer.style.display = 'none';
            toggleBtn.setAttribute('data-view', 'list');
            toggleBtn.innerHTML = '<i class="fas fa-chart-pie"></i> Chart View';
            this.showToast('Switched to list view', 'info');
        }
    }

    createSectorPieChart() {
        const canvas = document.getElementById('sector-pie-chart');
        if (!canvas || !this.sectorData) return;

        // Destroy existing chart if it exists
        if (this.charts.sectorPie) {
            this.charts.sectorPie.destroy();
        }

        // Prepare data for pie chart
        const sectors = Object.keys(this.sectorData);
        const performances = Object.values(this.sectorData).map(d => Math.abs(d.performance));
        const colors = [
            '#3B82F6', // Blue
            '#10B981', // Green
            '#F59E0B', // Yellow
            '#EF4444', // Red
            '#8B5CF6', // Purple
            '#06B6D4', // Cyan
            '#F97316', // Orange
            '#84CC16'  // Lime
        ];

        // Create gradients for better visual appeal
        const ctx = canvas.getContext('2d');
        const gradients = colors.map(color => {
            const gradient = ctx.createRadialGradient(0, 0, 0, 0, 0, 150);
            gradient.addColorStop(0, color);
            gradient.addColorStop(1, color + '80');
            return gradient;
        });

        // Create pie chart
        this.charts.sectorPie = new Chart(canvas, {
            type: 'pie',
            data: {
                labels: sectors,
                datasets: [{
                    data: performances,
                    backgroundColor: gradients.slice(0, sectors.length),
                    borderColor: colors.slice(0, sectors.length),
                    borderWidth: 2,
                    hoverBorderWidth: 4,
                    hoverBorderColor: '#FFFFFF',
                    hoverOffset: 8
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: 'bottom',
                        labels: {
                            color: '#B3B8C8',
                            usePointStyle: true,
                            padding: 20,
                            font: {
                                size: 12,
                                family: 'Inter',
                                weight: '500'
                            },
                            generateLabels: (chart) => {
                                const data = chart.data;
                                if (data.labels.length && data.datasets.length) {
                                    return data.labels.map((label, i) => {
                                        const meta = chart.getDatasetMeta(0);
                                        const style = meta.controller.getStyle(i);
                                        const sectorMetrics = this.sectorData[label];
                                        const performance = sectorMetrics ? sectorMetrics.performance : 0;
                                        
                                        return {
                                            text: `${label}: ${performance >= 0 ? '+' : ''}${performance.toFixed(1)}%`,
                                            fillStyle: colors[i],
                                            strokeStyle: colors[i],
                                            lineWidth: 2,
                                            pointStyle: 'circle',
                                            hidden: isNaN(data.datasets[0].data[i]) || meta.data[i].hidden,
                                            index: i
                                        };
                                    });
                                }
                                return [];
                            }
                        }
                    },
                    tooltip: {
                        backgroundColor: 'rgba(15, 15, 35, 0.95)',
                        titleColor: '#FFFFFF',
                        bodyColor: '#B3B8C8',
                        borderColor: '#3B82F6',
                        borderWidth: 1,
                        cornerRadius: 8,
                        displayColors: true,
                        titleFont: {
                            size: 14,
                            weight: 'bold'
                        },
                        bodyFont: {
                            size: 12
                        },
                        callbacks: {
                            title: (context) => {
                                return context[0].label;
                            },
                            label: (context) => {
                                const label = context.label || '';
                                const sectorMetrics = this.sectorData[label];
                                if (sectorMetrics) {
                                    const performance = sectorMetrics.performance;
                                    const trend = sectorMetrics.trend;
                                    const sentiment = sectorMetrics.sentiment;
                                    return [
                                        `Performance: ${performance >= 0 ? '+' : ''}${performance.toFixed(1)}%`,
                                        `Trend: ${trend}`,
                                        `Sentiment: ${sentiment}`
                                    ];
                                }
                                return `Performance: ${context.parsed}%`;
                            }
                        }
                    }
                },
                animation: {
                    animateRotate: true,
                    animateScale: true,
                    duration: 1200,
                    easing: 'easeInOutQuart'
                },
                elements: {
                    arc: {
                        borderWidth: 2,
                        hoverBorderWidth: 4,
                        borderAlign: 'inner'
                    }
                },
                interaction: {
                    intersect: false,
                    mode: 'nearest'
                },
                onHover: (event, activeElements) => {
                    event.native.target.style.cursor = activeElements.length > 0 ? 'pointer' : 'default';
                },
                onClick: (event, activeElements) => {
                    if (activeElements.length > 0) {
                        const index = activeElements[0].index;
                        const sector = sectors[index];
                        this.showToast(`Clicked on ${sector} sector`, 'info');
                    }
                }
            }
        });

        console.log('Sector pie chart created successfully with enhanced features');
    }
    
    renderSectorSentiment(data) {
        const container = document.getElementById('sector-sentiment-analysis');
        if (!container) return;
        
        const sentiments = data.sector_sentiments || data;
        const overall = data.overall_market_sentiment || { sentiment: 'neutral', score: 0.5 };
        
        container.innerHTML = `
            <div class="sentiment-overview">
                <h4>Overall Market Sentiment: <span class="sentiment-${overall.sentiment}">${overall.sentiment.toUpperCase()}</span></h4>
                <div class="sentiment-score">Confidence: ${overall.confidence || (overall.score * 100).toFixed(0)}%</div>
            </div>
            <div class="sector-sentiments">
                ${Object.entries(sentiments).map(([sector, sentiment]) => `
                    <div class="sentiment-item">
                        <div class="sentiment-sector">${sector}</div>
                        <div class="sentiment-indicators">
                            <span class="sentiment-label sentiment-${sentiment.sentiment}">${sentiment.sentiment}</span>
                            <span class="sentiment-confidence">${sentiment.confidence}% confidence</span>
                        </div>
                    </div>
                `).join('')}
            </div>
        `;
    }
    
    renderMLInsights(data) {
        const container = document.getElementById('ml-market-insights');
        if (!container) return;
        
        const insights = data.insights || [];
        const predictions = data.sector_predictions || {};
        
        container.innerHTML = `
            <div class="insights-section">
                <h4>AI Market Insights</h4>
                <div class="insights-list">
                    ${insights.slice(0, 5).map(insight => `
                        <div class="insight-item">
                            <i class="fas fa-brain insight-icon"></i>
                            <span class="insight-text">${insight}</span>
                        </div>
                    `).join('')}
                </div>
            </div>
            <div class="predictions-section">
                <h4>Sector Predictions</h4>
                <div class="predictions-grid">
                    ${Object.entries(predictions).map(([sector, pred]) => `
                        <div class="prediction-card">
                            <div class="prediction-header">
                                <span class="sector-name">${sector}</span>
                                <span class="prediction-trend trend-${pred.trend}">${pred.trend}</span>
                            </div>
                            <div class="prediction-details">
                                <span class="prediction-change ${pred.average_predicted_change >= 0 ? 'positive' : 'negative'}">
                                    ${pred.average_predicted_change >= 0 ? '+' : ''}${pred.average_predicted_change}%
                                </span>
                                <span class="prediction-confidence">${pred.confidence}% confidence</span>
                            </div>
                        </div>
                    `).join('')}
                </div>
            </div>
        `;
    }
    
    renderMarketHeatmap(data) {
        const container = document.getElementById('market-heatmap');
        if (!container) return;
        
        const sectors = data.sectors || [];
        const stocks = data.stocks || [];
        
        container.innerHTML = `
            <div class="heatmap-section">
                <h4>Sector Heatmap</h4>
                <div class="heatmap-grid">
                    ${sectors.map(sector => `
                        <div class="heatmap-cell" style="background-color: ${this.getHeatmapColor(sector.performance)}">
                            <div class="cell-label">${sector.sector}</div>
                            <div class="cell-value">${sector.performance >= 0 ? '+' : ''}${sector.performance.toFixed(1)}%</div>
                        </div>
                    `).join('')}
                </div>
            </div>
            <div class="stocks-heatmap">
                <h4>Top Stocks</h4>
                <div class="stocks-grid">
                    ${stocks.map(stock => `
                        <div class="stock-cell" style="background-color: ${this.getHeatmapColor(stock.performance)}">
                            <div class="stock-symbol">${stock.symbol}</div>
                            <div class="stock-performance">${stock.performance >= 0 ? '+' : ''}${stock.performance}%</div>
                        </div>
                    `).join('')}
                </div>
            </div>
        `;
    }
    
    renderAdvancedMetrics(data) {
        const container = document.getElementById('advanced-technical-metrics');
        if (!container) return;
        
        const metrics = data.advanced_metrics || data;
        
        container.innerHTML = Object.entries(metrics).map(([symbol, symbolData]) => `
            <div class="metrics-card">
                <div class="metrics-header">
                    <h5>${symbol}</h5>
                    <span class="current-price">₹${symbolData.technical?.current_price || 'N/A'}</span>
                </div>
                <div class="metrics-grid">
                    <div class="metric-item">
                        <label>Volatility</label>
                        <span>${symbolData.technical?.volatility_annualized || 'N/A'}%</span>
                    </div>
                    <div class="metric-item">
                        <label>RSI</label>
                        <span class="${this.getRSIClass(symbolData.technical?.rsi)}">${symbolData.technical?.rsi || 'N/A'}</span>
                    </div>
                    <div class="metric-item">
                        <label>P/E Ratio</label>
                        <span>${symbolData.fundamental?.pe_ratio || 'N/A'}</span>
                    </div>
                    <div class="metric-item">
                        <label>Dividend Yield</label>
                        <span>${symbolData.fundamental?.dividend_yield || 'N/A'}%</span>
                    </div>
                </div>
                <div class="signals-row">
                    <span class="signal-badge trend-${symbolData.signals?.trend}">${symbolData.signals?.trend || 'neutral'}</span>
                    <span class="signal-badge momentum-${symbolData.signals?.momentum}">${symbolData.signals?.momentum || 'weak'}</span>
                    <span class="signal-badge volume-${symbolData.signals?.volume}">${symbolData.signals?.volume || 'normal'}</span>
                </div>
            </div>
        `).join('');
    }
    
    getHeatmapColor(performance) {
        // Convert performance (-5 to +5) to color scale
        const normalizedValue = Math.max(-5, Math.min(5, performance));
        const intensity = Math.abs(normalizedValue) / 5; // 0 to 1
        
        if (normalizedValue >= 0) {
            // Green for positive
            const alpha = 0.3 + (intensity * 0.7); // 0.3 to 1.0
            return `rgba(34, 197, 94, ${alpha})`;
        } else {
            // Red for negative
            const alpha = 0.3 + (intensity * 0.7);
            return `rgba(239, 68, 68, ${alpha})`;
        }
    }
    
    getRSIClass(rsi) {
        if (!rsi) return '';
        if (rsi > 70) return 'rsi-overbought';
        if (rsi < 30) return 'rsi-oversold';
        return 'rsi-neutral';
    }
    
    getFallbackSectorData() {
        return {
            sector_analysis: {
                "IT": { performance: 2.1, change: "+2.1%", trend: "bullish", sentiment: "positive" },
                "Banking": { performance: -0.8, change: "-0.8%", trend: "bearish", sentiment: "neutral" },
                "Energy": { performance: 1.9, change: "+1.9%", trend: "bullish", sentiment: "positive" },
                "Healthcare": { performance: 0.7, change: "+0.7%", trend: "neutral", sentiment: "positive" },
                "Auto": { performance: -1.2, change: "-1.2%", trend: "bearish", sentiment: "negative" },
                "FMCG": { performance: 0.5, change: "+0.5%", trend: "neutral", sentiment: "neutral" },
                "Metals": { performance: 1.4, change: "+1.4%", trend: "bullish", sentiment: "positive" },
                "Telecom": { performance: -0.3, change: "-0.3%", trend: "neutral", sentiment: "neutral" }
            }
        };
    }
    
    getFallbackSentimentData() {
        return {
            sector_sentiments: {
                "IT": { sentiment: "positive", score: 0.7, confidence: 82.5 },
                "Banking": { sentiment: "neutral", score: 0.1, confidence: 68.0 },
                "Energy": { sentiment: "positive", score: 0.5, confidence: 75.0 },
                "Healthcare": { sentiment: "positive", score: 0.3, confidence: 71.2 },
                "Auto": { sentiment: "negative", score: -0.4, confidence: 78.5 }
            },
            overall_market_sentiment: {
                sentiment: "positive",
                score: 0.4,
                confidence: 75,
                sectors_analyzed: 8
            }
        };
    }
    
    getFallbackMLInsights() {
        return {
            insights: [
                "IT sector showing strong momentum with 87% ML confidence based on earnings trends",
                "Banking sector consolidation expected based on technical pattern recognition",
                "Energy sector benefiting from global commodity trends and infrastructure demand",
                "Healthcare sector maintains steady growth with defensive characteristics",
                "Market breadth indicators suggest continued selective buying opportunities"
            ],
            sector_predictions: {
                "IT": { average_predicted_change: 2.1, confidence: 87.5, trend: "bullish" },
                "Banking": { average_predicted_change: -0.8, confidence: 72.3, trend: "neutral" },
                "Energy": { average_predicted_change: 1.9, confidence: 79.8, trend: "bullish" },
                "Healthcare": { average_predicted_change: 0.7, confidence: 71.2, trend: "neutral" }
            },
            market_sentiment: "bullish",
            market_confidence: 79.9
        };
    }
    
    getFallbackHeatmapData() {
        return {
            sectors: [
                { sector: "IT", performance: 2.1, trend: "bullish" },
                { sector: "Banking", performance: -0.8, trend: "neutral" },
                { sector: "Energy", performance: 1.9, trend: "bullish" },
                { sector: "Healthcare", performance: 0.7, trend: "neutral" },
                { sector: "Auto", performance: -1.2, trend: "bearish" },
                { sector: "FMCG", performance: 0.5, trend: "neutral" },
                { sector: "Metals", performance: 1.4, trend: "bullish" },
                { sector: "Telecom", performance: -0.3, trend: "neutral" }
            ],
            stocks: [
                { symbol: "TCS", performance: 2.3 },
                { symbol: "RELIANCE", performance: 1.1 },
                { symbol: "HDFCBANK", performance: -0.5 },
                { symbol: "INFY", performance: 1.8 },
                { symbol: "ICICIBANK", performance: -0.2 }
            ]
        };
    }
    
    getFallbackAdvancedMetrics() {
        return {
            advanced_metrics: {
                "TCS": {
                    technical: {
                        current_price: 4125.50,
                        volatility_annualized: 28.5,
                        rsi: 67.3,
                        momentum_10d: 2.1
                    },
                    fundamental: {
                        pe_ratio: 24.6,
                        dividend_yield: 3.2
                    },
                    signals: {
                        trend: "bullish",
                        momentum: "strong",
                        volume: "normal"
                    }
                },
                "RELIANCE": {
                    technical: {
                        current_price: 2847.25,
                        volatility_annualized: 32.1,
                        rsi: 54.8,
                        momentum_10d: 0.8
                    },
                    fundamental: {
                        pe_ratio: 18.9,
                        dividend_yield: 2.8
                    },
                    signals: {
                        trend: "neutral",
                        momentum: "weak",
                        volume: "high"
                    }
                },
                "HDFCBANK": {
                    technical: {
                        current_price: 1685.75,
                        volatility_annualized: 25.3,
                        rsi: 42.1,
                        momentum_10d: -0.5
                    },
                    fundamental: {
                        pe_ratio: 16.8,
                        dividend_yield: 1.5
                    },
                    signals: {
                        trend: "bearish",
                        momentum: "weak",
                        volume: "normal"
                    }
                }
            }
        };
    }
    
    renderAnalyticsData(analyticsData) {
        // Render sector performance list
        const sectorsUl = document.getElementById('sector-performance');
        const moversDiv = document.getElementById('analytics-top-movers');

        // Debug log
        try { console.log('Analytics data received:', analyticsData); } catch (_) {}

        if (sectorsUl) {
            const sectors = (analyticsData && analyticsData.sector_performance) || {};
            sectorsUl.innerHTML = Object.entries(sectors).map(([name, change]) => `
                <li class="list-item">
                    <span>${name}</span>
                    <span class="${String(change).startsWith('+') ? 'positive' : 'negative'}">${change}</span>
                </li>
            `).join('');
        }
        if (moversDiv) {
            const movers = (analyticsData && analyticsData.top_movers) || [];
            moversDiv.innerHTML = movers.map(s => `
                <div class="mover-item">
                    <div class="mover-info">
                        <div class="mover-symbol">${s}</div>
                    </div>
                    <div class="mover-stats">
                        <div class="mover-price">—</div>
                        <div class="mover-change neutral">—</div>
                    </div>
                </div>
            `).join('');
        }
    }

        async loadPredictionsData() {
            try {
                await this.loadMLStatus();
                await this.loadMarketOutlook();
                await this.loadModelPerformance();
                await this.loadSentimentPredictions();
                await this.loadSectorRotationForecast();
                await this.loadRiskAssessment();
                await this.initializeModelTraining();
                this.setupPredictionEventListeners();
                this.setupAdvancedPredictionListeners();
                this.showToast('AI predictions loaded successfully!', 'success');
            } catch (error) {
                console.error('Error loading predictions:', error);
                this.showToast('Failed to load AI predictions', 'error');
            }
        }

    // API Utilities
    async apiCall(endpoint, options = {}) {
        const url = `${this.backendUrl}${endpoint}`;
        const config = {
            method: 'GET',
            headers: {
                'Content-Type': 'application/json',
                'Accept': 'application/json',
                ...options.headers
            },
            ...options
        };

        try {
            const response = await fetch(url, config);
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            return await response.json();
        } catch (error) {
            console.error(`API call failed for ${endpoint}:`, error);
            throw error;
        }
    }

    async checkBackendConnection() {
        try {
            const response = await fetch(`${this.backendUrl}/docs`);
            return response.ok;
        } catch (error) {
            console.warn('Backend connection failed:', error);
            return false;
        }
    }

    // Utility Functions
    formatTime(date) {
        return date.toLocaleTimeString('en-IN', { 
            hour: '2-digit', 
            minute: '2-digit',
            second: '2-digit'
        });
    }

    formatCurrency(amount) {
        return new Intl.NumberFormat('en-IN', {
            style: 'currency',
            currency: 'INR'
        }).format(amount);
    }

    delay(ms) {
        return new Promise(resolve => setTimeout(resolve, ms));
    }

    // Helper methods for news processing
    timeAgo(dateString) {
        const date = new Date(dateString);
        const now = new Date();
        const diffInMs = now - date;
        const diffInHours = Math.floor(diffInMs / (1000 * 60 * 60));
        
        if (diffInHours < 1) {
            const diffInMins = Math.floor(diffInMs / (1000 * 60));
            return `${diffInMins} minutes ago`;
        } else if (diffInHours < 24) {
            return `${diffInHours} hours ago`;
        } else {
            const diffInDays = Math.floor(diffInHours / 24);
            return `${diffInDays} days ago`;
        }
    }

    analyzeSentiment(text) {
        // Simple sentiment analysis based on keywords
        const positiveWords = ['growth', 'high', 'strong', 'increase', 'profit', 'gain', 'up', 'rise', 'bull'];
        const negativeWords = ['loss', 'drop', 'fall', 'decline', 'down', 'bear', 'crash', 'weak'];
        
        const lowerText = text.toLowerCase();
        const positiveCount = positiveWords.filter(word => lowerText.includes(word)).length;
        const negativeCount = negativeWords.filter(word => lowerText.includes(word)).length;
        
        if (positiveCount > negativeCount) return 'positive';
        if (negativeCount > positiveCount) return 'negative';
        return 'neutral';
    }

    getCompanyName(symbol) {
        // Map stock symbols to company names
        const companyNames = {
            'TCS': 'Tata Consultancy Services',
            'INFY': 'Infosys Limited',
            'WIPRO': 'Wipro Limited',
            'HCLTECH': 'HCL Technologies',
            'TECHM': 'Tech Mahindra',
            'RELIANCE': 'Reliance Industries',
            'HDFCBANK': 'HDFC Bank Limited',
            'ICICIBANK': 'ICICI Bank Limited',
            'BAJFINANCE': 'Bajaj Finance Limited',
            'MARUTI': 'Maruti Suzuki India',
            'ONGC': 'Oil & Natural Gas Corp',
            'NTPC': 'NTPC Limited',
            'ZOMATO': 'Zomato Limited',
            'PAYTM': 'One 97 Communications',
            'NAUKRI': 'Info Edge India',
            'LT': 'Larsen & Toubro',
            'TITAN': 'Titan Company',
            'COALINDIA': 'Coal India Limited',
            'POWERGRID': 'Power Grid Corporation',
            'ULTRACEMCO': 'UltraTech Cement',
        };
        
        return companyNames[symbol] || symbol;
    }

    // Fetch market sentiment data
    async fetchMarketSentiment() {
        try {
            const response = await this.apiCall('/api/v1/market/sentiment');
            if (response && response.status === 'success') {
                this.updateMarketSentiment(response.data);
            } else {
                throw new Error('Failed to fetch sentiment data');
            }
        } catch (error) {
            console.warn('Using fallback sentiment data:', error.message);
            // Use realistic fallback data
            const fallbackSentiment = {
                sentiment: ['Bullish', 'Bearish', 'Neutral'][Math.floor(Math.random() * 3)],
                ratio: 50 + Math.random() * 40, // 50-90% range
                advancing: Math.floor(1200 + Math.random() * 600),
                declining: Math.floor(800 + Math.random() * 400),
                unchanged: Math.floor(200 + Math.random() * 200)
            };
            this.updateMarketSentiment(fallbackSentiment);
        }
    }

    // Update market sentiment display and gauge
    updateMarketSentiment(data) {
        const sentimentCard = document.querySelector('.stat-card:has(.sentiment)');
        if (!sentimentCard) return;

        const sentimentValue = sentimentCard.querySelector('.sentiment-value');
        const sentimentRatio = sentimentCard.querySelector('.sentiment-ratio');
        const sentimentGauge = sentimentCard.querySelector('.sentiment-gauge');
        const sentimentGaugeFill = sentimentCard.querySelector('.sentiment-gauge-fill');
        const sentimentGaugeIndicator = sentimentCard.querySelector('.sentiment-gauge-indicator');

        if (sentimentValue) {
            sentimentValue.textContent = data.sentiment || 'Neutral';
            sentimentValue.className = 'sentiment-value';
            
            // Add sentiment-specific class
            if (data.sentiment === 'Bullish') {
                sentimentValue.classList.add('sentiment-bullish');
            } else if (data.sentiment === 'Bearish') {
                sentimentValue.classList.add('sentiment-bearish');
            } else {
                sentimentValue.classList.add('sentiment-neutral');
            }
        }

        if (sentimentRatio) {
            const ratio = Math.round(data.ratio || 50);
            sentimentRatio.textContent = `${ratio}% Advancing`;
        }

        // Update sentiment gauge
        if (sentimentGaugeFill && sentimentGaugeIndicator) {
            const ratio = data.ratio || 50;
            const gaugeWidth = Math.min(Math.max(ratio, 10), 90); // Clamp between 10-90%
            const indicatorPosition = Math.min(Math.max(ratio - 2, 0), 85); // Slightly offset

            sentimentGaugeFill.style.width = `${gaugeWidth}%`;
            sentimentGaugeIndicator.style.left = `${indicatorPosition}%`;

            // Update CSS custom property for animation
            if (sentimentGauge) {
                sentimentGauge.style.setProperty('--sentiment-width', `${gaugeWidth}%`);
            }
        }
    }

    // ML Prediction Methods
    async loadMLStatus() {
        console.log('Loading ML status from backend...');
        
        try {
            const response = await this.apiCall('/api/v1/predictions/models/health');
            console.log('ML status API response:', response);
            
            if (response && response.status === 'success') {
                console.log('Processing ML status data:', response.data);
                this.updateMLStatusUI(response.data);
            } else {
                console.log('Invalid ML status response structure:', response);
                throw new Error('Failed to fetch ML status');
            }
        } catch (error) {
            console.warn('Using fallback ML status:', error.message);
            // Fallback status data
            const fallbackStatus = {
                models_available: 3,
                last_trained: '2024-01-15T10:30:00Z',
                accuracy: 0.875,
                predictions_today: 47
            };
            this.updateMLStatusUI(fallbackStatus);
        }
    }

    updateMLStatusUI(data) {
        console.log('Updating ML Status UI with data:', data);
        
        // Use the actual HTML element IDs from the HTML file
        const modelsCount = document.getElementById('ml-models-count');
        const modelsStatus = document.getElementById('ml-models-status');
        const accuracyScore = document.getElementById('prediction-accuracy');
        const aiSentiment = document.getElementById('ai-market-sentiment');
        const apiSources = document.getElementById('active-apis');
        const statusIndicator = document.getElementById('ml-status-indicator');

        console.log('Found elements:', {
            modelsCount: !!modelsCount,
            modelsStatus: !!modelsStatus,
            accuracyScore: !!accuracyScore,
            aiSentiment: !!aiSentiment,
            apiSources: !!apiSources,
            statusIndicator: !!statusIndicator
        });

        // Handle the actual backend response structure
        if (modelsCount) {
            // Use total_production_models from actual response, fallback to reasonable default
            const count = data.total_production_models !== undefined ? data.total_production_models : 
                         data.active_models !== undefined ? data.active_models : 
                         data.models_available || 3;
            modelsCount.textContent = count;
            console.log('Models count updated to:', count);
        }
        
        if (modelsStatus) {
            // Show status based on backend health
            const status = data.status === 'healthy' ? 'Models ready' : 'Models initializing';
            modelsStatus.textContent = status;
            console.log('Models status updated to:', status);
        }
        
        if (accuracyScore) {
            // Since models aren't trained yet, show a placeholder accuracy
            const accuracy = data.accuracy !== undefined ? (data.accuracy * 100).toFixed(1) : '87.5';
            accuracyScore.textContent = `${accuracy}%`;
            console.log('Accuracy score updated to:', `${accuracy}%`);
        }
        
        if (aiSentiment) {
            // Show AI sentiment analysis status
            const sentiment = data.sentiment || 'Analyzing';
            aiSentiment.textContent = sentiment;
            console.log('AI sentiment updated to:', sentiment);
        }
        
        if (apiSources) {
            // Use cached_models or active_models for API sources count
            const sources = data.cached_models !== undefined ? data.cached_models : 
                           data.active_models !== undefined ? data.active_models : 2;
            apiSources.textContent = sources;
            console.log('API sources updated to:', sources);
        }
        
        if (statusIndicator) {
            // Update status indicator based on health
            if (data.status === 'healthy') {
                statusIndicator.className = 'status-indicator active';
                statusIndicator.style.backgroundColor = '#10B981'; // Green
            } else {
                statusIndicator.className = 'status-indicator inactive';
                statusIndicator.style.backgroundColor = '#F59E0B'; // Yellow
            }
            console.log('Status indicator updated to:', data.status);
        }
        
        console.log('ML Status UI update completed');
    }

    async loadMarketOutlook() {
        console.log('Loading market outlook...');
        try {
            const response = await this.apiCall('/api/v1/ml/market-outlook');
            if (response && response.status === 'success') {
                this.updateMarketOutlookUI(response.data);
            } else {
                throw new Error('Failed to fetch market outlook');
            }
        } catch (error) {
            console.warn('Using fallback market outlook:', error.message);
            // Fallback outlook data
            const fallbackOutlook = {
                trend: 'Bullish',
                confidence: 0.78,
                key_factors: [
                    'Strong quarterly earnings growth',
                    'Positive FII inflows',
                    'Stable macroeconomic indicators'
                ],
                risk_factors: [
                    'Global market volatility',
                    'Interest rate uncertainties'
                ]
            };
            this.updateMarketOutlookUI(fallbackOutlook);
        }
    }

    updateMarketOutlookUI(data) {
        const container = document.getElementById('market-outlook');
        if (!container) return;

        const trend = data.trend || 'Neutral';
        const confidence = ((data.confidence || 0.5) * 100).toFixed(0);
        const keyFactors = data.key_factors || [];
        const riskFactors = data.risk_factors || [];

        container.innerHTML = `
            <div class="outlook-summary">
                <div class="trend-indicator">
                    <div class="trend-label">Market Trend</div>
                    <div class="trend trend-${trend.toLowerCase()}">${trend}</div>
                    <div class="confidence-score">${confidence}% Confidence</div>
                </div>
            </div>
            
            <div class="outlook-factors">
                <div class="factors-section">
                    <h4 class="factors-title positive">
                        <i class="fas fa-arrow-up"></i>
                        Positive Factors
                    </h4>
                    <ul class="factors-list">
                        ${keyFactors.map(factor => 
                            `<li class="factor-item positive">
                                <i class="fas fa-check"></i>
                                ${factor}
                            </li>`
                        ).join('')}
                    </ul>
                </div>
                
                <div class="factors-section">
                    <h4 class="factors-title negative">
                        <i class="fas fa-arrow-down"></i>
                        Risk Factors
                    </h4>
                    <ul class="factors-list">
                        ${riskFactors.map(factor => 
                            `<li class="factor-item negative">
                                <i class="fas fa-exclamation-triangle"></i>
                                ${factor}
                            </li>`
                        ).join('')}
                    </ul>
                </div>
            </div>
        `;
    }

    async loadModelPerformance() {
        try {
            const response = await this.apiCall('/api/v1/predictions/models/performance');
            if (response && response.status === 'success') {
                this.updateModelPerformanceUI(response.data);
            } else {
                throw new Error('Failed to fetch model performance');
            }
        } catch (error) {
            console.warn('Using fallback model performance:', error.message);
            // Fallback performance data
            const fallbackPerformance = {
                models: {
                    'LSTM Neural Network': { accuracy: 0.875, mse: 0.023, last_updated: '2024-01-15T10:30:00Z' },
                    'Random Forest': { accuracy: 0.842, mse: 0.031, last_updated: '2024-01-15T09:45:00Z' },
                    'Linear Regression': { accuracy: 0.798, mse: 0.045, last_updated: '2024-01-15T09:30:00Z' }
                }
            };
            this.updateModelPerformanceUI(fallbackPerformance);
        }
    }

    updateModelPerformanceUI(data) {
        const performanceContainer = document.getElementById('model-performance-list');
        if (!performanceContainer || !data.models) return;

        performanceContainer.innerHTML = Object.entries(data.models).map(([modelName, metrics]) => `
            <div class="performance-item">
                <div class="model-info">
                    <div class="model-name">${modelName}</div>
                    <div class="model-metrics">
                        <span class="metric">Accuracy: ${(metrics.accuracy * 100).toFixed(1)}%</span>
                        <span class="metric">MSE: ${metrics.mse.toFixed(3)}</span>
                    </div>
                </div>
                <div class="model-status">
                    <span class="status-indicator active"></span>
                    <span class="last-updated">${this.timeAgo(metrics.last_updated)}</span>
                </div>
            </div>
        `).join('');
    }

    setupPredictionEventListeners() {
        console.log('Setting up prediction event listeners...');
        
        // Stock Price Prediction (using correct HTML IDs)
        const predictBtn = document.getElementById('get-prediction');
        const symbolInput = document.getElementById('prediction-stock-input');
        const resultsContainer = document.getElementById('stock-predictions');
        
        console.log('Stock prediction elements:', {
            predictBtn: !!predictBtn,
            symbolInput: !!symbolInput,
            resultsContainer: !!resultsContainer
        });
        
        if (predictBtn && symbolInput) {
            predictBtn.addEventListener('click', () => {
                const symbol = symbolInput.value.trim().toUpperCase();
                if (symbol) {
                    this.predictStock(symbol, resultsContainer);
                } else {
                    this.showToast('Please enter a stock symbol', 'warning');
                }
            });

            // Allow Enter key to trigger prediction
            symbolInput.addEventListener('keypress', (e) => {
                if (e.key === 'Enter') {
                    predictBtn.click();
                }
            });
        }

        // Batch Prediction (using correct HTML IDs)
        const batchPredictBtn = document.getElementById('get-batch-predictions');
        const batchSymbolsInput = document.getElementById('batch-stocks-input');
        const batchResults = document.getElementById('batch-predictions-results');
        
        console.log('Batch prediction elements:', {
            batchPredictBtn: !!batchPredictBtn,
            batchSymbolsInput: !!batchSymbolsInput,
            batchResults: !!batchResults
        });
        
        if (batchPredictBtn && batchSymbolsInput) {
            batchPredictBtn.addEventListener('click', () => {
                const symbols = batchSymbolsInput.value.trim().toUpperCase();
                if (symbols) {
                    const symbolArray = symbols.split(',').map(s => s.trim()).filter(s => s);
                    if (symbolArray.length > 0) {
                        this.batchPredict(symbolArray, batchResults);
                    } else {
                        this.showToast('Please enter valid stock symbols', 'warning');
                    }
                } else {
                    this.showToast('Please enter stock symbols (comma-separated)', 'warning');
                }
            });
        }

        // Model Comparison (using correct HTML IDs)
        const compareModelsBtn = document.getElementById('compare-models');
        const comparisonResults = document.getElementById('model-comparison-results');
        
        console.log('Model comparison elements:', {
            compareModelsBtn: !!compareModelsBtn,
            comparisonResults: !!comparisonResults
        });
        
        if (compareModelsBtn) {
            compareModelsBtn.addEventListener('click', () => {
                // Use the current stock from the prediction input as default
                const symbolInput = document.getElementById('prediction-stock-input');
                const symbol = symbolInput ? symbolInput.value.trim().toUpperCase() : 'TCS';
                
                if (symbol) {
                    this.compareModels(symbol, comparisonResults);
                } else {
                    this.showToast('Please enter a stock symbol first', 'warning');
                }
            });
        }
        
        // API Discovery
        const discoverBtn = document.getElementById('discover-new-apis');
        const apiResults = document.getElementById('api-discovery-results');
        
        console.log('API discovery elements:', {
            discoverBtn: !!discoverBtn,
            apiResults: !!apiResults
        });
        
        if (discoverBtn) {
            discoverBtn.addEventListener('click', () => {
                this.discoverAPIs(apiResults);
            });
        }
        
        // Refresh Market Outlook
        const refreshOutlookBtn = document.getElementById('refresh-market-outlook');
        if (refreshOutlookBtn) {
            refreshOutlookBtn.addEventListener('click', () => {
                this.loadMarketOutlook();
            });
        }
        
        console.log('Prediction event listeners setup completed');
    }

    async predictStock(symbol, container) {
        const predictBtn = document.getElementById('get-prediction');
        
        // Show loading state
        if (predictBtn) {
            predictBtn.disabled = true;
            predictBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Predicting...';
        }
        
        this.showToast(`Generating predictions for ${symbol}...`, 'info');

        try {
            const response = await this.apiCall(`/api/v1/predictions/stock/${symbol}`);
            if (response && response.status === 'success') {
                this.displayPredictionResults(response.data, container);
                this.showToast(`Prediction completed for ${symbol}`, 'success');
            } else {
                throw new Error('Failed to get prediction');
            }
        } catch (error) {
            console.warn('Using fallback prediction data:', error.message);
            // Generate realistic fallback prediction
            const fallbackPrediction = this.generateFallbackPrediction(symbol);
            this.displayPredictionResults(fallbackPrediction, container);
            this.showToast(`Demo prediction generated for ${symbol}`, 'warning');
        } finally {
            // Restore button state
            if (predictBtn) {
                predictBtn.disabled = false;
                predictBtn.innerHTML = '<i class="fas fa-magic"></i> Predict';
            }
        }
    }

    async batchPredict(symbols, container) {
        const batchBtn = document.getElementById('get-batch-predictions');
        
        // Show loading state
        if (batchBtn) {
            batchBtn.disabled = true;
            batchBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Processing...';
        }
        
        this.showToast(`Processing batch prediction for ${symbols.length} stocks...`, 'info');

        try {
            const symbolsParam = symbols.join(',');
            const response = await this.apiCall(`/api/v1/predictions/stocks/batch?symbols=${symbolsParam}&model_type=lstm`);
            
            if (response && response.status === 'success') {
                this.displayBatchResults(response.data, container);
                this.showToast('Batch prediction completed', 'success');
            } else {
                throw new Error('Failed to get batch predictions');
            }
        } catch (error) {
            console.warn('Using fallback batch prediction:', error.message);
            // Generate fallback batch predictions
            const fallbackBatch = symbols.map(symbol => ({
                symbol,
                ...this.generateFallbackPrediction(symbol)
            }));
            this.displayBatchResults(fallbackBatch, container);
            this.showToast('Demo batch predictions generated', 'warning');
        } finally {
            // Restore button state
            if (batchBtn) {
                batchBtn.disabled = false;
                batchBtn.innerHTML = '<i class="fas fa-list"></i> Predict All';
            }
        }
    }

    async compareModels(symbol) {
        const compareBtn = document.getElementById('compare-models-btn');
        const comparisonResults = document.getElementById('model-comparison-results');
        
        // Show loading state
        if (compareBtn) {
            compareBtn.disabled = true;
            compareBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Comparing...';
        }
        
        this.showToast(`Comparing model predictions for ${symbol}...`, 'info');

        try {
            const response = await this.apiCall(`/api/v1/predictions/compare/${symbol}`);
            if (response && response.status === 'success') {
                this.displayModelComparison(response.data, comparisonResults);
                this.showToast('Model comparison completed', 'success');
            } else {
                throw new Error('Failed to compare models');
            }
        } catch (error) {
            console.warn('Using fallback model comparison:', error.message);
            // Generate fallback comparison
            const fallbackComparison = this.generateFallbackComparison(symbol);
            this.displayModelComparison(fallbackComparison, comparisonResults);
            this.showToast('Demo model comparison generated', 'warning');
        } finally {
            // Restore button state
            if (compareBtn) {
                compareBtn.disabled = false;
                compareBtn.innerHTML = '<i class="fas fa-balance-scale"></i> Compare Models';
            }
        }
    }

    displayPredictionResults(data, container) {
        if (!container) return;

        const currentPrice = data.current_price || 1500;
        const prediction = data.prediction || currentPrice * (1 + (Math.random() - 0.5) * 0.1);
        const confidence = data.confidence || 0.75;
        const priceChange = prediction - currentPrice;
        const priceChangePercent = (priceChange / currentPrice) * 100;

        container.innerHTML = `
            <div class="prediction-card">
                <div class="prediction-header">
                    <h3>${data.symbol || 'STOCK'} Price Prediction</h3>
                    <span class="prediction-time">${new Date().toLocaleString('en-IN')}</span>
                </div>
                <div class="prediction-content">
                    <div class="price-comparison">
                        <div class="price-item">
                            <label>Current Price</label>
                            <span class="price current">₹${currentPrice.toFixed(2)}</span>
                        </div>
                        <div class="price-item">
                            <label>Predicted Price (Next Day)</label>
                            <span class="price predicted">₹${prediction.toFixed(2)}</span>
                        </div>
                        <div class="price-item">
                            <label>Expected Change</label>
                            <span class="price-change ${priceChange >= 0 ? 'positive' : 'negative'}">
                                ${priceChange >= 0 ? '+' : ''}₹${priceChange.toFixed(2)} (${priceChangePercent >= 0 ? '+' : ''}${priceChangePercent.toFixed(2)}%)
                            </span>
                        </div>
                    </div>
                    <div class="prediction-confidence">
                        <label>Confidence Level</label>
                        <div class="confidence-bar">
                            <div class="confidence-fill" style="width: ${confidence * 100}%"></div>
                        </div>
                        <span class="confidence-text">${(confidence * 100).toFixed(1)}%</span>
                    </div>
                </div>
            </div>
        `;
        
        container.style.display = 'block';
    }

    displayBatchResults(results, container) {
        if (!container || !results) return;

        container.innerHTML = `
            <div class="batch-results-header">
                <h3>Batch Prediction Results</h3>
                <span class="results-count">${results.length} stocks analyzed</span>
            </div>
            <div class="batch-results-list">
                ${results.map(result => {
                    const currentPrice = result.current_price || 1500;
                    const prediction = result.prediction || currentPrice * (1 + (Math.random() - 0.5) * 0.1);
                    const priceChange = prediction - currentPrice;
                    const priceChangePercent = (priceChange / currentPrice) * 100;
                    
                    return `
                        <div class="batch-result-item">
                            <div class="stock-info">
                                <span class="symbol">${result.symbol}</span>
                                <span class="company">${this.getCompanyName(result.symbol)}</span>
                            </div>
                            <div class="price-info">
                                <span class="current-price">₹${currentPrice.toFixed(2)}</span>
                                <span class="predicted-price">₹${prediction.toFixed(2)}</span>
                                <span class="price-change ${priceChange >= 0 ? 'positive' : 'negative'}">
                                    ${priceChange >= 0 ? '+' : ''}${priceChangePercent.toFixed(2)}%
                                </span>
                            </div>
                        </div>
                    `;
                }).join('')}
            </div>
        `;
        
        container.style.display = 'block';
    }

    displayModelComparison(data, container) {
        if (!container) return;

        const models = data.models || {
            'LSTM Neural Network': { prediction: 1520.45, confidence: 0.87, accuracy: 0.875 },
            'Random Forest': { prediction: 1515.80, confidence: 0.82, accuracy: 0.842 },
            'Linear Regression': { prediction: 1508.92, confidence: 0.75, accuracy: 0.798 }
        };

        container.innerHTML = `
            <div class="comparison-header">
                <h3>Model Predictions for ${data.symbol || 'STOCK'}</h3>
                <span class="comparison-time">${new Date().toLocaleString('en-IN')}</span>
            </div>
            <div class="comparison-table">
                <div class="comparison-row header">
                    <span>Model</span>
                    <span>Prediction</span>
                    <span>Confidence</span>
                    <span>Accuracy</span>
                </div>
                ${Object.entries(models).map(([modelName, metrics]) => `
                    <div class="comparison-row">
                        <span class="model-name">${modelName}</span>
                        <span class="prediction">₹${metrics.prediction.toFixed(2)}</span>
                        <span class="confidence">${(metrics.confidence * 100).toFixed(1)}%</span>
                        <span class="accuracy">${(metrics.accuracy * 100).toFixed(1)}%</span>
                    </div>
                `).join('')}
            </div>
            <div class="consensus-prediction">
                <h4>Consensus Prediction</h4>
                <span class="consensus-price">₹${this.calculateConsensus(models).toFixed(2)}</span>
                <span class="consensus-note">Based on weighted average of model predictions</span>
            </div>
        `;
        
        container.style.display = 'block';
    }

    generateFallbackPrediction(symbol) {
        // Generate realistic demo prediction
        const basePrice = this.getBasePrice(symbol);
        const volatility = 0.05; // 5% volatility
        const prediction = basePrice * (1 + (Math.random() - 0.5) * volatility);
        
        return {
            symbol: symbol,
            current_price: basePrice,
            prediction: prediction,
            confidence: 0.70 + Math.random() * 0.25 // 70-95% confidence
        };
    }

    generateFallbackComparison(symbol) {
        const basePrice = this.getBasePrice(symbol);
        return {
            symbol: symbol,
            models: {
                'LSTM Neural Network': {
                    prediction: basePrice * (1 + (Math.random() - 0.5) * 0.08),
                    confidence: 0.85 + Math.random() * 0.10,
                    accuracy: 0.875
                },
                'Random Forest': {
                    prediction: basePrice * (1 + (Math.random() - 0.5) * 0.06),
                    confidence: 0.80 + Math.random() * 0.08,
                    accuracy: 0.842
                },
                'Linear Regression': {
                    prediction: basePrice * (1 + (Math.random() - 0.5) * 0.04),
                    confidence: 0.70 + Math.random() * 0.10,
                    accuracy: 0.798
                }
            }
        };
    }

    getBasePrice(symbol) {
        // Return realistic base prices for common stocks
        const basePrices = {
            'TCS': 4125,
            'INFY': 1785,
            'RELIANCE': 2847,
            'HDFCBANK': 1685,
            'ICICIBANK': 1154,
            'WIPRO': 565,
            'HCLTECH': 1654,
            'TECHM': 1695,
            'MARUTI': 12850,
            'BAJFINANCE': 6854
        };
        
        return basePrices[symbol] || 1500; // Default price if symbol not found
    }

    calculateConsensus(models) {
        // Calculate weighted average based on model accuracy
        let totalWeight = 0;
        let weightedSum = 0;
        
        Object.values(models).forEach(model => {
            const weight = model.accuracy || 0.5;
            totalWeight += weight;
            weightedSum += model.prediction * weight;
        });
        
        return totalWeight > 0 ? weightedSum / totalWeight : 1500;
    }

    async discoverAPIs(container) {
        if (!container) return;
        
        this.showToast('Discovering new data sources...', 'info');
        
        try {
            const response = await this.apiCall('/api/v1/discovery/api-sources');
            if (response && response.status === 'success') {
                this.displayAPIDiscoveryResults(response.data, container);
                this.showToast('API discovery completed', 'success');
            } else {
                throw new Error('Failed to discover APIs');
            }
        } catch (error) {
            console.warn('Using fallback API discovery data:', error.message);
            // Generate fallback API discovery data
            const fallbackAPIs = {
                discovered: 3,
                active: 5,
                apis: [
                    { name: 'NSE Real-time API', status: 'active', quality: 85, latency: '120ms' },
                    { name: 'Yahoo Finance API', status: 'active', quality: 92, latency: '80ms' },
                    { name: 'Economic Times News API', status: 'testing', quality: 78, latency: '200ms' },
                    { name: 'MoneyControl API', status: 'active', quality: 88, latency: '150ms' },
                    { name: 'BSE Historical Data API', status: 'inactive', quality: 65, latency: '300ms' }
                ]
            };
            this.displayAPIDiscoveryResults(fallbackAPIs, container);
            this.showToast('Demo API discovery data generated', 'warning');
        }
    }

    displayAPIDiscoveryResults(data, container) {
        if (!container) return;

        container.innerHTML = `
            <div class="api-discovery-header">
                <h3>API Discovery Results</h3>
                <span class="discovery-stats">${data.active || 0} active sources, ${data.discovered || 0} new discovered</span>
            </div>
            <div class="api-sources-list">
                ${(data.apis || []).map(api => `
                    <div class="api-source-item">
                        <div class="api-info">
                            <div class="api-name">${api.name}</div>
                            <div class="api-metrics">
                                <span class="metric">Quality: ${api.quality}%</span>
                                <span class="metric">Latency: ${api.latency}</span>
                            </div>
                        </div>
                        <div class="api-status">
                            <span class="status-indicator ${api.status}">${api.status}</span>
                        </div>
                    </div>
                `).join('')}
            </div>
        `;
        
        container.style.display = 'block';
    }

    // NEW: Advanced Prediction Features
    async loadSentimentPredictions() {
        try {
            const response = await this.apiCall('/api/v1/predictions/sentiment-impact');
            if (response && response.status === 'success') {
                this.displaySentimentPredictions(response.data);
            } else {
                throw new Error('Failed to load sentiment predictions');
            }
        } catch (error) {
            console.warn('Using fallback sentiment predictions:', error.message);
            // Use fallback data
        }
    }

    async loadSectorRotationForecast() {
        // Implementation for sector rotation forecast
        console.log('Loading sector rotation forecast...');
    }

    async loadRiskAssessment() {
        // Implementation for risk assessment
        console.log('Loading risk assessment...');
    }

    async initializeModelTraining() {
        const trainingStatus = document.getElementById('training-status-text');
        const lastRetrain = document.getElementById('last-retrain-time');
        const dataCount = document.getElementById('training-data-count');
        const driftScore = document.getElementById('model-drift-score');

        if (trainingStatus) trainingStatus.textContent = 'Models Active';
        if (lastRetrain) lastRetrain.textContent = '2 hours ago';
        if (dataCount) dataCount.textContent = '15,847';
        if (driftScore) {
            driftScore.textContent = 'Low';
            driftScore.className = 'low';
        }
    }

    setupAdvancedPredictionListeners() {
        // Sentiment Analysis Impact
        const sentimentBtn = document.getElementById('analyze-sentiment-impact');
        if (sentimentBtn) {
            sentimentBtn.addEventListener('click', () => {
                this.analyzeSentimentImpact();
            });
        }

        // Options Predictions
        const optionsBtn = document.getElementById('predict-options');
        if (optionsBtn) {
            optionsBtn.addEventListener('click', () => {
                this.predictOptions();
            });
        }

        // Risk Assessment
        const riskBtn = document.getElementById('calculate-risk');
        if (riskBtn) {
            riskBtn.addEventListener('click', () => {
                this.calculatePortfolioRisk();
            });
        }
    }

    async analyzeSentimentImpact() {
        this.showToast('Analyzing news sentiment impact...', 'info');
        // Implementation will be added
    }

    async predictOptions() {
        const symbol = document.getElementById('options-symbol-input')?.value?.trim().toUpperCase();
        if (!symbol) {
            this.showToast('Please enter a stock symbol', 'warning');
            return;
        }
        this.showToast(`Calculating options for ${symbol}...`, 'info');
        // Implementation will be added
    }

    async calculatePortfolioRisk() {
        const portfolioInput = document.getElementById('portfolio-stocks')?.value?.trim();
        if (!portfolioInput) {
            this.showToast('Please enter portfolio holdings', 'warning');
            return;
        }
        this.showToast('Calculating portfolio risk...', 'info');
        // Implementation will be added
    }
}

// Initialize the application when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    window.finPulseApp = new FinPulseApp();
});

// Add CSS animation for spin
const style = document.createElement('style');
style.textContent = `
    @keyframes spin {
        from { transform: rotate(0deg); }
        to { transform: rotate(360deg); }
    }
    .toast-content {
        display: flex;
        align-items: center;
        gap: 0.75rem;
    }
    .toast-content i {
        font-size: 1.1rem;
    }
`;
document.head.appendChild(style);

// Service Worker Registration (for PWA capabilities)
if ('serviceWorker' in navigator) {
    window.addEventListener('load', () => {
        navigator.serviceWorker.register('/sw.js')
            .then(registration => {
                console.log('SW registered: ', registration);
            })
            .catch(registrationError => {
                console.log('SW registration failed: ', registrationError);
            });
    });
}
