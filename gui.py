# -*- coding: utf-8 -*-
"""
图形界面：选择要分享的文件、保存列表、启动/停止局域网网页服务。
双击运行：python gui.py
"""
from __future__ import annotations

import sys
import threading
from pathlib import Path
from tkinter import filedialog, messagebox, simpledialog, ttk

import tkinter as tk
from werkzeug.serving import make_server

from app import CONFIG_PATH, PORT, app, lan_ipv4, load_config, save_config


class ShareGUI:
    def __init__(self) -> None:
        self.root = tk.Tk()
        self.root.title("局域网文件分享")
        self.root.minsize(640, 420)
        self.root.geometry("780x480")

        self.title_var = tk.StringVar(value="局域网分享")
        self.desc_var = tk.StringVar(value="")
        self.items: list[dict] = []
        self._http = None  # werkzeug BaseWSGIServer from make_server()
        self._http_thread: threading.Thread | None = None

        self._build()
        self._load_from_disk()

    def _build(self) -> None:
        pad = {"padx": 10, "pady": 6}
        top = ttk.Frame(self.root)
        top.pack(fill=tk.X, **pad)

        ttk.Label(top, text="网页标题：").pack(side=tk.LEFT)
        ent = ttk.Entry(top, textvariable=self.title_var, width=40)
        ent.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(4, 8))

        ttk.Button(top, text="保存到 shares.json", command=self._save_clicked).pack(side=tk.RIGHT)

        desc_row = ttk.Frame(self.root)
        desc_row.pack(fill=tk.X, padx=10, pady=(0, 6))
        ttk.Label(desc_row, text="简要说明：").pack(side=tk.LEFT)
        ttk.Entry(desc_row, textvariable=self.desc_var).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(4, 0))

        mid = ttk.Frame(self.root)
        mid.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 6))

        cols = ("name", "item_desc", "path")
        self.tree = ttk.Treeview(mid, columns=cols, show="headings", selectmode="browse")
        self.tree.heading("name", text="显示名称")
        self.tree.heading("item_desc", text="文件说明")
        self.tree.heading("path", text="文件路径")
        self.tree.column("name", width=180, stretch=False)
        self.tree.column("item_desc", width=180, stretch=True)
        self.tree.column("path", width=360, stretch=True)

        sy = ttk.Scrollbar(mid, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=sy.set)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        sy.pack(side=tk.RIGHT, fill=tk.Y)

        self.tree.bind("<Double-1>", self._edit_selected)

        btn_row = ttk.Frame(self.root)
        btn_row.pack(fill=tk.X, padx=10, pady=(0, 6))

        ttk.Button(btn_row, text="添加文件…", command=self._add_files).pack(side=tk.LEFT, padx=(0, 6))
        ttk.Button(btn_row, text="编辑选中", command=self._edit_selected).pack(side=tk.LEFT, padx=(0, 6))
        ttk.Button(btn_row, text="移除选中", command=self._remove_selected).pack(side=tk.LEFT, padx=(0, 6))
        ttk.Label(
            btn_row,
            text="提示：双击一行可改名称和文件说明",
            foreground="gray",
        ).pack(side=tk.LEFT, padx=(12, 0))

        bot = ttk.LabelFrame(self.root, text="局域网服务", padding=8)
        bot.pack(fill=tk.X, padx=10, pady=(0, 10))

        self.status_var = tk.StringVar(value="服务未启动")
        ttk.Label(bot, textvariable=self.status_var, wraplength=720).pack(anchor=tk.W)

        row2 = ttk.Frame(bot)
        row2.pack(fill=tk.X, pady=(6, 0))
        self.btn_start = ttk.Button(row2, text="启动分享服务", command=self._start_server)
        self.btn_start.pack(side=tk.LEFT, padx=(0, 6))
        self.btn_stop = ttk.Button(row2, text="停止服务", command=self._stop_server, state=tk.DISABLED)
        self.btn_stop.pack(side=tk.LEFT)

        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

    def _load_from_disk(self) -> None:
        cfg = load_config()
        self.title_var.set(cfg.get("title") or "局域网分享")
        self.desc_var.set((cfg.get("description") or "").strip())
        raw = cfg.get("items") or []
        self.items = []
        for it in raw:
            p = (it.get("path") or "").strip()
            if not p:
                continue
            name = (it.get("name") or "").strip()
            item_desc = (it.get("item_desc") or "").strip()
            self.items.append({"path": p, "name": name, "item_desc": item_desc})
        self._refresh_tree()

    def _cfg_dict(self) -> dict:
        return {
            "title": self.title_var.get().strip() or "局域网分享",
            "description": self.desc_var.get().strip(),
            "items": list(self.items),
        }

    def _save_to_disk(self) -> None:
        save_config(self._cfg_dict())

    def _save_clicked(self) -> None:
        try:
            self._save_to_disk()
            messagebox.showinfo("已保存", f"已写入：\n{CONFIG_PATH}")
        except OSError as e:
            messagebox.showerror("保存失败", str(e))

    def _refresh_tree(self) -> None:
        for iid in self.tree.get_children():
            self.tree.delete(iid)
        for i, it in enumerate(self.items):
            p = it["path"]
            path_obj = Path(p)
            name = (it.get("name") or "").strip() or (path_obj.name if p else f"项 {i + 1}")
            item_desc = (it.get("item_desc") or "").strip()
            self.tree.insert("", tk.END, iid=str(i), values=(name, item_desc, p))

    def _selected_index(self) -> int | None:
        sel = self.tree.selection()
        if not sel:
            return None
        try:
            return int(sel[0])
        except (ValueError, IndexError):
            return None

    def _existing_paths_norm(self) -> set[str]:
        out = set()
        for it in self.items:
            try:
                out.add(str(Path(it["path"]).expanduser().resolve()))
            except OSError:
                out.add(it["path"])
        return out

    def _add_files(self) -> None:
        paths = filedialog.askopenfilenames(title="选择要分享的文件（可多选）")
        if not paths:
            return
        seen = self._existing_paths_norm()
        added = 0
        for fp in paths:
            try:
                resolved = str(Path(fp).expanduser().resolve())
            except OSError:
                resolved = fp
            if resolved in seen:
                continue
            seen.add(resolved)
            self.items.append({"path": resolved, "name": Path(resolved).name, "item_desc": ""})
            added += 1
        if added == 0:
            messagebox.showinfo("提示", "所选文件已在列表中。")
            return
        self._refresh_tree()
        self._save_to_disk()

    def _remove_selected(self) -> None:
        idx = self._selected_index()
        if idx is None:
            messagebox.showinfo("提示", "请先在列表中选中一行。")
            return
        if not messagebox.askyesno("确认", "从分享列表中移除该项？"):
            return
        self.items.pop(idx)
        self._refresh_tree()
        self._save_to_disk()

    def _edit_selected(self, _event=None) -> None:
        idx = self._selected_index()
        if idx is None:
            return
        cur = self.items[idx]
        cur_name = (cur.get("name") or "").strip() or Path(cur["path"]).name
        cur_desc = (cur.get("item_desc") or "").strip()
        new_name = simpledialog.askstring("显示名称", "下载页上显示的名称：", initialvalue=cur_name, parent=self.root)
        if new_name is None:
            return
        new_desc = simpledialog.askstring("文件说明", "该文件的简要说明（可空）：", initialvalue=cur_desc, parent=self.root)
        if new_desc is None:
            return
        new_name = new_name.strip()
        if not new_name:
            new_name = Path(cur["path"]).name
        self.items[idx]["name"] = new_name
        self.items[idx]["item_desc"] = new_desc.strip()
        self._refresh_tree()
        self._save_to_disk()

    def _set_server_ui(self, running: bool) -> None:
        ip = lan_ipv4()
        if running:
            self.status_var.set(
                f"已启动 · 本机 http://127.0.0.1:{PORT}/  ·  局域网 http://{ip}:{PORT}/\n"
                f"其他电脑请用浏览器打开上述局域网地址；列表保存在 {CONFIG_PATH}"
            )
            self.btn_start.configure(state=tk.DISABLED)
            self.btn_stop.configure(state=tk.NORMAL)
        else:
            self.status_var.set("服务未启动")
            self.btn_start.configure(state=tk.NORMAL)
            self.btn_stop.configure(state=tk.DISABLED)

    def _start_server(self) -> None:
        if self._http is not None:
            return
        self._save_to_disk()
        try:
            self._http = make_server("0.0.0.0", PORT, app, threaded=True)
        except OSError as e:
            messagebox.showerror("启动失败", f"端口 {PORT} 可能被占用：\n{e}\n\n可设置环境变量 SHARE_PORT 后重试。")
            self._http = None
            return

        self._http_thread = threading.Thread(target=self._http.serve_forever, daemon=True)
        self._http_thread.start()
        self._set_server_ui(True)

    def _stop_server(self) -> None:
        if self._http is None:
            return
        try:
            self._http.shutdown()
        except Exception:
            pass
        try:
            self._http.server_close()
        except Exception:
            pass
        self._http = None
        self._http_thread = None
        self._set_server_ui(False)

    def _on_close(self) -> None:
        self._stop_server()
        self.root.destroy()

    def run(self) -> None:
        self.root.mainloop()


def main() -> None:
    if sys.platform == "win32":
        try:
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass
    ShareGUI().run()


if __name__ == "__main__":
    main()
