<div align="center">

# LanShare · 局域网文件分享

> 🔗 在同一 WiFi / 网段内快速分享文件 —— 开箱即用，无需注册，无需云盘。

[![平台](https://img.shields.io/badge/平台-Windows-blue?logo=windows)](https://github.com/indigo-mxx/LanShare-WIFI)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python)](https://python.org)
[![Flask](https://img.shields.io/badge/Flask-3.0%2B-000?logo=flask)](https://flask.palletsprojects.com)
[![License](https://img.shields.io/badge/License-MIT-22AA55)](LICENSE)
[![GitHub](https://img.shields.io/badge/GitHub-LanShare--WIFI-181717?logo=github)](https://github.com/indigo-mxx/LanShare-WIFI)

</div>

---

## ⚡ 30 秒快速开始

1. 在 [Releases](https://github.com/indigo-mxx/LanShare-WIFI/releases) 下载最新的 `LanShare-v*.zip` 并解压。
2. 双击 `LanShare.exe`，添加要分享的文件后点击「启动分享服务」。
3. 将窗口显示的局域网地址（例如 `http://192.168.1.100:8080/`）发送给同一 Wi‑Fi / 网段中的接收方。
4. 接收方用浏览器打开该地址即可下载；结束后点击「停止服务」。

> 文件始终由你的电脑直接提供，不会上传到云端，也不需要接收方安装客户端。

---

## 📖 项目介绍

**LanShare** 是一个轻量级、开箱即用的**局域网文件分享工具**。

你在工作和生活中是否遇到过这些场景？

- 👥 同事找你要一个大文件，U 盘拷贝太慢，微信/QQ 有大小限制
- 📱 想给手机传个文件，数据线不在手边
- 💻 多台电脑之间需要临时交换文件
- 🏠 在家庭局域网里分享照片、视频

打开 LanShare，选择文件，启动服务 —— **同网段的任何设备（电脑、手机、平板）打开浏览器就能下载**。文件通过局域网直传，速度取决于你的路由器带宽，**不经过任何第三方服务器**。

### ✨ 功能亮点

| 特性 | 说明 |
|:---|:---|
| ⚡ **无需安装** | 提供单文件 exe，双击即用，无需 Python 环境 |
| 🔒 **本地直传** | 文件不经过互联网，只在你的局域网内传输 |
| 🖥️ **图形界面** | 添加/删除文件、启动/停止服务，全部可视化操作 |
| 🌐 **浏览器下载** | 接收方不需要任何客户端，打开网页就能下载 |
| 🎨 **深色主题** | 美观的暗色自适应界面，手机电脑都适用 |
| 🔐 **本机管理** | 管理面板仅限本机访问，访客只能下载 |
| 📂 **不限大小** | 没有文件大小限制，取决于你的磁盘和网络 |
| ⚙️ **即时生效** | 增加或删除分享项后，访客刷新页面即同步 |

---

## 📥 安装

### 方式一：下载发布包（推荐，仅 Windows）

这是最简单的使用方式，**无需安装 Python**。

从 [Releases](https://github.com/indigo-mxx/LanShare-WIFI/releases) 页面下载最新版的发布包：

| 文件 | 说明 |
|:---|:---|
| `LanShare-v1.0.0.zip` | 压缩包，解压到任意目录即可使用 |
| `LanShare-v1.0.0/` | 解压好的文件夹（如果下载了 zip 需要先解压） |

发布包内含：

```
LanShare-v1.0.0/
├── LanShare.exe      ← 主程序，双击运行
├── shares.json       ← 分享列表配置（自动管理）
└── 使用说明.txt      ← 快速入门指南
```

> ⚠️ Windows 可能会弹出 Defender 警告，点击「仍要运行」即可。这是 PyInstaller 打包程序的正常现象。

### 方式二：从源码运行（Windows / macOS / Linux）

需要 [Python 3.10 或更高版本](https://www.python.org/downloads/)。

```bash
# 1. 克隆或下载本项目
git clone https://github.com/indigo-mxx/LanShare-WIFI.git
cd LanShare-WIFI

# 2. 安装依赖（仅 Flask）
pip install -r requirements.txt

# 3. 启动方式任选其一
python gui.py       # ✅ 图形界面模式（推荐）
python app.py       # 纯命令行 + 浏览器管理
```

> 💡 你也可以直接双击 `run.bat`（Windows），它会自动检查依赖并启动图形界面。

---

## 🎯 使用指南

### 第一步：选择要分享的文件

运行后，你会在图形界面中看到文件列表管理区：

1. 点击 **「添加文件…」** 按钮，选择要分享的文件（可多选）
2. 选中的文件会出现在列表中，显示名称、说明和路径
3. **双击**列表中的任意一行，可以修改显示名称和文件说明
4. 选中文件后点击 **「移除选中」** 可从列表中删除

> 所有修改**自动保存**到 `shares.json`，无需手动操作。

### 第二步：启动分享服务

1. 点击 **「启动分享服务」** 按钮
2. 界面会显示两个地址：

```
本机访问:   http://127.0.0.1:8080/
局域网访问: http://192.168.x.x:8080/
```

### 第三步：其他人下载

同 WiFi / 同网段的其他设备（电脑、手机、平板）：

1. 打开**浏览器**
2. 输入上一步显示的**局域网访问地址**（如 `http://192.168.1.100:8080/`）
3. 看到文件列表，点击 **「下载」** 即可获取文件

> 📱 手机扫码不方便？直接在浏览器输入地址即可，页面自适应手机屏幕。

### 第四步：用完关闭

点击 **「停止服务」** 关闭 HTTP 端口，或直接关闭窗口。

---

### 🌐 Web 管理模式（进阶）

如果你更习惯用浏览器管理，可以直接运行 `python app.py`：

- 在本机浏览器打开 `http://127.0.0.1:8080/`
- 页面底部会显示管理面板，可修改说明、添加/删除文件
- **管理面板仅本机（127.0.0.1）可见**，其他设备访问只能下载

---

## ⚙️ 自定义配置

### 端口修改

默认端口是 `8080`，如果被占用可通过环境变量修改：

```bash
# Windows CMD
set SHARE_PORT=9000 && python app.py

# PowerShell
$env:SHARE_PORT=9000; python gui.py

# Linux / macOS
SHARE_PORT=9000 python app.py
```

### 配置文件（shares.json）

`shares.json` 与 exe 放在同一目录。如果不存在，程序会自动生成：

```json
{
  "title": "局域网分享",
  "description": "可选：给访客看到的简要说明",
  "items": [
    {
      "path": "D:\\文档\\报告.pdf",
      "name": "年度报告",
      "item_desc": "2026 年版"
    }
  ]
}
```

> 也可以直接用图形界面管理，无需手动编辑 JSON。

---

## 🏗️ 构建与发布

### 构建 exe

需要 Python 环境和 PyInstaller：

```powershell
# 1. 安装打包依赖
pip install -r requirements-build.txt

# 2. 执行构建（会自动在桌面创建快捷方式）
powershell -ExecutionPolicy Bypass -File .\build.ps1
```

构建产物在 `dist/LanShare.exe`，约 16 MB。

### 制作发布包

构建完成后，运行发布脚本自动生成分发包：

```powershell
# 默认打包为 LanShare-v1.0.0（zip + 文件夹）
powershell -ExecutionPolicy Bypass -File .\scripts\release.ps1

# 指定版本号
powershell -ExecutionPolicy Bypass -File .\scripts\release.ps1 -Version "1.1.0"

# 跳过构建步骤（如果 exe 已存在）
powershell -ExecutionPolicy Bypass -File .\scripts\release.ps1 -SkipBuild
```

产物在 `dist/` 目录下：

```
dist/
├── .gitkeep
├── LanShare-v1.0.0/       # 📦 解压即用的发布包
│   ├── LanShare.exe
│   ├── shares.json
│   └── 使用说明.txt
└── LanShare-v1.0.0.zip    # 🗜️ 压缩包，方便分发
```

---

## 📁 项目结构

```
LanShare-WIFI/
├── app.py                 # Flask Web 服务 + 网页路由（源码，不动）
├── gui.py                 # tkinter 图形界面（源码，不动）
├── shares.json            # 分享列表配置（自动管理 / 可手动编辑）
├── requirements.txt       # 运行依赖（flask）
├── requirements-build.txt # 打包依赖（pyinstaller）
├── LanShare.spec          # PyInstaller 配置文件
├── build.ps1              # exe 构建脚本
├── run.bat                # 一键启动脚本（Windows 双击）
├── scripts/
│   ├── release.ps1        # 发布打包脚本 → 生成 zip + 解压包
│   └── use_guide.txt      # 发布包内置的快速入门说明
├── .gitignore
├── LICENSE
├── README.md
└── dist/                  # 构建 / 发布产物（git 忽略内容）
    ├── .gitkeep           # 占位，保持文件夹被 git 跟踪
    ├── LanShare-v1.0.0/   # 📦 生成的发布包（解压目录）
    └── LanShare-v1.0.0.zip # 🗜️ 生成的压缩包
```

---

## ❓ 常见问题

<details>
<summary><b>Q: 其他设备打不开网页？</b></summary>

- 确保所有设备连接的是**同一个路由器 / 同一个交换机 / 同一个 WiFi**
- Windows 防火墙可能拦截了端口，请添加入站规则放行 `8080`（或其他自定义端口）
- 如果电脑开启了 VPN，请关闭后再试
- 运行 `python app.py` 查看打印的 IP 地址，确认该地址在你的局域网网段内
</details>

<details>
<summary><b>Q: 端口冲突怎么办？</b></summary>

设置环境变量 `SHARE_PORT=9000`（或其他数值）后再启动。
</details>

<details>
<summary><b>Q: 文件路径变了，页面上显示「文件不存在」？</b></summary>

通过 GUI 重新添加文件即可。也可以编辑 `shares.json` 修正路径。
</details>

<details>
<summary><b>Q: 能在公司内网用吗？</b></summary>

可以。只要你和同事在同一个局域网段内（通常是连同一个公司 WiFi 或接到同一个交换机），就能互相访问。
</details>

<details>
<summary><b>Q: exe 被 Windows Defender 报毒？</b></summary>

PyInstaller 打包的 exe 有时会被 Defender 误报。可以：
- 点击「仍要运行」
- 或者添加到 Defender 排除项
- 或者使用源码运行（方式二）
</details>

<details>
<summary><b>Q: 下载速度怎么样？</b></summary>

速度取决于你的路由器 / 交换机带宽。千兆局域网下，理论速度约 100 MB/s（实际取决于硬盘和文件大小）。远快于云盘和即时通讯软件。
</details>

<details>
<summary><b>Q: 非 Windows 用户怎么用？</b></summary>

exe 仅限 Windows。macOS / Linux 用户请使用「方式二：从源码运行」。
</details>

---

## 🔒 安全须知

- ✅ 文件**仅通过 HTTP 在局域网内传输**，不经过互联网或任何第三方服务器
- ✅ 管理功能（添加/删除/编辑）**仅限本机（localhost）** 操作，访客只能下载
- ⚠️ HTTP 是明文协议，**不建议在公共 WiFi（咖啡厅、机场等）分享敏感文件**
- ⚠️ 分享完成后请及时关闭服务
- ⚠️ `shares.json` 保存的是本机的绝对文件路径。公开代码、截图或提交 Git 前，请确认其中不含个人目录、客户名称或其他不应公开的信息；仓库中的版本应保持为无分享项的模板。

---

## 🧩 技术栈

| 层 | 技术 |
|:---|:---|
| 后端 | Python 3.10+ / Flask 3.0+ |
| 前端 | Jinja2 服务端渲染 + 纯 CSS 深色主题 |
| GUI | tkinter（Python 标准库） |
| 打包 | PyInstaller（单文件 exe） |

---

## 📄 License

[MIT](LICENSE) — 可以自由使用、修改、商用。

---

<div align="center">

**如果觉得有用，欢迎 ⭐ Star 支持！**

</div>
