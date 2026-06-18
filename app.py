from flask import Flask, jsonify, render_template_string
import feedparser
import urllib.parse
import re

app = Flask(__name__)

FEED_URL = "https://docs.cloud.google.com/feeds/bigquery-release-notes.xml"

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>BigQuery Release Notes</title>
    <!-- Modern Premium Typography -->
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700&display=swap" rel="stylesheet">
    <style>
        :root {
            --bg-color: #0d1117;
            --card-bg: #161b22;
            --card-border: #30363d;
            --text-primary: #c9d1d9;
            --text-secondary: #8b949e;
            --accent-blue: #58a6ff;
            --accent-hover: #1f6feb;
            --accent-green: #3fb950;
            --shadow: 0 8px 30px rgba(0, 0, 0, 0.5);
            --gradient: linear-gradient(135deg, #1f6feb, #8957e5);
        }

        * {
            box-sizing: border-box;
            margin: 0;
            padding: 0;
        }

        body {
            font-family: 'Outfit', sans-serif;
            background-color: var(--bg-color);
            color: var(--text-primary);
            line-height: 1.6;
            padding: 2rem 1rem;
            display: flex;
            flex-direction: column;
            align-items: center;
            min-height: 100vh;
        }

        .container {
            width: 100%;
            max-width: 900px;
            display: flex;
            flex-direction: column;
            gap: 2rem;
        }

        header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            border-bottom: 1px solid var(--card-border);
            padding-bottom: 1.5rem;
            flex-wrap: wrap;
            gap: 1rem;
        }

        .title-section h1 {
            font-size: 2.2rem;
            font-weight: 700;
            background: var(--gradient);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin-bottom: 0.25rem;
        }

        .title-section p {
            color: var(--text-secondary);
            font-size: 0.95rem;
        }

        .actions {
            display: flex;
            align-items: center;
            gap: 1rem;
        }

        /* Premium Interactive Button */
        .btn {
            display: inline-flex;
            align-items: center;
            justify-content: center;
            gap: 0.5rem;
            background: var(--gradient);
            color: #fff;
            border: none;
            padding: 0.75rem 1.5rem;
            font-size: 0.95rem;
            font-weight: 500;
            border-radius: 50px;
            cursor: pointer;
            transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
            box-shadow: 0 4px 15px rgba(31, 111, 235, 0.3);
            font-family: inherit;
        }

        .btn:hover {
            transform: translateY(-2px);
            box-shadow: 0 6px 20px rgba(137, 87, 229, 0.4);
            filter: brightness(1.1);
        }

        .btn:active {
            transform: translateY(0);
        }

        /* Spinner Micro-animation */
        .spinner {
            width: 18px;
            height: 18px;
            border: 2px solid rgba(255, 255, 255, 0.3);
            border-top-color: #fff;
            border-radius: 50%;
            animation: spin 0.8s linear infinite;
            display: none;
        }

        .loading .spinner {
            display: inline-block;
        }

        .loading .btn-text {
            display: none;
        }

        @keyframes spin {
            to { transform: rotate(360deg); }
        }

        /* Release Note List & Cards */
        .release-list {
            display: flex;
            flex-direction: column;
            gap: 1.5rem;
        }

        .card {
            background-color: var(--card-bg);
            border: 1px solid var(--card-border);
            border-radius: 16px;
            padding: 1.5rem;
            transition: all 0.3s ease;
            position: relative;
            overflow: hidden;
            display: flex;
            flex-direction: column;
            gap: 1rem;
            box-shadow: 0 4px 10px rgba(0, 0, 0, 0.15);
        }

        .card:hover {
            transform: translateY(-3px);
            border-color: #444c56;
            box-shadow: 0 10px 25px rgba(0, 0, 0, 0.3);
        }

        .card-header {
            display: flex;
            justify-content: space-between;
            align-items: flex-start;
            flex-wrap: wrap;
            gap: 0.5rem;
            border-bottom: 1px solid rgba(255, 255, 255, 0.05);
            padding-bottom: 0.75rem;
        }

        .card-date {
            font-size: 1.25rem;
            font-weight: 600;
            color: var(--accent-blue);
        }

        /* Style inside release description */
        .card-content {
            font-size: 0.95rem;
            color: #d1d5db;
        }

        .card-content h3 {
            font-size: 1.05rem;
            color: var(--text-primary);
            margin-top: 1rem;
            margin-bottom: 0.5rem;
            text-transform: uppercase;
            font-weight: 600;
            letter-spacing: 0.05em;
            display: flex;
            align-items: center;
            gap: 0.5rem;
        }

        .card-content h3:first-of-type {
            margin-top: 0;
        }

        .card-content p {
            margin-bottom: 0.75rem;
        }

        .card-content code {
            background-color: rgba(255, 255, 255, 0.08);
            padding: 0.2rem 0.4rem;
            border-radius: 4px;
            font-family: monospace;
            font-size: 0.9em;
            color: #e5c07b;
        }

        .card-content a {
            color: var(--accent-blue);
            text-decoration: none;
            transition: color 0.2s;
        }

        .card-content a:hover {
            color: var(--accent-hover);
            text-decoration: underline;
        }

        /* Tweet Button section */
        .card-actions {
            display: flex;
            justify-content: flex-end;
            margin-top: 0.5rem;
        }

        .tweet-btn {
            background-color: #1da1f2;
            color: white;
            border: none;
            padding: 0.5rem 1.25rem;
            border-radius: 20px;
            font-size: 0.85rem;
            font-weight: 600;
            cursor: pointer;
            display: inline-flex;
            align-items: center;
            gap: 0.5rem;
            transition: all 0.2s;
            box-shadow: 0 4px 10px rgba(29, 161, 242, 0.2);
            text-decoration: none;
        }

        .tweet-btn:hover {
            background-color: #1a91da;
            transform: scale(1.03);
            box-shadow: 0 6px 15px rgba(29, 161, 242, 0.3);
        }

        /* Tweet preview Modal */
        .modal {
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background-color: rgba(0, 0, 0, 0.75);
            display: flex;
            justify-content: center;
            align-items: center;
            opacity: 0;
            pointer-events: none;
            transition: opacity 0.3s ease;
            z-index: 1000;
            backdrop-filter: blur(4px);
        }

        .modal.active {
            opacity: 1;
            pointer-events: auto;
        }

        .modal-content {
            background-color: var(--card-bg);
            border: 1px solid var(--card-border);
            border-radius: 16px;
            padding: 1.5rem;
            width: 90%;
            max-width: 500px;
            display: flex;
            flex-direction: column;
            gap: 1rem;
            transform: scale(0.9);
            transition: transform 0.3s ease;
        }

        .modal.active .modal-content {
            transform: scale(1);
        }

        .modal-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
        }

        .modal-title {
            font-size: 1.2rem;
            font-weight: 600;
        }

        .close-btn {
            background: none;
            border: none;
            color: var(--text-secondary);
            font-size: 1.5rem;
            cursor: pointer;
        }

        .tweet-textarea {
            width: 100%;
            height: 120px;
            background-color: var(--bg-color);
            border: 1px solid var(--card-border);
            border-radius: 8px;
            color: var(--text-primary);
            padding: 0.75rem;
            font-family: inherit;
            font-size: 0.95rem;
            resize: none;
        }

        .tweet-textarea:focus {
            outline: none;
            border-color: var(--accent-blue);
        }

        .char-counter {
            text-align: right;
            font-size: 0.8rem;
            color: var(--text-secondary);
        }

        .char-counter.danger {
            color: #ff7b72;
        }

        .modal-footer {
            display: flex;
            justify-content: flex-end;
            gap: 1rem;
        }

        .cancel-btn {
            background: transparent;
            color: var(--text-secondary);
            border: 1px solid var(--card-border);
            border-radius: 50px;
            padding: 0.5rem 1.25rem;
            cursor: pointer;
            font-family: inherit;
            transition: all 0.2s;
        }

        .cancel-btn:hover {
            color: var(--text-primary);
            border-color: var(--text-secondary);
        }

        /* Responsive */
        @media(max-width: 600px) {
            header {
                flex-direction: column;
                align-items: flex-start;
            }
            .actions {
                width: 100%;
                justify-content: flex-end;
            }
        }
    </style>
