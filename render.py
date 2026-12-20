"""Render the pinned checkout's guides beside rustdoc. Run from build."""
from html.parser import HTMLParser
from pathlib import Path
import shutil
import sys
from urllib.parse import urlsplit

import markdown

pin, destination = sys.argv[1:]
site = Path(destination)
repo = f"https://github.com/vtium/vtium/tree/{pin}"
here = Path(__file__).parent
shutil.copyfile(here / "style.css", site / "style.css")
refs = [
    ("Terminal", "struct.Terminal", "Feed bytes, encode keys and resize the screen."),
    ("InputStep", "struct.InputStep", "Find the consumed prefix and the reason input stopped."),
    ("InputStop", "enum.InputStop", "Decide what to do before continuing a read."),
    ("Frame", "struct.Frame", "Read cells, colors, damage and the cursor for painting."),
    ("Key", "struct.Key", "Translate keyboard input into bytes for the shell."),
    ("Screen", "struct.Screen", "Inspect lines, scrollback and the cursor."),
]
cards = "".join(f'<a href="api/vtium_term/{item}.html"><b>{name}</b>{text}</a>'
                for name, item, text in refs)
nav = """<a href="index.html">Overview</a><a href="guide.html">Guide</a>
<a href="conventions.html">Conventions</a><a href="api/vtium_term/index.html">Rust API ↗</a>"""
def page(name, title, body):
    (site / name).write_text(f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} · libvtium</title><link rel="stylesheet" href="style.css"></head>
<body><header><a href="index.html" class="logo">▞ libvtium</a><nav>{nav}</nav></header>
<main><aside>Development reference · <a href="{repo}">{pin[:10]}</a></aside>
{body}</main><footer><a href="{repo}/crates">Source</a>
<a href="LICENSE">License</a><a href="COPYING">Notices</a>
<a href="https://vtium.github.io/vtium/">VTium console</a>
<a href="https://vtium.github.io/vtium-demo/">Browser demo</a></footer></body></html>
""", encoding="utf-8")

page("index.html", "Rust terminal engine", f"""
<h1>Embed a terminal in Rust</h1>
<p class="lead">Give the engine a stream of bytes. Read the screen, paint it in your window and return replies to the shell. Your application owns the PTY and event loop.</p>
<div class="actions"><a href="guide.html">Run the first example →</a>
<a href="api/vtium_term/index.html">Browse the API</a></div>
<h2>Pick a starting point</h2>
<section>{cards}</section>
<h2>Inspect the crates</h2>
<p>Use the search box in the reference to find a method. Follow <strong>Source</strong> on its page to read the implementation from the same revision.</p>
<ul><li><a href="api/vtium_term/index.html">vtium-term</a> tracks terminal state and produces frames.</li>
<li><a href="api/vtium_parse/index.html">vtium-parse</a> turns bytes into terminal actions.</li>
<li><a href="api/vtium_image/index.html">vtium-image</a> handles inline images when enabled.</li></ul>
<h2>Build against this revision</h2>
<p>The Rust API can change. This reference includes the optional <code>images</code> and <code>bidi</code> features. For a small terminal with text and color, start with the features off.</p>
<pre><code>[dependencies]
vtium-term = {{ git = "https://github.com/vtium/vtium", rev = "{pin}", default-features = false }}</code></pre>
<p>Read the <a href="{repo}/crates/vtium-term/examples/headless.rs">headless example</a> or see how the
<a href="https://github.com/vtium/vtium-qt/tree/f692476649718a43a7e691b96911cb535901fd55">Qt host</a> connects a shell to a window. The console adds device routing and process isolation separately.</p>""")

for source, name, title in [
    ("getting-started", "guide.html", "Embedding guide"),
    ("conventions", "conventions.html", "Conventions"),
]:
    text = Path(f"docs/api/{source}.md").read_text(encoding="utf-8")
    text = text.replace("](../", f"]({repo}/docs/")
    text = text.replace("](conventions.md)", "](conventions.html)")
    text = text.replace("](https://vtium.github.io/vtium/api/vtium_term/)",
                        "](api/vtium_term/index.html)")
    md = markdown.Markdown(extensions=["fenced_code", "tables", "toc"], extension_configs={
        "toc": {"toc_depth": "2-3", "permalink": True}})
    body = md.convert(text).replace("<table>", '<div class="table"><table>').replace("</table>", "</table></div>")
    page(name, title, body.replace("</h1>", "</h1>" + md.toc, 1))

class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
    def handle_starttag(self, tag, attrs):
        if tag == "a" and "href" in dict(attrs):
            self.links.append(dict(attrs)["href"])

for path in site.glob("*.html"):
    parser = Links()
    parser.feed(path.read_text())
    for href in parser.links:
        url = urlsplit(href)
        if not url.scheme and url.path and not (site / url.path).is_file():
            raise SystemExit(f"Missing link in {path.name}: {href}")
for _, item, _ in refs:
    path = site / f"api/vtium_term/{item}.html"
    links = Links()
    links.feed(path.read_text())
    sources = [urlsplit(link).path for link in links.links if link.startswith("../src/")]
    if not sources or not all((path.parent / s).is_file() for s in sources):
        raise SystemExit(f"Missing Rust source for {item}")
print(f"Checked guides and source links at {pin}")
