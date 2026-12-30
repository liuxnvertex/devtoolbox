# DevToolbox - 程序员实用工具箱

一个基于 **Python Flask** 构建的轻量级本地程序员实用工具箱，采用深色主题单页设计，开箱即用，支持本机与局域网访问。

## 功能特性

- **时间戳转换**：支持 10 位秒级、13 位毫秒级时间戳与日期时间互转，默认使用北京时间（`Asia/Shanghai`）。转换后同时显示标准时间、含毫秒、斜杠、中文星期、紧凑格式、ISO 8601 和 RFC 2822，每行可单独复制。
  - 将日期时间转为时间戳时，秒级和毫秒级结果分行显示。点击对应的「复制」即可复制数值，不含单位和时区。
  - 在「目标时区」选择常用时区，或选「自定义时区」输入城市时区（如 `Australia/Sydney`）或固定偏移（如 `UTC+05:45`）。切换时区会自动刷新结果。城市时区按对应日期计算夏令时，固定偏移不随季节变化。
- **JSON 工具**：支持 JSON 格式化（4 空格缩进）与压缩。
- **编解码工具**：支持 Base64、URL、Unicode 编码与解码。
- **字符串长度**：在浏览器内实时统计字符数（字素簇）、Unicode 码点数、JavaScript `.length`（UTF-16 码元数）和 UTF-8 字节数。空格和换行均计入，换行按 LF 计算。
- **URL 提取**：从文本中实时提取以 `http://`、`https://`、`ftp://` 或 `www.` 开头的链接，按原文顺序逐行输出，支持自动去重和一键复制。所有处理均在浏览器内完成，不访问链接。
- **随机密码生成**：支持 4–128 位长度，自由组合大写字母、小写字母、数字与特殊符号。
- **UUID 生成**：支持批量生成 UUID v4（1–50 个）。
- **JWT 密钥生成**：在浏览器内生成 HS256、HS384、HS512 的 HMAC 签名密钥，支持复制十六进制结果。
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

安装 Flask 和时区数据（尤其是未自带时区数据库的 Windows 系统）：

```bash
pip install flask tzdata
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
