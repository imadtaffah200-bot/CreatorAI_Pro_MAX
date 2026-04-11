/**
 * CreatorAI Pro MAX 10X - Frontend JavaScript
 * Handles all client-side functionality
 */

// ============================================
// Configuration
// ============================================
const CONFIG = {
    API_BASE: window.location.origin,
    DEBOUNCE_DELAY: 300,
    TOAST_DURATION: 5000,
    CHART_COLORS: {
        primary: '#6c5ce7',
        secondary: '#00cec9',
        accent: '#fd79a8',
        success: '#00ff88',
        warning: '#ffc107',
        danger: '#ff6b6b',
        grid: 'rgba(255, 255, 255, 0.05)'
    }
};

// ============================================
// Utility Functions
// ============================================
const Utils = {
    // Debounce function
    debounce(func, wait) {
        let timeout;
        return function executedFunction(...args) {
            const later = () => {
                clearTimeout(timeout);
                func(...args);
            };
            clearTimeout(timeout);
            timeout = setTimeout(later, wait);
        };
    },

    // Format number with commas
    formatNumber(num) {
        if (num === null || num === undefined) return '0';
        return num.toString().replace(/\B(?=(\d{3})+(?!\d))/g, ',');
    },

    // Format percentage
    formatPercent(value, decimals = 1) {
        if (value === null || value === undefined) return '0%';
        return `${value.toFixed(decimals)}%`;
    },

    // Format date
    formatDate(dateString) {
        if (!dateString) return 'N/A';
        const date = new Date(dateString);
        return date.toLocaleDateString('en-US', {
            year: 'numeric',
            month: 'short',
            day: 'numeric'
        });
    },

    // Format relative time
    formatRelativeTime(dateString) {
        if (!dateString) return 'N/A';
        const date = new Date(dateString);
        const now = new Date();
        const diff = now - date;

        const minutes = Math.floor(diff / 60000);
        const hours = Math.floor(diff / 3600000);
        const days = Math.floor(diff / 86400000);

        if (minutes < 1) return 'Just now';
        if (minutes < 60) return `${minutes}m ago`;
        if (hours < 24) return `${hours}h ago`;
        if (days < 7) return `${days}d ago`;
        return formatDate(dateString);
    },

    // Escape HTML
    escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    },

    // Copy to clipboard
    async copyToClipboard(text) {
        try {
            await navigator.clipboard.writeText(text);
            Toast.success('Copied to clipboard!');
            return true;
        } catch (err) {
            console.error('Failed to copy:', err);
            Toast.error('Failed to copy');
            return false;
        }
    },

    // Validate YouTube URL
    isValidYouTubeUrl(url) {
        const patterns = [
            /^(https?:\/\/)?(www\.)?youtube\.com\/watch\?v=[\w-]+/,
            /^(https?:\/\/)?(www\.)?youtu\.be\/[\w-]+/,
            /^(https?:\/\/)?(www\.)?youtube\.com\/channel\/UC[\w-]+/,
            /^(https?:\/\/)?(www\.)?youtube\.com\/@[\w-]+/
        ];
        return patterns.some(pattern => pattern.test(url));
    },

    // Extract YouTube video ID
    extractVideoId(url) {
        const patterns = [
            /(?:youtube\.com\/watch\?v=|youtu\.be\/|youtube\.com\/embed\/)([a-zA-Z0-9_-]{11})/,
            /youtube\.com\/shorts\/([a-zA-Z0-9_-]{11})/
        ];
        for (const pattern of patterns) {
            const match = url.match(pattern);
            if (match) return match[1];
        }
        return null;
    },

    // Generate random ID
    generateId() {
        return Math.random().toString(36).substring(2, 9);
    }
};

