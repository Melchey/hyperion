import os
import re
from datetime import datetime

POSTS_DIR = "posts"
ARTICLES_FILE = "articles.html"
EXCERPT_LEN = 100


def extract_post_data(filepath):
    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()

    date_match = re.search(r"DATE:\s*([\d-]+)", content)
    id_match = re.search(r"ID:\s*(#[\d]+)", content)
    title_match = re.search(r"<h2>(.*?)</h2>", content, re.S)
    body_match = re.search(r'<div class="post-content">(.*?)</div>', content, re.S)
    tag_matches = re.findall(r'<span class="tag">(.*?)</span>', content)

    if not all([date_match, title_match, body_match]):
        return None

    date = datetime.strptime(date_match.group(1), "%Y-%m-%d")
    raw_body = re.sub(r"<.*?>", "", body_match.group(1)).strip()

    return {
        "date": date,
        "date_str": date_match.group(1),
        "id": id_match.group(1) if id_match else "",
        "title": title_match.group(1).strip(),
        "excerpt": raw_body[:EXCERPT_LEN] + ("…" if len(raw_body) > EXCERPT_LEN else ""),
        "tags": tag_matches or ["ARTICLE"],
        "filename": os.path.basename(filepath)
    }


def build_cards(posts):
    cards = []
    for post in posts:
        tags_html = "".join(f'<span class="tag">{t}</span>' for t in post["tags"])
        cards.append(f"""
            <a href="./posts/{post['filename']}" class="card">
                <div class="card-meta">
                    <span>DATE: {post['date_str']}</span>
                    <span>ID: {post['id']}</span>
                </div>
                <h2>{post['title']}</h2>
                <p>{post['excerpt']}</p>
                <div class="tags">{tags_html}</div>
            </a>
        """)
    return "\n".join(cards)


def update_articles(cards_html):
    with open(ARTICLES_FILE, "r", encoding="utf-8") as f:
        page = f.read()

    new_page = re.sub(
        r'(<main class="grid">).*?(</main>)',
        r"\1\n" + cards_html + r"\n\2",
        page,
        flags=re.S
    )

    with open(ARTICLES_FILE, "w", encoding="utf-8") as f:
        f.write(new_page)


def main():
    posts = []

    for file in os.listdir(POSTS_DIR):
        if file.endswith(".html"):
            data = extract_post_data(os.path.join(POSTS_DIR, file))
            if data:
                posts.append(data)

    posts.sort(key=lambda x: x["date"], reverse=True)

    cards_html = build_cards(posts)
    update_articles(cards_html)

    print(f"✅ articles.html updated with {len(posts)} articles")


if __name__ == "__main__":
    main()
