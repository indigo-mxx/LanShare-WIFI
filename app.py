# -*- coding: utf-8 -*-
"""
局域网文件分享：运行后在本机浏览器打开提示的地址，或同一 WiFi/网段内其他电脑访问你的 IP。
自定义分享：运行 gui.py 用图形界面管理；或编辑 shares.json；或在本机网页添加/删除。
"""
import json
import os
import socket
import sys
from pathlib import Path

from flask import Flask, abort, redirect, render_template_string, request, send_file, url_for


def _app_dir() -> Path:
    # PyInstaller 单文件 exe 解压到临时目录，配置须与 exe 同目录持久化
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent


APP_DIR = _app_dir()
CONFIG_PATH = APP_DIR / "shares.json"
PORT = int(os.environ.get("SHARE_PORT", "8080"))

app = Flask(__name__)


def load_config():
    if not CONFIG_PATH.is_file():
        return {"title": "局域网分享", "description": "", "items": []}
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        cfg = json.load(f)
    if not isinstance(cfg, dict):
        return {"title": "局域网分享", "description": "", "items": []}
    cfg.setdefault("title", "局域网分享")
    cfg.setdefault("description", "")
    cfg.setdefault("items", [])
    return cfg


def save_config(data):
    with open(CONFIG_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def is_localhost():
    addr = request.remote_addr or ""
    return addr in ("127.0.0.1", "::1", "localhost")


def normalize_path(p: str) -> Path:
    p = (p or "").strip().strip('"').strip("'")
    if not p:
        raise ValueError("路径为空")
    path = Path(p).expanduser().resolve()
    return path


def lan_ipv4():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except OSError:
        return "127.0.0.1"


PAGE = r"""
<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{{ title }}</title>
  <style>
    :root {
      --bg: #0f1419;
      --card: #1a2332;
      --text: #e7ecf3;
      --muted: #8b9cb3;
      --accent: #3d8bfd;
      --ok: #3ecf8e;
      --warn: #f0c14b;
      --err: #ff6b6b;
      --border: #2a3548;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      min-height: 100vh;
      font-family: "Segoe UI", "PingFang SC", "Microsoft YaHei", sans-serif;
      background: radial-gradient(1200px 600px at 20% -10%, #1a2a44 0%, var(--bg) 55%);
      color: var(--text);
      line-height: 1.5;
    }
    .wrap { max-width: 720px; margin: 0 auto; padding: 2rem 1.25rem 3rem; }
    h1 { font-size: 1.5rem; font-weight: 600; margin: 0 0 0.5rem; letter-spacing: -0.02em; }
    .desc { color: var(--muted); font-size: 0.95rem; margin: 0 0 1.25rem; }
    .desc.cardlike {
      padding: 0.85rem 1rem;
      background: rgba(255, 255, 255, 0.02);
      border: 1px solid var(--border);
      border-radius: 10px;
      white-space: pre-wrap;
      word-break: break-word;
    }
    .card {
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 12px;
      overflow: hidden;
    }
    ul { list-style: none; margin: 0; padding: 0; }
    li {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 1rem;
      padding: 0.9rem 1rem;
      border-bottom: 1px solid var(--border);
    }
    li:last-child { border-bottom: none; }
    .name { font-weight: 500; word-break: break-all; }
    .file-desc { font-size: 0.85rem; color: #b8c6d9; margin-top: 0.35rem; white-space: pre-wrap; word-break: break-word; }
    .path { font-size: 0.8rem; color: var(--muted); margin-top: 0.25rem; word-break: break-all; }
    .badge { font-size: 0.7rem; padding: 0.2rem 0.45rem; border-radius: 4px; background: #2d3a50; color: var(--muted); }
    .badge.miss { background: #3d2528; color: var(--err); }
    a.btn, button.btn {
      display: inline-flex;
      align-items: center;
      justify-content: center;
      padding: 0.45rem 0.85rem;
      border-radius: 8px;
      font-size: 0.875rem;
      font-weight: 500;
      text-decoration: none;
      border: none;
      cursor: pointer;
      font-family: inherit;
    }
    a.btn-primary { background: var(--accent); color: #fff; }
    a.btn-primary:hover { filter: brightness(1.08); }
    a.btn[disabled], a.btn.disabled { opacity: 0.45; pointer-events: none; cursor: not-allowed; }
    button.btn-danger { background: transparent; color: var(--err); border: 1px solid var(--err); font-size: 0.8rem; padding: 0.35rem 0.6rem; }
    button.btn-danger:hover { background: rgba(255,107,107,0.12); }
    .admin {
      margin-top: 2rem;
      padding: 1.25rem;
      background: rgba(61,139,253,0.08);
      border: 1px dashed var(--accent);
      border-radius: 12px;
    }
    .admin h2 { font-size: 1rem; margin: 0 0 0.75rem; color: var(--accent); }
    .row { display: flex; flex-wrap: wrap; gap: 0.5rem; margin-bottom: 0.75rem; }
    input[type="text"] {
      flex: 1;
      min-width: 200px;
      padding: 0.55rem 0.75rem;
      border-radius: 8px;
      border: 1px solid var(--border);
      background: var(--bg);
      color: var(--text);
      font-size: 0.9rem;
    }
    textarea {
      width: 100%;
      min-height: 84px;
      resize: vertical;
      padding: 0.55rem 0.75rem;
      border-radius: 8px;
      border: 1px solid var(--border);
      background: var(--bg);
      color: var(--text);
      font-size: 0.9rem;
      font-family: inherit;
    }
    .msg { font-size: 0.85rem; margin-top: 0.5rem; }
    .msg.ok { color: var(--ok); }
    .msg.err { color: var(--err); }
    .edit-block { margin-top: 1rem; padding-top: 1rem; border-top: 1px solid rgba(255, 255, 255, 0.18); }
    .edit-card { margin-bottom: 0.8rem; padding: 0.8rem; border: 1px solid var(--border); border-radius: 10px; background: rgba(0, 0, 0, 0.1); }
    .empty { padding: 2rem 1rem; text-align: center; color: var(--muted); }
  </style>
</head>
<body>
  <div class="wrap">
    <h1>{{ title }}</h1>
    {% if description %}
    <p class="desc cardlike">{{ description }}</p>
    {% endif %}

    <div class="card">
      {% if rows %}
      <ul>
        {% for r in rows %}
        <li>
          <div>
            <div class="name">{{ r.name }}</div>
            {% if r.item_desc %}
            <div class="file-desc">{{ r.item_desc }}</div>
            {% endif %}
            {% if show_admin %}
            <div class="path">{{ r.path_display }}</div>
            {% endif %}
            {% if not r.exists %}<span class="badge miss">文件不存在</span>{% else %}<span class="badge">{{ r.size }}</span>{% endif %}
          </div>
          <div style="display:flex;align-items:center;gap:0.5rem;flex-shrink:0;">
            {% if r.exists %}
            <a class="btn btn-primary" href="{{ r.download_url }}">下载</a>
            {% else %}
            <span class="btn btn-primary disabled">下载</span>
            {% endif %}
            {% if show_admin %}
            <form method="post" action="{{ url_for('remove', index=r.index) }}" onsubmit="return confirm('从分享列表中移除？');">
              <button type="submit" class="btn btn-danger">移除</button>
            </form>
            {% endif %}
          </div>
        </li>
        {% endfor %}
      </ul>
      {% else %}
      <div class="empty">还没有添加分享项。在本机打开此页可添加，或编辑 <code>shares.json</code>。</div>
      {% endif %}
    </div>

    {% if show_admin %}
    <div class="admin">
      <h2>本机管理 · 说明与分享项</h2>
      <form method="post" action="{{ url_for('settings') }}">
        <div class="row">
          <textarea name="description" placeholder="可选：给访问者显示的简要说明（例如：资料更新时间、联系说明等）">{{ description }}</textarea>
        </div>
        <button type="submit" class="btn btn-primary">保存简要说明</button>
      </form>
      <div style="height: 12px;"></div>
      <form method="post" action="{{ url_for('add') }}">
        <div class="row">
          <input type="text" name="path" placeholder="文件完整路径，例如 D:\资料\报告.pdf" required />
        </div>
        <div class="row">
          <input type="text" name="name" placeholder="显示名称（可空，默认用文件名）" />
        </div>
        <div class="row">
          <input type="text" name="item_desc" placeholder="文件简要说明（可空）" />
        </div>
        <button type="submit" class="btn btn-primary">添加到列表</button>
      </form>
      {% if rows %}
      <div class="edit-block">
        <h2>本机管理 · 修改单个文件</h2>
        {% for r in rows %}
        <form class="edit-card" method="post" action="{{ url_for('edit_item', index=r.index) }}">
          <div class="row">
            <input type="text" name="name" value="{{ r.name }}" placeholder="显示名称" />
          </div>
          <div class="row">
            <input type="text" name="item_desc" value="{{ r.item_desc }}" placeholder="文件简要说明（可空）" />
          </div>
          <button type="submit" class="btn btn-primary">保存该项</button>
        </form>
        {% endfor %}
      </div>
      {% endif %}
      {% if flash_ok %}<p class="msg ok">{{ flash_ok }}</p>{% endif %}
      {% if flash_err %}<p class="msg err">{{ flash_err }}</p>{% endif %}
    </div>
    {% endif %}
  </div>
</body>
</html>
"""


def human_size(n):
    if n < 1024:
        return f"{n} B"
    for u in ("KB", "MB", "GB", "TB"):
        n /= 1024.0
        if n < 1024:
            return f"{n:.1f} {u}"
    return f"{n:.1f} PB"


@app.route("/")
def index():
    cfg = load_config()
    title = cfg.get("title") or "局域网分享"
    description = (cfg.get("description") or "").strip()
    items = cfg.get("items") or []
    rows = []
    for i, it in enumerate(items):
        raw_path = (it.get("path") or "").strip()
        name = (it.get("name") or "").strip()
        item_desc = (it.get("item_desc") or "").strip()
        exists = False
        size = ""
        path_display = raw_path
        try:
            p = Path(raw_path).expanduser()
            if p.is_file():
                exists = True
                path_display = str(p.resolve())
                size = human_size(p.stat().st_size)
                if not name:
                    name = p.name
        except OSError:
            pass
        if not name:
            name = Path(raw_path).name or f"项目 {i + 1}"
        rows.append(
            {
                "index": i,
                "name": name,
                "item_desc": item_desc,
                "path_display": path_display,
                "exists": exists,
                "size": size,
                "download_url": url_for("download", index=i),
            }
        )
    flash_ok = request.args.get("ok")
    flash_err = request.args.get("err")
    return render_template_string(
        PAGE,
        title=title,
        description=description,
        rows=rows,
        show_admin=is_localhost(),
        flash_ok=flash_ok,
        flash_err=flash_err,
    )


@app.route("/download/<int:index>")
def download(index):
    cfg = load_config()
    items = cfg.get("items") or []
    if index < 0 or index >= len(items):
        abort(404)
    raw_path = (items[index].get("path") or "").strip()
    try:
        path = normalize_path(raw_path)
    except ValueError:
        abort(404)
    if not path.is_file():
        abort(404)
    return send_file(path, as_attachment=True, download_name=path.name)


@app.route("/add", methods=["POST"])
def add():
    if not is_localhost():
        abort(403)
    path_in = request.form.get("path", "")
    name_in = (request.form.get("name") or "").strip()
    item_desc = (request.form.get("item_desc") or "").strip()
    try:
        path = normalize_path(path_in)
    except ValueError:
        return redirect(url_for("index", err="路径无效"))
    if not path.is_file():
        return redirect(url_for("index", err="不是有效文件或文件不存在"))
    cfg = load_config()
    items = cfg.get("items") or []
    display = name_in or path.name
    items.append({"path": str(path), "name": display, "item_desc": item_desc})
    cfg["items"] = items
    save_config(cfg)
    return redirect(url_for("index", ok="已添加：" + display))


@app.route("/settings", methods=["POST"])
def settings():
    if not is_localhost():
        abort(403)
    cfg = load_config()
    desc = (request.form.get("description") or "").strip()
    cfg["description"] = desc
    save_config(cfg)
    return redirect(url_for("index", ok="已保存简要说明"))


@app.route("/edit/<int:index>", methods=["POST"])
def edit_item(index):
    if not is_localhost():
        abort(403)
    cfg = load_config()
    items = cfg.get("items") or []
    if index < 0 or index >= len(items):
        abort(404)
    item = items[index]
    raw_path = (item.get("path") or "").strip()
    fallback_name = Path(raw_path).name if raw_path else f"项目 {index + 1}"
    name = (request.form.get("name") or "").strip() or fallback_name
    item_desc = (request.form.get("item_desc") or "").strip()
    item["name"] = name
    item["item_desc"] = item_desc
    items[index] = item
    cfg["items"] = items
    save_config(cfg)
    return redirect(url_for("index", ok="已更新该项"))


@app.route("/remove/<int:index>", methods=["POST"])
def remove(index):
    if not is_localhost():
        abort(403)
    cfg = load_config()
    items = cfg.get("items") or []
    if index < 0 or index >= len(items):
        abort(404)
    items.pop(index)
    cfg["items"] = items
    save_config(cfg)
    return redirect(url_for("index", ok="已从列表移除"))


def main():
    if sys.platform == "win32":
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ip = lan_ipv4()
    print(f"本机访问: http://127.0.0.1:{PORT}/")
    print(f"局域网访问: http://{ip}:{PORT}/")
    print(f"配置文件: {CONFIG_PATH}")
    app.run(host="0.0.0.0", port=PORT, debug=False, threaded=True)


if __name__ == "__main__":
    main()
