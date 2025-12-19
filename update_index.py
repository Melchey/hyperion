import os
import re
from datetime import datetime

POSTS_DIR = "posts"
INDEX_FILE = "index.html"
MAX_POSTS = 4
EXCERPT_LEN = 100


def extract_post_data(filepath):
    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()

    date_match = re.search(r"DATE:\s*([\d-]+)", content)
    id_match = re.search(r"ID:\s*(#[\d]+)", content)
    title_match = re.search(r"<h2>(.*?)</h2>", content, re.S)
    body_match = re.search(r'<div class="post-content">(.*?)</div>', content, re.S)
    tag_match = re.search(r'<span class="tag">(.*?)</span>', content)

    if not all([date_match, title_match, body_match]):
        return None

    date = datetime.strptime(date_match.group(1), "%Y-%m-%d")
    post_id = id_match.group(1) if id_match else ""
    title = title_match.group(1).strip()

    raw_body = re.sub(r"<.*?>", "", body_match.group(1)).strip()
    excerpt = raw_body[:EXCERPT_LEN] + ("…" if len(raw_body) > EXCERPT_LEN else "")

    tag = tag_match.group(1) if tag_match else "ARTICLE"

    return {
        "date": date,
        "date_str": date_match.group(1),
        "id": post_id,
        "title": title,
        "excerpt": excerpt,
        "tag": tag,
        "filename": os.path.basename(filepath)
    }


def build_cards(posts):
    cards = []
    for post in posts:
        cards.append(f"""
            <a href="./posts/{post['filename']}" class="card">
                <div class="card-meta">
                    <span>DATE: {post['date_str']}</span>
                    <span>ID: {post['id']}</span>
                </div>
                <h2>{post['title']}</h2>
                <p>{post['excerpt']}</p>
                <span class="tag">{post['tag']}</span>
            </a>
        """)
    return "\n".join(cards)


def update_index(cards_html):
    with open(INDEX_FILE, "r", encoding="utf-8") as f:
        index = f.read()

    new_index = re.sub(
        r'(<main class="grid">).*?(</main>)',
        r"\1\n" + cards_html + r"\n\2",
        index,
        flags=re.S
    )

    with open(INDEX_FILE, "w", encoding="utf-8") as f:
        f.write(new_index)


def main():
    posts = []

    for file in os.listdir(POSTS_DIR):
        if file.endswith(".html"):
            data = extract_post_data(os.path.join(POSTS_DIR, file))
            if data:
                posts.append(data)

    posts.sort(key=lambda x: x["date"], reverse=True)
    latest = posts[:MAX_POSTS]

    cards_html = build_cards(latest)
    update_index(cards_html)

    print(f"✅ index.html updated with {len(latest)} posts")


if __name__ == "__main__":
    main()
