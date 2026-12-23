<p align="center">
  <img src="docs/images/app-icon.png" alt="Bili CC Extractor 的 macOS 应用图标" width="104">
</p>

<h1 align="center">Bili CC Extractor</h1>

<p align="center">在电脑上打开 B 站链接，复制字幕或下载 SRT。</p>

<p align="center">
  <a href="#在电脑上运行">启动本机版</a> ·
  <a href="https://github.com/dyxiguajun/bili-cc-server#部署到-nas">部署服务端版</a> ·
  <a href="https://github.com/dyxiguajun/bili-cc-extractor/releases">版本记录与源码</a>
</p>

输入视频链接或 BV 号后，可以查看标题和封面、切换已有字幕轨，再复制字幕或保存为 SRT。程序在本机启动网页，已有字幕来自 B 站。

## 选择版本

| 你怎么用 | 从哪里开始 |
| --- | --- |
| 在一台电脑上粘贴视频链接或 BV 号，复制字幕或下载 SRT | [本机版](#在电脑上运行)。用 Python 启动本机网页。 |
| 在 Chrome 里点一下当前视频，从 Android 分享提取，或让多台设备共用 | [服务端版](https://github.com/dyxiguajun/bili-cc-server#部署到-nas)。在 NAS 或 Linux 上用 Docker Compose 部署，客户端通过 HTTPS 连接。 |

## 在电脑上运行

需要 Python 3.10 或更新版本。克隆仓库或从 Releases 下载源码后，按系统启动。

| 系统 | 启动方式 |
| --- | --- |
| Windows | 双击 `Start Windows.bat`。 |
| macOS | 打开 `Bili CC Extractor.app`。也可以在仓库根目录运行 `bash scripts/start-macos.sh`。 |
| Linux | 在仓库根目录运行 `bash scripts/start-linux.sh`。 |

首次启动会安装依赖。服务起来后访问 <http://127.0.0.1:8000/>。要结束后台服务，可在网页的头像菜单里选「关闭程序」。macOS 启动器的更多说明见 [README-macOS.txt](README-macOS.txt)。

## 视频需要登录时

点「扫码登录」，在哔哩哔哩 App 里扫描二维码并确认。会话保存在本机的 `backend/.bili_cookie`。调试或截图时请隐藏 Cookie，手动 Cookie 入口可作为备用。

## 开发

运行服务后可在 <http://127.0.0.1:8000/docs> 查看 FastAPI 接口。macOS 启动器的分发包可以通过 [打包脚本](scripts/package-macos.sh)生成。项目自有源码采用 [MIT + NO CLAUDE (MITNC-1.0)](LICENSE)。

想在 MCP 客户端搜索 B 站视频或读取 CC 字幕，可以用 [GPTCH Search MCP](https://github.com/dyxiguajun/gptch-search-mcp#各平台能读什么)。
