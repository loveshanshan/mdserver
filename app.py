import os
import html
import http.server
import socketserver
import markdown
from pathlib import Path
from urllib.parse import quote, unquote, urlparse

BASE_DIR = Path(__file__).resolve().parent
DOCS_DIR = BASE_DIR / "docs"

PORT = int(os.getenv("PORT", "8000"))

# 对外访问地址；未显式配置时使用 127.0.0.1 + 端口，本地访问即可
PUBLIC_BASE_URL = os.getenv("PUBLIC_BASE_URL", f"http://127.0.0.1:{PORT}").rstrip("/")

HTML_HEAD = """
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<style>
* {{ box-sizing: border-box; }}
body {{
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC",
               "Microsoft YaHei", sans-serif;
  max-width: 1000px;
  margin: 40px auto;
  padding: 0 20px;
  line-height: 1.75;
  color: #24292f;
}}
h1, h2, h3 {{ margin-top: 1.8em; }}
table {{
  border-collapse: collapse;
  width: 100%;
  margin: 16px 0;
}}
th, td {{
  border: 1px solid #d0d7de;
  padding: 8px 12px;
  text-align: left;
  vertical-align: top;
}}
th {{ background: #f6f8fa; }}
code {{
  background: #f6f8fa;
  padding: 2px 6px;
  border-radius: 4px;
}}
pre {{
  background: #f6f8fa;
  padding: 16px;
  overflow-x: auto;
  border-radius: 8px;
}}
blockquote {{
  border-left: 4px solid #d0d7de;
  margin: 16px 0;
  padding-left: 16px;
  color: #57606a;
}}
a {{ color: #0969da; }}
.card {{
  border: 1px solid #d0d7de;
  border-radius: 10px;
  padding: 18px;
  margin: 16px 0;
  background: #fff;
}}
.doc-row {{
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding: 10px 0;
  border-bottom: 1px solid #eaeef2;
}}
.doc-row:last-child {{ border-bottom: none; }}
.doc-info {{ min-width: 0; }}
.doc-name {{ font-weight: 600; }}
.doc-path {{ color: #6e7781; font-size: 13px; margin-top: 2px; }}
.actions {{ display: flex; gap: 8px; flex-shrink: 0; }}
button {{
  border: 1px solid #d0d7de;
  background: #f6f8fa;
  color: #24292f;
  border-radius: 6px;
  padding: 6px 12px;
  cursor: pointer;
}}
button:hover {{ background: #eaeef2; }}
.copy-input {{
  width: 100%;
  margin-top: 8px;
  padding: 8px;
  border: 1px solid #d0d7de;
  border-radius: 6px;
  font-size: 13px;
}}
.badge {{
  display: inline-block;
  background: #ddf4ff;
  color: #0969da;
  border-radius: 999px;
  padding: 2px 10px;
  font-size: 12px;
  margin-left: 8px;
}}
</style>
</head>
<body>
{content}
</body>
</html>
"""

def render_markdown(text: str, title: str) -> str:
    body = markdown.markdown(
        text,
        extensions=["tables", "fenced_code", "toc", "nl2br"]
    )
    return HTML_HEAD.format(title=html.escape(title), content=body)

def safe_doc_path(relative_path: str) -> Path | None:
    """
    防止路径穿越，只允许访问 DOCS_DIR 下的文件。
    """
    relative_path = unquote(relative_path).lstrip("/")
    target = (DOCS_DIR / relative_path).resolve()

    try:
        target.relative_to(DOCS_DIR.resolve())
    except ValueError:
        return None

    if target.is_file() and target.suffix.lower() == ".md":
        return target

    return None

def build_index_html() -> str:
    if not DOCS_DIR.exists():
        DOCS_DIR.mkdir(parents=True, exist_ok=True)

    md_files = sorted(
        [p for p in DOCS_DIR.rglob("*.md") if p.is_file()],
        key=lambda p: str(p.relative_to(DOCS_DIR))
    )

    # 按一级目录分组
    groups: dict[str, list[Path]] = {}
    for file_path in md_files:
        rel = file_path.relative_to(DOCS_DIR)
        group_name = rel.parts[0] if len(rel.parts) > 1 else "根目录"
        groups.setdefault(group_name, []).append(file_path)

    parts = [
        "<h1>Markdown 文档管理</h1>",
        f"<p>文档目录：<code>{html.escape(str(DOCS_DIR))}</code></p>",
        f"<p>文档总数：<strong>{len(md_files)}</strong></p>",
    ]

    if not groups:
        parts.append("<div class='card'>暂无 Markdown 文件，请把 .md 文件放入 docs 目录。</div>")
    else:
        for group_name, files in groups.items():
            parts.append(
                f"<div class='card'>"
                f"<h2>{html.escape(group_name)}"
                f"<span class='badge'>{len(files)} 个 MD</span></h2>"
            )

            for file_path in files:
                rel = file_path.relative_to(DOCS_DIR)
                url_path = "/doc/" + quote(str(rel))
                full_url = PUBLIC_BASE_URL + url_path

                parts.append(f"""
                <div class="doc-row">
                  <div class="doc-info">
                    <div class="doc-name">{html.escape(file_path.name)}</div>
                    <div class="doc-path">{html.escape(str(rel))}</div>
                    <input class="copy-input" readonly value="{html.escape(full_url)}" id="url-{abs(hash(str(rel)))}">
                  </div>
                  <div class="actions">
                    <a href="{html.escape(url_path)}"><button type="button">打开</button></a>
                    <button type="button" onclick="copyUrl('{html.escape(full_url)}', this)">复制链接</button>
                  </div>
                </div>
                """)

            parts.append("</div>")

    parts.append("""
    <script>
    async function copyUrl(url, btn) {
      try {
        await navigator.clipboard.writeText(url);
      } catch (e) {
        const input = document.createElement('input');
        input.value = url;
        document.body.appendChild(input);
        input.select();
        document.execCommand('copy');
        input.remove();
      }
      const oldText = btn.textContent;
      btn.textContent = '已复制';
      setTimeout(() => btn.textContent = oldText, 1500);
    }
    </script>
    """)

    return HTML_HEAD.format(title="Markdown 文档管理", content="".join(parts))

class Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path

        if path == "/" or path == "/index.html":
            content = build_index_html()
            body = content.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return

        if path.startswith("/doc/"):
            relative_path = path[len("/doc/"):]
            file_path = safe_doc_path(relative_path)

            if file_path is None:
                self.send_error(404, "文档不存在")
                return

            text = file_path.read_text(encoding="utf-8")
            page = render_markdown(text, file_path.stem)
            body = page.encode("utf-8")

            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return

        self.send_error(404, "Not Found")

if __name__ == "__main__":
    port = PORT
    print(f"管理首页：{PUBLIC_BASE_URL}/")
    print(f"文档访问示例：{PUBLIC_BASE_URL}/doc/合同计划/合同计划.md")

    with socketserver.TCPServer(("0.0.0.0", port), Handler) as httpd:
        httpd.serve_forever()
