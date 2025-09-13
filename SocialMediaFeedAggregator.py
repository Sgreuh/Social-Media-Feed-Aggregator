from flask import Flask, render_template_string, request
import requests

app = Flask(__name__)

FEEDS = [
    {"name": "GitHub Trending", "url": "https://github.com/trending"},
    {"name": "Hacker News", "url": "https://hacker-news.firebaseio.com/v0/topstories.json"},
    {"name": "Reddit /r/programming", "url": "https://www.reddit.com/r/programming/.json"},
]

HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>Social Media Feed Aggregator</title>
    <style>
        body { font-family: Arial; margin: 40px; }
        .feed { margin-bottom: 30px; }
    </style>
</head>
<body>
    <h1>Social Media Feed Aggregator</h1>
    <form method="get">
        <label>Feed:
            <select name="feed">
                {% for f in feeds %}
                <option value="{{ f['name'] }}" {% if f['name'] == selected_feed %}selected{% endif %}>{{ f['name'] }}</option>
                {% endfor %}
            </select>
        </label>
        <button type="submit">Load</button>
    </form>
    <div class="feed">
        {% if feed_items %}
            <h2>{{ selected_feed }}</h2>
            <ul>
            {% for item in feed_items %}
                <li>{{ item|safe }}</li>
            {% endfor %}
            </ul>
        {% endif %}
    </div>
    <small>Note: Reddit and Hacker News may require CORS bypass/proxy in production.</small>
</body>
</html>
"""

def fetch_github_trending():
    # Simple HTML parse (for demo)
    resp = requests.get("https://github.com/trending")
    lines = resp.text.split('<article')
    items = []
    for l in lines[1:6]:
        title = l.split('href="')[1].split('"')[0]
        repo = title.strip("/")
        items.append(f'<a href="https://github.com{title}" target="_blank">{repo}</a>')
    return items

def fetch_hackernews():
    ids = requests.get("https://hacker-news.firebaseio.com/v0/topstories.json").json()[:10]
    items = []
    for i in ids:
        post = requests.get(f"https://hacker-news.firebaseio.com/v0/item/{i}.json").json()
        if post and "title" in post:
            title = post["title"]
            url = post.get("url", "#")
            items.append(f'<a href="{url}" target="_blank">{title}</a>')
    return items

def fetch_reddit():
    resp = requests.get("https://www.reddit.com/r/programming/.json", headers={"User-agent": "Mozilla"})
    posts = resp.json()["data"]["children"][:10]
    items = [f'<a href="{p["data"]["url"]}" target="_blank">{p["data"]["title"]}</a>' for p in posts]
    return items

@app.route("/", methods=["GET"])
def index():
    feed = request.args.get("feed", "GitHub Trending")
    if feed == "GitHub Trending":
        items = fetch_github_trending()
    elif feed == "Hacker News":
        items = fetch_hackernews()
    else:
        items = fetch_reddit()
    return render_template_string(HTML, feeds=FEEDS, selected_feed=feed, feed_items=items)

if __name__ == "__main__":
    app.run(debug=True)