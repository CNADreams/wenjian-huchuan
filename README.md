# 手机互传（PhoneShare）

3. 请在 server 目录新建一个 UTF-8 编码的 后台设置.txt，并在其中写入口令配置，例如第一行写 口令码：请换成你的强口令，第二行写 封禁：5 1000。服务端不会自动创建这个文件；缺少该文件时服务仍能启动，但口令保护不会启用。
4. 进入 server 目录运行：python serve.py 8080，然后在浏览器打开 http://127.0.0.1:8080/。
5. 如需公网入口，请把 cloudflared.exe 放到 server 目录（仓库不包含该二进制），再运行 public-tunnel.ps1。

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
```

## 从源码运行

1. 准备 Python 3.12 或 3.13 环境。
2. 安装依赖：`pip install -r requirements.txt`。
3. 进入 `server` 目录运行：`python serve.py 8080`。
4. 首次运行后，在生成的 `后台设置.txt` 中设置你的口令码；浏览器打开 `http://127.0.0.1:8080/` 即可使用。
5. 如需公网入口，`server` 目录需放置 `cloudflared.exe`（仓库不包含该二进制），然后运行 `public-tunnel.ps1`。

## 打包（可选）

`desktop` 目录下的三个 `.spec` 文件用于 PyInstaller 打包服务、启动器和安装包；打包前请按本机环境调整 spec 中的 `pathex` 路径。

## 安全提示

- 请不要把运行后生成的配置文件、数据文件、日志、备份或共享文件夹提交到公开仓库。
- 公网访问时请使用强口令，并定期检查设备列表。
- 公开分享时优先使用访客口令，避免把管理员口令码发给外部人员。

## 许可证

仓库暂未附带开源许可证；如需公开发布，请自行补充 `LICENSE` 文件。
