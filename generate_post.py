import os
import frontmatter
import markdown
from jinja2 import Environment, FileSystemLoader
from datetime import datetime
import re

# CONFIG
OBSIDIAN_FOLDER = "obsidian-posts"      # Folder with your .md files from Obsidian
OUTPUT_FOLDER = "posts"                 # Where to save generated .html posts
TEMPLATE_FOLDER = "templates"           # We'll create a simple template

# Create output folder if needed
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

# Optional: Create templates folder and post_template.html if not exists
if not os.path.exists(TEMPLATE_FOLDER):
    os.makedirs(TEMPLATE_FOLDER)

TEMPLATE_PATH = os.path.join(TEMPLATE_FOLDER, "post_template.html")

# POST TEMPLATE (your HyperLogik style)
# Save this as templates/post_template.html
POST_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{{ title }} - HyperLogik</title>
    <link rel="stylesheet" href="./css/style.css">
</head>
<body>
    <div class="container">
        <header>
            <div class="branding">
                <h1><a href="/" style="text-decoration:none; color:inherit;">HyperLogik</a></h1>
                <div>> WAKE_UP_CALL...</div>
            </div>
            <nav>
                <a href="../index.html">HOME</a>
                <a href="../index.html">ARTICLES</a>
                <a href="../about.html">ABOUT</a>
                <a href="../projects.html">PROJECTS</a>
            </nav>
        </header>

        <main>
            <article class="card" style="margin: 2rem 0; min-height: 70vh;">
                <div class="card-meta">
                    <span>DATE: {{ date }}</span>
                    {% if id %}<span>ID: {{ id }}</span>{% endif %}
                </div>
                <h2>{{ title }}</h2>
                
                <div class="post-content">
                    {{ content | safe }}
                </div>

                {% if tags %}
                <div class="tags" style="margin-top: 2rem;">
                    {% for tag in tags %}
                    <span class="tag">{{ tag }}</span>
                    {% endfor %}
                </div>
                {% endif %}
            </article>
        </main>

        <footer>
            <p>NO RIGHTS RESERVED. COPYLEFT 2025.<br>
            <span style="font-size: 0.8em">THERE IS NO SPOON.</span></p>
        </footer>
    </div>
</body>
</html>
"""

# Create template file if it doesn't exist
if not os.path.exists(TEMPLATE_PATH):
    with open(TEMPLATE_PATH, "w", encoding="utf-8") as f:
        f.write(POST_TEMPLATE.strip())
    print("Created post template at templates/post_template.html")

# Setup Jinja2
env = Environment(loader=FileSystemLoader(TEMPLATE_FOLDER))
template = env.get_template("post_template.html")

# ================= PROCESS EACH .md FILE =================
for filename in os.listdir(OBSIDIAN_FOLDER):
    if not filename.endswith(".md"):
        continue

    filepath = os.path.join(OBSIDIAN_FOLDER, filename)
    print(f"Processing: {filename}")

    with open(filepath, "r", encoding="utf-8") as f:
        post = frontmatter.load(f)

    # Extract frontmatter
    fm = post.metadata
    title = fm.get("title", filename.replace(".md", "").replace("-", " ").title())
    date = fm.get("date", datetime.now().strftime("%Y-%m-%d"))

    # Handle tags safely (supports both list and string format)
    raw_tags = fm.get("tags", [])
    if isinstance(raw_tags, str):
        tags = [t.strip() for t in raw_tags.split(",") if t.strip()]
    elif isinstance(raw_tags, list):
        tags = [t.strip() for t in raw_tags if t.strip()]
    else:
        tags = []

    post_id = fm.get("id", "")
    # Convert markdown body to HTML
    md_content = post.content
    html_content = markdown.markdown(md_content, extensions=[
        'fenced_code',      # ``` code blocks
        'tables',           # Markdown tables
        'nl2br',            # New lines to <br>
        'codehilite',       # Syntax highlighting (optional, needs pygments)
    ])

    # Generate slug for filename
    slug = re.sub(r'[^\w\-]', '', title.lower().replace(" ", "-"))
    output_filename = f"{slug}.html"
    output_path = os.path.join(OUTPUT_FOLDER, output_filename)

    # Render with Jinja template
    rendered = template.render(
        title=title,
        date=date,
        id=post_id,
        tags=tags,
        content=html_content
    )

    # Save to posts/
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(rendered)

    print(f"Published: posts/{output_filename}")

print("\nAll posts published! Commit and push to GitHub → Vercel will deploy automatically.")