// ============================================
// Toast Notifications
// ============================================
const Toast = {
    container: null,

    init() {
        if (!this.container) {
            this.container = document.createElement('div');
            this.container.className = 'toast-container';
            this.container.style.cssText = `
                position: fixed;
                top: 20px;
                right: 20px;
                z-index: 10000;
                display: flex;
                flex-direction: column;
                gap: 10px;
            `;
            document.body.appendChild(this.container);
        }
    },

    show(message, type = 'info', duration = CONFIG.TOAST_DURATION) {
        this.init();

        const toast = document.createElement('div');
        const colors = {
            success: { bg: 'rgba(0, 255, 136, 0.1)', border: 'rgba(0, 255, 136, 0.3)', icon: '✓' },
            error: { bg: 'rgba(255, 107, 107, 0.1)', border: 'rgba(255, 107, 107, 0.3)', icon: '✕' },
            warning: { bg: 'rgba(255, 193, 7, 0.1)', border: 'rgba(255, 193, 7, 0.3)', icon: '⚠' },
            info: { bg: 'rgba(100, 181, 246, 0.1)', border: 'rgba(100, 181, 246, 0.3)', icon: 'ℹ' }
        };

        const color = colors[type] || colors.info;

        toast.style.cssText = `
            background: ${color.bg};
            border: 1px solid ${color.border};
            border-radius: 12px;
            padding: 16px 20px;
            color: #fff;
            display: flex;
            align-items: center;
            gap: 12px;
            animation: slideIn 0.3s ease;
            backdrop-filter: blur(10px);
            min-width: 300px;
            max-width: 400px;
        `;

        toast.innerHTML = `
            <span style="
                width: 24px;
                height: 24px;
                border-radius: 50%;
                background: ${color.border};
                display: flex;
                align-items: center;
                justify-content: center;
                font-size: 14px;
                flex-shrink: 0;
            ">${color.icon}</span>
            <span style="flex: 1;">${Utils.escapeHtml(message)}</span>
            <button onclick="this.parentElement.remove()" style="
                background: none;
                border: none;
                color: rgba(255,255,255,0.5);
                cursor: pointer;
                font-size: 18px;
                padding: 0;
                line-height: 1;
            ">×</button>
        `;

        this.container.appendChild(toast);

        setTimeout(() => {
            toast.style.animation = 'fadeOut 0.3s ease forwards';
            setTimeout(() => toast.remove(), 300);
        }, duration);
    },

    success(message) { this.show(message, 'success'); },
    error(message) { this.show(message, 'error'); },
    warning(message) { this.show(message, 'warning'); },
    info(message) { this.show(message, 'info'); }
};

// Add animation styles
const styleSheet = document.createElement('style');
styleSheet.textContent = `
    @keyframes slideIn {
        from { transform: translateX(100%); opacity: 0; }
        to { transform: translateX(0); opacity: 1; }
    }
    @keyframes fadeOut {
        from { opacity: 1; }
        to { opacity: 0; }
    }
`;
document.head.appendChild(styleSheet);

// ============================================
// API Client
// ============================================
const API = {
    async request(endpoint, options = {}) {
        const url = `${CONFIG.API_BASE}${endpoint}`;
        const config = {
            headers: {
                'Content-Type': 'application/json',
                ...options.headers
            },
            ...options
        };

        if (config.body && typeof config.body === 'object') {
            config.body = JSON.stringify(config.body);
        }

        try {
            const response = await fetch(url, config);
            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.error || 'Request failed');
            }

            return data;
        } catch (error) {
            console.error('API Error:', error);
            throw error;
        }
    },

    get(endpoint) {
        return this.request(endpoint, { method: 'GET' });
    },

    post(endpoint, body) {
        return this.request(endpoint, { method: 'POST', body });
    },

    // API endpoints
    analyzeChannel(channelId, channelUrl) {
        return this.post('/api/analyze-channel', { channel_id: channelId, channel_url: channelUrl });
    },

    analyzeVideo(videoId, videoUrl) {
        return this.post('/api/analyze-video', { video_id: videoId, video_url: videoUrl });
    },

    getTrendingTopics(category = 'all') {
        return this.get(`/api/trending-topics?category=${category}`);
    },

    generateTitles(topic, niche = '') {
        return this.post('/api/generate-title', { topic, niche });
    },

    competitorAnalysis(channels) {
        return this.post('/api/competitor-analysis', { channels });
    },

    calculateViralScore(type, identifier) {
        return this.post('/api/viral-score', { type, identifier });
    },

    getMonetizationStrategy(channelId) {
        return this.post('/api/monetization-strategy', { channel_id: channelId });
    },

    getGrowthStrategy(channelId, goals = []) {
        return this.post('/api/growth-strategy', { channel_id: channelId, goals });
    },

    getHistory() {
        return this.get('/api/history');
    },

    getAnalysis(id) {
        return this.get(`/api/analytics/${id}`);
    }
};

