<p align="center">
  <img src="docs/images/app-icon.png" alt="Bili CC Extractor 的 macOS 应用图标" width="72">
</p>

<h1 align="center">Bili CC Extractor</h1>

<p align="center">粘贴 B 站链接或 BV 号，选择字幕轨，复制全文或下载 SRT。</p>

<p align="center">
  <a href="backend/app.py"><img src="https://img.shields.io/badge/Python-306998?style=flat&amp;logo=python&amp;logoColor=white" alt="Python"></a>
  <a href="backend/app.py"><img src="https://img.shields.io/badge/FastAPI-00766C?style=flat&amp;logo=fastapi&amp;logoColor=white" alt="FastAPI"></a>
  <a href="backend/requirements.txt"><img src="https://img.shields.io/badge/Uvicorn-3A5160?style=flat" alt="Uvicorn"></a>
  <a href="backend/static/app.js"><img src="https://img.shields.io/badge/JavaScript-364154?style=flat&amp;logo=javascript&amp;logoColor=white" alt="JavaScript"></a>
</p>

<p align="center">
  <a href="#在电脑上运行">启动本机版</a> ·
  <a href="https://github.com/dyxiguajun/bili-cc-server#部署到-nas">部署服务端版</a> ·
  <a href="https://github.com/dyxiguajun/bili-cc-extractor/releases">版本记录与源码</a> ·
  <a href="#技术栈与源码">技术栈与源码</a>
</p>

<p align="center">
  <img src="docs/images/extractor.png" alt="本机版网页：输入 BV 号后选择中文字幕轨，预览字幕，再一键复制或下载 SRT" width="700">
  <br><sub>本机网页预览。BV 号、标题和字幕来自本地示例，未请求 B 站。</sub>
</p>

程序在本机启动网页。输入视频链接或 BV 号后，可以查看标题和封面、切换 B 站已有的字幕轨，再复制字幕或保存为 SRT。

## 选择版本

| 你怎么用 | 从哪里开始 |
| --- | --- |
| 在一台电脑上粘贴视频链接或 BV 号，复制字幕或下载 SRT | [本机版](#在电脑上运行)。用 Python 启动本机网页。 |
| 在 Chrome 里点一下当前视频，从 Android 分享提取，或让多台设备共用 | [服务端版](https://github.com/dyxiguajun/bili-cc-server#部署到-nas)。在 NAS 或 Linux 上用 Docker Compose 部署，客户端通过 HTTPS 连接。 |

## 在电脑上运行

需要 Python 3.10 或更新版本。建议克隆仓库或下载并解压 [main 分支源码](https://github.com/dyxiguajun/bili-cc-extractor/archive/refs/heads/main.zip)。

相比 [v1.3.2](https://github.com/dyxiguajun/bili-cc-extractor/releases/tag/v1.3.2)，主分支按所选轨道的语言标记校验中、英、日文字幕，不再默认第一轨是中文。导出 SRT 时，同一时间段的多行字幕会保留在一起。请求封面、头像和字幕文件时不再携带登录 Cookie。

| 系统 | 启动方式 |
| --- | --- |
| Windows | 双击 `Start Windows.bat`。 |
| macOS | 打开 `Bili CC Extractor.app`。也可以在仓库根目录运行 `bash scripts/start-macos.sh`。 |
| Linux | 在仓库根目录运行 `bash scripts/start-linux.sh`。 |

首次启动会安装依赖。打开 <http://127.0.0.1:8000/>，粘贴 BV 号或含 BV 号的视频链接，点「提取」。多分 P 视频请保留 `?p=2` 这样的参数；只有 `b23.tv` 短链接时，先在浏览器打开，再复制完整地址。

关闭网页不会停止后台服务。要退出，请在网页的头像菜单里选「关闭程序」。macOS 启动器的更多说明见 [README-macOS.txt](README-macOS.txt)。

## 视频需要登录时

点「扫码登录」，在哔哩哔哩 App 里扫描二维码并确认。默认勾选「记住我」；取消勾选后，本次扫码登录只在服务运行期间有效。用启动脚本时，保存的 Cookie 位于项目的 `backend/.bili_cookie`；用 macOS App 时，位于 `~/Library/Application Support/Bili CC Extractor/backend/.bili_cookie`。

头像菜单里可选「清空Cookie」删除已保存的登录信息，也可用「手动Cookie」作为备用。调试或截图时请隐藏 Cookie。

## 技术栈与源码

| 功能 | 实现 |
| --- | --- |
| 本机服务 | [FastAPI 入口](backend/app.py) 处理提取请求和 SRT 下载，由 [Uvicorn](backend/requirements.txt) 运行。 |
| 字幕处理 | [Python 字幕模块](backend/bili.py) 解析视频分 P、获取字幕轨并格式化时间码。 |
| 网页交互 | [页面模板](backend/templates/index.html) 和 [前端脚本](backend/static/app.js) 提供预览、切轨和复制。 |

## 开发

运行服务后可在 <http://127.0.0.1:8000/docs> 查看 FastAPI 接口。macOS 启动器的分发包可以通过 [打包脚本](scripts/package-macos.sh)生成。项目自有源码采用 [MIT + NO CLAUDE (MITNC-1.0)](LICENSE)。

想在 MCP 客户端搜索 B 站视频或读取 CC 字幕，可以用 [GPTCH Search MCP](https://github.com/dyxiguajun/gptch-search-mcp#各平台能读什么)。
