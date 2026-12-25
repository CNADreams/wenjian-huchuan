# 手机互传（PhoneShare）

手机与电脑互传文件的 Windows 小工具：电脑运行一个本地 HTTP 服务，手机通过浏览器访问，即可浏览、上传、下载文件。可选通过 Cloudflare 临时隧道把本机服务映射为公网 HTTPS 地址。

本仓库只包含源代码，不包含任何真实口令、公网地址、设备记录、消息记录、日志或用户文件。

## 目录结构

```text
server/
  serve.py                  核心 HTTP 服务（单文件）
  public-tunnel.ps1         Cloudflare 临时隧道启动/查询脚本
  public-tunnel-silent.vbs  隧道静默启动包装
  watchdog.ps1              服务与隧道自检脚本
  watchdog.vbs              自检脚本静默包装
  start.vbs / stop.cmd      服务启动与停止脚本
  启动公网访问.cmd / 停止公网访问.cmd / 查看公网地址.cmd
  清理缓存.py               可再生缓存清理脚本
desktop/
  launcher.py               Windows 桌面启动器（托盘、通知、复用/拉起服务）
  installer.py              安装器
  native_ui.py              安装器使用的原生界面
  pstool-service.spec       服务端 PyInstaller 配置
  手机互传.spec             启动器 PyInstaller 配置
  手机互传-安装包.spec      安装包 PyInstaller 配置
requirements.txt
启动服务.bat
tools/
  run_server.py             一键启动辅助脚本（创建配置、选端口、启动并打开浏览器）
```

## 准备条件

1. 电脑系统为 Windows 10 或 Windows 11。
2. 电脑需安装 Python 3.12 或 Python 3.13（脚本最低检查 3.9+，建议使用 3.12 或 3.13）。
3. 首次启动脚本时需要联网安装依赖，之后本地使用不需要联网。

## 安装 Python

1. 打开 Python 官网下载页：<https://www.python.org/downloads/windows/>
2. 下载 Python 3.12 或 3.13 的 Windows 64 位安装包。
3. 运行安装包时，请勾选底部的 **Add python.exe to PATH**，然后完成安装。
4. 安装完成后可以打开命令提示符输入 `python --version`，能显示版本号即表示安装成功。

## 下载源码

1. 打开仓库页面：<https://github.com/CNADreams/phone-share>
2. 点击绿色 **Code** 按钮，选择 **Download ZIP**。
3. 把下载的 ZIP 解压到任意文件夹，例如 `D:\phone-share`。

## 一键启动（推荐）

1. 打开解压后的文件夹，双击根目录的 **启动服务.bat**。
2. 脚本会自动完成下面几步：
   - 检查电脑上是否已安装 Python；
   - 首次运行时创建 `.venv` 虚拟环境；
   - 安装 `requirements.txt` 中的依赖；默认源失败时会自动尝试清华镜像源；
   - 首次运行时生成 16 位随机管理员口令；
   - 启动服务并自动打开浏览器。
3. 首次启动时，命令行窗口会显示类似下面的内容：
   ```text
   首次运行已生成管理员口令码：xxxxxxxxxxxxxxxx
   请记下它；登录和后台设置都要用，文件在：server\后台设置.txt
   ```
4. 浏览器会自动打开 `http://127.0.0.1:8080/`。如果 8080 端口被占用，脚本会自动换用后面的端口，实际地址以命令行窗口显示为准。
5. 在登录页输入刚生成的口令码即可进入。之后也可以打开 `server\后台设置.txt`，修改“口令码：”后面的内容并保存，新口令立即生效。
6. 共享文件夹位于解压目录下的 **共享文件** 文件夹。
7. 需要停止服务时，直接在命令行窗口按 `Ctrl+C`，或者关闭命令行窗口即可。
8. 下次使用时再次双击 **启动服务.bat** 即可；依赖和配置已经生成，启动速度会更快。

## 用手机访问

1. 请把手机连接到和电脑同一个 Wi-Fi。
2. 在电脑上查看电脑的局域网 IP：可以查看 `server\server.log` 中“手机访问 <http://x.x.x.x:端口”这一行，也可以在命令提示符运行> `ipconfig` 查看 IPv4 地址。
3. 在手机浏览器打开 `http://电脑IP:端口/`，例如 `http://192.168.1.10:8080/`，输入口令码即可上传和下载文件。
4. 手机与电脑互传的文件都放在解压目录下的 **共享文件** 文件夹里。

## 从源码运行（手动）

1. 准备 Python 3.12 或 3.13 环境。
2. 安装依赖：`pip install -r requirements.txt`。
3. 请在 `server` 目录新建一个 UTF-8 编码的 `后台设置.txt`，并在其中写入口令配置，例如第一行写 `口令码：请换成你的强口令`，第二行写 `封禁：5 1000`。服务端不会自动创建这个文件；缺少该文件时服务仍能启动，但口令保护不会启用。
4. 进入 `server` 目录运行：`python serve.py 8080`，然后在浏览器打开 `http://127.0.0.1:8080/`。
5. 如需公网入口，请把 `cloudflared.exe` 放到 `server` 目录（仓库不包含该二进制），再运行 `public-tunnel.ps1`。

## 公网访问（可选）

默认只支持同一局域网访问。如果需要在外网或手机流量下访问，需要自行准备 `cloudflared.exe` 并放到 `server` 目录，然后运行 `server\public-tunnel.ps1` 启动 Cloudflare 临时隧道；该部分不是一键脚本的默认功能。Cloudflare 临时隧道每次重启地址会变化，需要重新获取最新地址。

## 打包（可选）

`desktop` 目录下的三个 `.spec` 文件用于 PyInstaller 打包服务、启动器和安装包；打包前请按本机环境调整 spec 中的 `pathex` 路径。

## 常见问题

1. **双击后提示找不到 Python：** 请确认已安装 Python 并勾选了 Add python.exe to PATH，然后重新打开脚本。
2. **安装依赖失败：** 请检查网络后重新双击脚本；脚本已内置清华镜像源重试。
3. **浏览器没有自动打开：** 请手动打开命令行窗口里显示的地址，通常是 `http://127.0.0.1:8080/`。
4. **忘记了口令：** 请打开 `server\后台设置.txt`，查看“口令码：”后面那一行。
5. **手机打不开局域网地址：** 请确认手机和电脑在同一个 Wi-Fi，且 Windows 防火墙弹窗时已选择允许专用网络访问。
6. **不要上传配置文件：** `server\后台设置.txt` 里含有登录口令，请不要把它提交到 GitHub 或发给无关人员。

## 安全提示

- 请不要把运行后生成的配置文件、数据文件、日志、备份或共享文件夹提交到公开仓库。
- 公网访问时请使用强口令，并定期检查设备列表。
- 公开分享时优先使用访客口令，避免把管理员口令码发给外部人员。

## 许可证

本项目采用 GNU General Public License v3.0（GPL-3.0）许可证，具体条款见仓库根目录的 `LICENSE` 文件。