// ============================================
// Chart Manager
// ============================================
const Charts = {
    instances: {},

    create(type, canvasId, data, options = {}) {
        const ctx = document.getElementById(canvasId);
        if (!ctx) {
            console.error(`Canvas ${canvasId} not found`);
            return null;
        }

        // Destroy existing chart if any
        if (this.instances[canvasId]) {
            this.instances[canvasId].destroy();
        }

        const defaultOptions = {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    display: options.showLegend ?? true,
                    labels: {
                        color: 'rgba(255, 255, 255, 0.7)',
                        font: { family: 'Inter' }
                    }
                },
                tooltip: {
                    backgroundColor: 'rgba(21, 21, 48, 0.9)',
                    titleColor: '#fff',
                    bodyColor: 'rgba(255, 255, 255, 0.7)',
                    borderColor: 'rgba(255, 255, 255, 0.1)',
                    borderWidth: 1,
                    cornerRadius: 8,
                    padding: 12
                }
            },
            scales: type.includes('bar') || type.includes('line') ? {
                x: {
                    grid: { color: CONFIG.CHART_COLORS.grid },
                    ticks: { color: 'rgba(255, 255, 255, 0.5)' }
                },
                y: {
                    grid: { color: CONFIG.CHART_COLORS.grid },
                    ticks: { color: 'rgba(255, 255, 255, 0.5)' }
                }
            } : undefined
        };

        const chartConfig = {
            type,
            data,
            options: { ...defaultOptions, ...options }
        };

        this.instances[canvasId] = new Chart(ctx, chartConfig);
        return this.instances[canvasId];
    },

    // Predefined chart templates
    viralScoreGauge(canvasId, score) {
        return this.create('doughnut', canvasId, {
            datasets: [{
                data: [score, 100 - score],
                backgroundColor: [
                    score > 70 ? CONFIG.CHART_COLORS.success :
                    score > 40 ? CONFIG.CHART_COLORS.warning :
                    CONFIG.CHART_COLORS.danger,
                    'rgba(255, 255, 255, 0.1)'
                ],
                borderWidth: 0,
                cutout: '80%'
            }]
        }, {
            showLegend: false,
            plugins: [{
                id: 'centerText',
                afterDraw(chart) {
                    const { ctx, chartArea: { top, bottom, left, right } } = chart;
                    const centerX = (left + right) / 2;
                    const centerY = (top + bottom) / 2;

                    ctx.save();
                    ctx.font = 'bold 36px Inter';
                    ctx.fillStyle = '#fff';
                    ctx.textAlign = 'center';
                    ctx.textBaseline = 'middle';
                    ctx.fillText(chart.data.datasets[0].data[0], centerX, centerY - 10);

                    ctx.font = '14px Inter';
                    ctx.fillStyle = 'rgba(255, 255, 255, 0.5)';
                    ctx.fillText('Viral Score', centerX, centerY + 20);
                    ctx.restore();
                }
            }]
        });
    },

    trendLine(canvasId, labels, data, label = 'Trend') {
        return this.create('line', canvasId, {
            labels,
            datasets: [{
                label,
                data,
                borderColor: CONFIG.CHART_COLORS.primary,
                backgroundColor: 'rgba(108, 92, 231, 0.1)',
                fill: true,
                tension: 0.4,
                pointRadius: 4,
                pointHoverRadius: 6
            }]
        });
    },

    channelComparison(canvasId, labels, datasets) {
        return this.create('bar', canvasId, {
            labels,
            datasets: datasets.map((ds, i) => ({
                label: ds.label,
                data: ds.data,
                backgroundColor: [
                    CONFIG.CHART_COLORS.primary,
                    CONFIG.CHART_COLORS.secondary,
                    CONFIG.CHART_COLORS.accent
                ][i % 3] + '80',
                borderColor: [
                    CONFIG.CHART_COLORS.primary,
                    CONFIG.CHART_COLORS.secondary,
                    CONFIG.CHART_COLORS.accent
                ][i % 3],
                borderWidth: 2
            }))
        }, { scales: { y: { beginAtZero: true } } });
    },

    destroy(canvasId) {
        if (this.instances[canvasId]) {
            this.instances[canvasId].destroy();
            delete this.instances[canvasId];
        }
    }
};