</head>
<body>
    <div class="container">
        <header>
            <div class="title-section">
                <h1>BigQuery Release Notes</h1>
                <p>Stay updated with the latest releases and changes in Google Cloud BigQuery</p>
            </div>
            <div class="actions">
                <button id="refresh-btn" class="btn">
                    <span class="btn-text">Refresh Feed</span>
                    <span class="spinner"></span>
                </button>
            </div>
        </header>

        <main id="releases-container" class="release-list">
            <!-- Items loaded dynamically here -->
        </main>
    </div>

    <!-- Twitter Preview Modal -->
    <div id="tweet-modal" class="modal">
        <div class="modal-content">
            <div class="modal-header">
                <h3 class="modal-title">Draft Tweet</h3>
                <button class="close-btn" onclick="closeModal()">&times;</button>
            </div>
            <textarea id="tweet-text" class="tweet-textarea" placeholder="What's happening?"></textarea>
            <div class="char-counter" id="char-count">0 / 280</div>
            <div class="modal-footer">
                <button class="cancel-btn" onclick="closeModal()">Cancel</button>
                <a id="tweet-submit" class="tweet-btn" href="#" target="_blank">
                    <svg width="14" height="14" fill="currentColor" viewBox="0 0 24 24">
                        <path d="M18.244 2.25h3.308l-7.227 8.26 8.502 11.24H16.17l-5.214-6.817L4.99 21.75H1.68l7.73-8.835L1.254 2.25H8.08l4.713 6.231zm-1.161 17.52h1.833L7.084 4.126H5.117z"/>
                    </svg>
                    Post on X
                </a>
            </div>
        </div>
    </div>

    <script>
        const refreshBtn = document.getElementById('refresh-btn');
        const container = document.getElementById('releases-container');
        const modal = document.getElementById('tweet-modal');
        const tweetText = document.getElementById('tweet-text');
        const charCount = document.getElementById('char-count');
        const tweetSubmit = document.getElementById('tweet-submit');

        async function fetchReleaseNotes() {
            refreshBtn.classList.add('loading');
            refreshBtn.disabled = true;

            try {
                const response = await fetch('/api/releases');
                const data = await response.json();

                if (data.status === 'success') {
                    renderReleases(data.entries);
                } else {
                    container.innerHTML = `<p style="text-align: center; color: #ff7b72;">Failed to load releases: ${data.message}</p>`;
                }
            } catch (err) {
                console.error(err);
                container.innerHTML = `<p style="text-align: center; color: #ff7b72;">Error fetching data. Check server logs.</p>`;
            } finally {
                refreshBtn.classList.remove('loading');
                refreshBtn.disabled = false;
            }
        }

        function renderReleases(entries) {
            if (!entries || entries.length === 0) {
                container.innerHTML = '<p style="text-align: center; color: var(--text-secondary);">No releases found.</p>';
                return;
            }

            container.innerHTML = entries.map((entry, index) => {
                // Parse date nicely
                return `
                    <article class="card">
                        <div class="card-header">
                            <h2 class="card-date">${entry.title}</h2>
                        </div>
                        <div class="card-content">
                            ${entry.summary}
                        </div>
                        <div class="card-actions">
                            <button class="btn" style="background: transparent; border: 1px solid var(--accent-blue); color: var(--accent-blue); box-shadow: none;" onclick="openTweetModal(${index})">
                                <svg width="14" height="14" fill="currentColor" viewBox="0 0 24 24" style="margin-right: 4px;">
                                    <path d="M18.244 2.25h3.308l-7.227 8.26 8.502 11.24H16.17l-5.214-6.817L4.99 21.75H1.68l7.73-8.835L1.254 2.25H8.08l4.713 6.231zm-1.161 17.52h1.833L7.084 4.126H5.117z"/>
                                </svg>
                                Share
                            </button>
                        </div>
                    </article>
                `;
            }).join('');

            // Keep cache of entries on window object for modal referencing
            window.releaseEntries = entries;
        }

        let currentEntry = null;

        function openTweetModal(index) {
            const entry = window.releaseEntries[index];
            currentEntry = entry;

            // Generate clean text for tweet (remove HTML tags and get a snippet)
            const tempDiv = document.createElement("div");
            tempDiv.innerHTML = entry.summary;
            
            // Format content nicely
            let plainText = tempDiv.textContent || tempDiv.innerText || "";
            // Strip multiple newlines/whitespace
            plainText = plainText.replace(/\\s+/g, ' ').trim();
            
            // Limit text size to leave space for link & hashtags
            let tweetDraft = `BigQuery Release (${entry.title}):\\n`;
            
            // Get content block
            if (plainText.length > 180) {
                tweetDraft += plainText.substring(0, 180) + '...';
            } else {
                tweetDraft += plainText;
            }

            tweetDraft += `\\n\\n#GoogleCloud #BigQuery`;

            tweetText.value = tweetDraft;
            updateCharCount();

            modal.classList.add('active');
        }

        function closeModal() {
            modal.classList.remove('active');
        }

        function updateCharCount() {
            const len = tweetText.value.length;
            charCount.textContent = `${len} / 280`;
            if (len > 280) {
                charCount.classList.add('danger');
            } else {
                charCount.classList.remove('danger');
            }

            // Update tweet intent URL
            const encodedText = encodeURIComponent(tweetText.value);
            tweetSubmit.href = `https://twitter.com/intent/tweet?text=${encodedText}`;
        }

        tweetText.addEventListener('input', updateCharCount);

        // Fetch on initial load
        refreshBtn.addEventListener('click', fetchReleaseNotes);
        fetchReleaseNotes();
    </script>
</body>
</html>
"""

def clean_summary(summary_html):
    # Some minor replacement if needed (e.g. mapping header elements to custom icons)
    # We can inject SVG or simple classes for Feature/Deprecation/Beta etc.
    # Feedparser returns HTML, let's keep it mostly as is, but style it via CSS.
    return summary_html

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/api/releases')
def releases():
    try:
        feed = feedparser.parse(FEED_URL)
        if feed.get('status') != 200 and len(feed.entries) == 0:
            return jsonify({
                'status': 'error',
                'message': 'Failed to fetch release notes from server feed'
            }), 502

        entries = []
        for entry in feed.entries:
            summary = entry.get('summary') or entry.get('description') or ''
            entries.append({
                'title': entry.title,
                'summary': clean_summary(summary),
                'link': entry.link
            })

        return jsonify({
            'status': 'success',
            'entries': entries
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)
