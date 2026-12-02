# DevToolbox

[English](#devtoolbox) | [中文](#devtoolbox---程序员实用工具箱)

A lightweight, single-page developer utility toolbox built with **Python Flask**. Designed with a dark theme and zero-config setup—ready to run out of the box on localhost or LAN.

## Features

- **Timestamp Converter**: Convert between 10-digit (seconds) / 13-digit (milliseconds) timestamps and formatted datetimes with timezone support.
- **JSON Formatter**: Format (4-space indent) and minify JSON.
- **Encoder / Decoder**: Base64, URL, and Unicode encoding/decoding.
- **Password Generator**: Generate random passwords (4–128 chars) with customizable uppercase, lowercase, digits, and symbols.
- **UUID Generator**: Batch generate UUID v4 (1–50 items).
- **Hash Calculator**: Compute MD5, SHA1, and SHA256 hashes.
- **Text Diff**: Line-by-line diff with options to ignore trailing whitespace and blank lines, plus diff statistics.
- **HTTP Client**:
  - Supports `GET`, `POST`, `PUT`, `PATCH`, `DELETE`.
  - **cURL Import / Export**: Paste `curl` commands (including multiline) to auto-fill, or export the current request as a `curl` command.
  - **Query Params & Body**: Dedicated Query Params editor for all methods; Body supports `none`, `form-data`, `x-www-form-urlencoded`, and `JSON`.
  - **Proxy Support**: Supports HTTP/HTTPS/SOCKS proxies (auto-direct for loopback addresses).
  - **Response Tabs**: Switch between Response Body and Response Headers.

## Prerequisites

### 1. Install Python

Requires **Python 3.9+** (uses the built-in `zoneinfo` module).

- **Windows / macOS**: Download from [python.org/downloads](https://www.python.org/downloads/).
  > On Windows, make sure to check **Add Python to PATH** during installation.
- **Linux (Ubuntu / Debian)**:
  ```bash
  sudo apt update && sudo apt install -y python3 python3-pip python3-venv
  ```

Verify installation:

```bash
python --version
# or
python3 --version
```

### 2. Clone the Repository

```bash
git clone <your-repo-url>
cd devtoolbox
```

### 3. Install Dependencies

Create and activate a virtual environment (optional):

```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

# Linux / macOS
source .venv/bin/activate
```

Install Flask:

```bash
pip install flask
```

> To use `socks4://` or `socks5://` proxies in the HTTP Client, also install `PySocks`:
> ```bash
> pip install PySocks
> ```

## Running the App

```bash
python app.py
```

Once started, access it at:
- Local: `http://127.0.0.1:5000`
- LAN: `http://<your-lan-ip>:5000`

## Project Structure

```text
devtoolbox/
├── app.py                  # Flask backend & API routes
├── templates/
│   └── index.html          # Single-page frontend (HTML/CSS/JS)
├── Makefile                # Local helper commands
└── README.md               # Documentation
```

## License

Feel free to use, modify, and distribute. Consider adding a `LICENSE` file (e.g., MIT License) before publishing.

---

# DevToolbox - 程序员实用工具箱

一个基于 **Python Flask** 构建的轻量级本地程序员实用工具箱，采用深色主题单页设计，开箱即用，支持本机与局域网访问。

## 功能特性

- **时间戳转换**：支持秒级（10位）/ 毫秒级（13位）时间戳与日期时间互转，支持常见时区选择。
- **JSON 工具**：支持 JSON 格式化（4 空格缩进）与压缩。
- **编解码工具**：支持 Base64、URL、Unicode 编码与解码。
- **随机密码生成**：支持 4–128 位长度，自由组合大写字母、小写字母、数字与特殊符号。
- **UUID 生成**：支持批量生成 UUID v4（1–50 个）。
- **哈希计算**：一键计算文本的 MD5、SHA1、SHA256 值。
- **文本对比（Diff）**：支持逐行对比、忽略行尾空白、忽略空行，提供增删统计与可视化 Diff 视图。
- **HTTP 快捷请求**：
  - 支持 `GET` / `POST` / `PUT` / `PATCH` / `DELETE`。
  - **导入 / 导出 cURL**：支持粘贴多行 `curl` 命令一键解析填充，或将当前请求导出为 `curl` 命令。
  - **Query 参数与请求体**：支持所有请求方法的 Query 参数配置；请求体支持 `none`、`form-data`、`x-www-form-urlencoded`、`JSON`。
  - **代理支持**：支持 HTTP/HTTPS/SOCKS 代理（本机回环地址自动直连）。
  - **响应 Tab 切换**：支持响应体与响应头切换查看。

## 环境准备

### 1. 下载并安装 Python

本项目使用了 Python 标准库 `zoneinfo`，需要 **Python 3.9 及以上版本**。

- **Windows / macOS**：前往 [Python 官网下载页面](https://www.python.org/downloads/) 下载安装包并安装。
  > Windows 安装时请务必勾选底部的 **Add Python to PATH**。
- **Linux (Ubuntu / Debian)**：
  ```bash
  sudo apt update && sudo apt install -y python3 python3-pip python3-venv
  ```

安装完成后，可在终端验证版本：

```bash
python --version
# 或
python3 --version
```

### 2. 获取项目代码

```bash
git clone <你的仓库地址>
cd devtoolbox
```

### 3. 安装依赖

建议先创建并激活虚拟环境（可选）：

```bash
python -m venv .venv

# Windows 激活
.venv\Scripts\activate

# Linux / macOS 激活
source .venv/bin/activate
```

安装 Flask：

```bash
pip install flask
```

> 如需在「HTTP 快捷请求」中使用 `socks4://` 或 `socks5://` 代理，请额外安装 `PySocks`：
> ```bash
> pip install PySocks
> ```

## 启动项目

```bash
python app.py
```

启动成功后即可访问：
- 本机访问：`http://127.0.0.1:5000`
- 局域网访问：`http://<本机局域网IP>:5000`

## 目录结构

```text
devtoolbox/
├── app.py                  # Flask 后端服务与 API 路由
├── templates/
│   └── index.html          # 前端单页应用（HTML/CSS/JS）
├── Makefile                # 本地快捷命令
└── README.md               # 项目说明文档
```

## 开源协议

欢迎自由使用、修改与分发，建议在开源前根据需要添加 `LICENSE` 文件（如 MIT License）。