// ============================================
// Modal Manager
// ============================================
const Modal = {
    show(id) {
        const modal = document.getElementById(id);
        if (modal) {
            modal.style.display = 'flex';
            modal.style.animation = 'fadeIn 0.3s ease';
        }
    },

    hide(id) {
        const modal = document.getElementById(id);
        if (modal) {
            modal.style.animation = 'fadeOut 0.3s ease';
            setTimeout(() => {
                modal.style.display = 'none';
            }, 300);
        }
    },

    confirm(message, onConfirm, onCancel) {
        const overlay = document.createElement('div');
        overlay.style.cssText = `
            position: fixed;
            top: 0;
            left: 0;
            right: 0;
            bottom: 0;
            background: rgba(0, 0, 0, 0.8);
            display: flex;
            align-items: center;
            justify-content: center;
            z-index: 10000;
            animation: fadeIn 0.2s ease;
        `;

        overlay.innerHTML = `
            <div style="
                background: #151530;
                border: 1px solid rgba(255, 255, 255, 0.1);
                border-radius: 16px;
                padding: 24px;
                max-width: 400px;
                text-align: center;
            ">
                <p style="margin-bottom: 24px; color: #fff;">${Utils.escapeHtml(message)}</p>
                <div style="display: flex; gap: 12px; justify-content: center;">
                    <button class="btn btn-secondary" id="cancelBtn">Cancel</button>
                    <button class="btn btn-primary" id="confirmBtn">Confirm</button>
                </div>
            </div>
        `;

        document.body.appendChild(overlay);

        document.getElementById('confirmBtn').onclick = () => {
            document.body.removeChild(overlay);
            if (onConfirm) onConfirm();
        };

        document.getElementById('cancelBtn').onclick = () => {
            document.body.removeChild(overlay);
            if (onCancel) onCancel();
        };

        overlay.onclick = (e) => {
            if (e.target === overlay) {
                document.body.removeChild(overlay);
                if (onCancel) onCancel();
            }
        };
    }
};

// ============================================
// Form Handlers
// ============================================
const Forms = {
    // Channel Analysis Form
    setupChannelAnalysis() {
        const form = document.getElementById('channelForm');
        if (!form) return;

        form.addEventListener('submit', async (e) => {
            e.preventDefault();

            const input = document.getElementById('channelInput');
            const loading = document.getElementById('channelLoading');
            const result = document.getElementById('channelResult');

            if (!input.value.trim()) {
                Toast.warning('Please enter a channel ID or URL');
                return;
            }

            loading.classList.add('show');
            result.style.display = 'none';

            try {
                const data = await API.analyzeChannel(input.value.trim(), input.value.trim());

                if (data.success) {
                    document.getElementById('channelViralScore').textContent = data.viral_score || 0;
                    document.getElementById('channelInsights').innerHTML = this.formatInsights(data.insights);
                    result.style.display = 'block';
                    Toast.success('Channel analysis complete!');
                } else {
                    Toast.error(data.error || 'Analysis failed');
                }
            } catch (error) {
                Toast.error(error.message || 'Failed to analyze channel');
            } finally {
                loading.classList.remove('show');
            }
        });
    },

    // Video Analysis Form
    setupVideoAnalysis() {
        const form = document.getElementById('videoForm');
        if (!form) return;

        form.addEventListener('submit', async (e) => {
            e.preventDefault();

            const input = document.getElementById('videoInput');
            const loading = document.getElementById('videoLoading');
            const result = document.getElementById('videoResult');

            if (!input.value.trim()) {
                Toast.warning('Please enter a video ID or URL');
                return;
            }

            loading.classList.add('show');
            result.style.display = 'none';

            try {
                const data = await API.analyzeVideo(input.value.trim(), input.value.trim());

                if (data.success) {
                    document.getElementById('videoViralScore').textContent = data.viral_score || 0;
                    document.getElementById('videoInsights').innerHTML = this.formatInsights(data.insights);
                    result.style.display = 'block';
                    Toast.success('Video analysis complete!');
                } else {
                    Toast.error(data.error || 'Analysis failed');
                }
            } catch (error) {
                Toast.error(error.message || 'Failed to analyze video');
            } finally {
                loading.classList.remove('show');
            }
        });
    },

    // Trending Topics Form
    setupTrendingTopics() {
        const form = document.getElementById('trendingForm');
        if (!form) return;

        const debouncedSubmit = Utils.debounce(async () => {
            form.dispatchEvent(new Event('submit'));
        }, CONFIG.DEBOUNCE_DELAY);

        form.addEventListener('submit', async (e) => {
            e.preventDefault();

            const category = document.getElementById('trendingCategory');
            const loading = document.getElementById('trendingLoading');
            const results = document.getElementById('trendingResults');

            loading.classList.add('show');
            results.style.display = 'none';

            try {
                const data = await API.getTrendingTopics(category.value);

                if (data.success) {
                    results.innerHTML = this.formatTrending(data.trending);
                    results.style.display = 'block';
                } else {
                    Toast.error(data.error || 'Failed to fetch trends');
                }
            } catch (error) {
                Toast.error(error.message || 'Failed to fetch trends');
            } finally {
                loading.classList.remove('show');
            }
        });
    },

    // Title Generator Form
    setupTitleGenerator() {
        const form = document.getElementById('titleForm');
        if (!form) return;

        form.addEventListener('submit', async (e) => {
            e.preventDefault();

            const topic = document.getElementById('titleTopic');
            const niche = document.getElementById('titleNiche');
            const loading = document.getElementById('titleLoading');
            const results = document.getElementById('titleResults');

            if (!topic.value.trim()) {
                Toast.warning('Please enter a topic');
                return;
            }

            loading.classList.add('show');
            results.style.display = 'none';

            try {
                const data = await API.generateTitles(topic.value.trim(), niche.value.trim());

                if (data.success) {
                    results.innerHTML = this.formatTitles(data.titles);
                    results.style.display = 'block';
                } else {
                    Toast.error(data.error || 'Failed to generate titles');
                }
            } catch (error) {
                Toast.error(error.message || 'Failed to generate titles');
            } finally {
                loading.classList.remove('show');
            }
        });
    },

    // Format insights
    formatInsights(insights) {
        if (!insights) return '<p style="color: rgba(255,255,255,0.5);">No insights available</p>';

        let html = '<div style="margin-top: 1rem;">';

        if (insights.summary) {
            html += `<p style="margin-bottom: 1rem;"><strong style="color: #00cec9;">Summary:</strong> ${Utils.escapeHtml(insights.summary)}</p>`;
        }

        if (insights.channel_strengths) {
            html += '<p style="margin-bottom: 0.5rem;"><strong>Strengths:</strong></p><ul style="margin-left: 1.5rem; margin-bottom: 1rem;">';
            insights.channel_strengths.forEach(s => {
                html += `<li style="color: rgba(255,255,255,0.8);">${Utils.escapeHtml(s)}</li>`;
            });
            html += '</ul>';
        }

        if (insights.recommendations && insights.recommendations.length) {
            html += '<p style="margin-bottom: 0.5rem;"><strong>Recommendations:</strong></p><ul style="margin-left: 1.5rem;">';
            insights.recommendations.forEach(r => {
                const text = typeof r === 'string' ? r : (r.title || r.description || JSON.stringify(r));
                html += `<li style="color: rgba(255,255,255,0.8);">${Utils.escapeHtml(text)}</li>`;
            });
            html += '</ul>';
        }

        html += '</div>';
        return html;
    },

    // Format trending
    formatTrending(trending) {
        if (!trending) return '<p style="color: rgba(255,255,255,0.5);">No trending topics available</p>';

        const topics = trending.trending_topics || [];
        if (!topics.length) return '<p style="color: rgba(255,255,255,0.5);">No trending topics</p>';

        let html = '<div style="display: grid; grid-template-columns: repeat(auto-fill, minmax(200px, 1fr)); gap: 1rem; margin-top: 1rem;">';
        topics.forEach(topic => {
            html += `
                <div style="
                    background: linear-gradient(135deg, rgba(108, 92, 231, 0.2), rgba(0, 206, 201, 0.1));
                    padding: 1.5rem;
                    border-radius: 16px;
                    text-align: center;
                    border: 1px solid rgba(108, 92, 231, 0.3);
                    transition: all 0.3s ease;
                    cursor: pointer;
                " onmouseover="this.style.transform='translateY(-5px)'" onmouseout="this.style.transform='translateY(0)'">
                    <div style="font-size: 2rem; margin-bottom: 0.5rem;">🔥</div>
                    <div style="font-weight: 600;">${Utils.escapeHtml(topic)}</div>
                </div>
            `;
        });
        html += '</div>';

        if (trending.trending_formats) {
            html += '<div style="margin-top: 2rem;"><strong style="color: #00cec9;">Trending Formats:</strong></div>';
            html += '<div style="display: flex; flex-wrap: wrap; gap: 0.5rem; margin-top: 0.5rem;">';
            trending.trending_formats.forEach(format => {
                html += `<span style="
                    background: rgba(253, 121, 168, 0.1);
                    color: #fd79a8;
                    padding: 0.5rem 1rem;
                    border-radius: 50px;
                    font-size: 0.875rem;
                ">${Utils.escapeHtml(format)}</span>`;
            });
            html += '</div>';
        }

        return html;
    },

    // Format titles
    formatTitles(titles) {
        if (!titles || !titles.length) return '<p style="color: rgba(255,255,255,0.5);">No titles generated</p>';

        let html = '<div style="margin-top: 1rem;">';
        titles.forEach((title, index) => {
            html += `
                <div style="
                    background: rgba(0, 206, 201, 0.1);
                    padding: 1rem 1.5rem;
                    border-radius: 12px;
                    margin-bottom: 0.75rem;
                    display: flex;
                    justify-content: space-between;
                    align-items: center;
                    border: 1px solid rgba(0, 206, 201, 0.2);
                    transition: all 0.3s ease;
                " onmouseover="this.style.borderColor='rgba(0, 206, 201, 0.5)'" onmouseout="this.style.borderColor='rgba(0, 206, 201, 0.2)'">
                    <div style="display: flex; align-items: center; gap: 1rem; flex: 1;">
                        <span style="
                            background: linear-gradient(135deg, #6c5ce7, #00cec9);
                            color: white;
                            width: 28px;
                            height: 28px;
                            border-radius: 50%;
                            display: flex;
                            align-items: center;
                            justify-content: center;
                            font-size: 0.8rem;
                            font-weight: 600;
                            flex-shrink: 0;
                        ">${index + 1}</span>
                        <span style="flex: 1;">${Utils.escapeHtml(title)}</span>
                    </div>
                    <button onclick="copyToClipboard('${Utils.escapeHtml(title).replace(/'/g, "\\'")}')" style="
                        background: transparent;
                        border: none;
                        color: #00cec9;
                        cursor: pointer;
                        padding: 0.5rem;
                        border-radius: 8px;
                        transition: all 0.2s ease;
                    " onmouseover="this.style.background='rgba(0, 206, 201, 0.2)'" onmouseout="this.style.background='transparent'">
                        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                            <rect x="9" y="9" width="13" height="13" rx="2" ry="2"></rect>
                            <path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"></path>
                        </svg>
                    </button>
                </div>
            `;
        });
        html += '</div>';
        return html;
    }
};

// ============================================
// Initialize Application
// ============================================
document.addEventListener('DOMContentLoaded', () => {
    console.log('CreatorAI Pro MAX 10X - Initializing...');

    // Initialize forms
    Forms.setupChannelAnalysis();
    Forms.setupVideoAnalysis();
    Forms.setupTrendingTopics();
    Forms.setupTitleGenerator();

    // Setup navigation active states
    const navLinks = document.querySelectorAll('.nav-link');
    navLinks.forEach(link => {
        if (link.href === window.location.href) {
            link.classList.add('active');
        }
    });

    console.log('CreatorAI Pro MAX 10X - Ready!');
});

// Global function for copy to clipboard
function copyToClipboard(text) {
    Utils.copyToClipboard(text);
}

// Export for module usage
if (typeof module !== 'undefined' && module.exports) {
    module.exports = { Utils, Toast, API, Charts, Modal, Forms };
}
