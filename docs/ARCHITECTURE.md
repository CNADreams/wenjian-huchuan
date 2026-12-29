# 架构说明与拆分路线

## 现状

手机互传刻意保持「少文件、易部署」：服务端核心是单文件
`server/serve.py`（约 7800 行，含网页前端），桌面端是单文件
`desktop/desktop_app.py`（约 6100 行，纯 Win32）。好处是拷贝一个文件
就能部署、PyInstaller 打包简单；代价是改一处要通读上下文、单元测试
只能覆盖纯函数与黑盒集成。

## 模块边界（当前）

| 模块 | 职责 | 依赖 |
| --- | --- | --- |
| `server/serve.py` | HTTP 服务、鉴权/账号、文件 API、网页前端、群聊、分享、后台设置 | 标准库；可选 `segno`（二维码）；可选 `ps_common` |
| `server/ps_common.py` | 可独立测试的工具：流式 `file_sha256`、最小 mDNS responder（`phoneshare.local`） | 标准库 |
| `server/public-tunnel.ps1` / `watchdog.ps1` | Cloudflare 临时隧道启停、强密码检查、到期自动关闭、自检拉起 | PowerShell、`cloudflared.exe`（自备） |
| `desktop/desktop_app.py` | Win32 原生窗口：文件/分享/通知/群聊/账号/设置，调用本地服务接口 | Win32 API（ctypes） |
| `desktop/creds_store.py` | 账号口令本地留档：Windows DPAPI 加密落盘、旧明文自动迁移 | 标准库 + DPAPI（Windows） |
| `desktop/launcher.py` / `installer.py` / `native_ui.py` | 托盘启动器、安装器及其原生界面 | `pystray`、`Pillow` |
| `tools/` | 一键启动、诊断修复、发布校验（`make_sha256sums.py`） | 标准库 |
| `tests/` | 服务端黑盒集成测试 + 桌面端纯函数/安全约束测试 + 改进项测试 | 标准库 `unittest` |

## 低风险抽取的取舍

本次只抽出两个「纯逻辑、无 GUI/无全局状态」的模块
（`creds_store.py`、`ps_common.py`），并保持降级兼容：

- `serve.py` 单独拷贝部署、`ps_common.py` 缺失时，哈希走内联实现、
  mDNS 不广播，启动不破。
- `desktop_app.py` 保留原 `creds_load/save/remember/forget` 函数名，
  内部委托 `CredsStore`，调用方零改动。
- 不做大重构的原因：`serve.py` 与 `desktop_app.py` 内部共享大量全局
  状态（配置、会话、窗口句柄），一次性拆分回归面过大，且本机无
  Windows 环境可做 GUI 回归。先抽纯函数、补测试，再逐块搬。

## 未来拆分路线（建议顺序）

1. **服务端纯逻辑先行**：把路径安全（`safe_path`）、口令哈希、权限
   判断、人类可读大小等纯函数抽到 `server/ps_core.py`，`serve.py`
   只做接线；每抽一块补对应单元测试。
2. **网页前端外置**：把内嵌 HTML/JS 模板抽为 `server/web/` 静态
   文件（打包时用 PyInstaller `datas` 带上），服务端只做变量注入。
3. **API 分组**：按 auth / files / chat / admin 把 Handler 方法拆到
   多个 mixin 类文件，路由表保持不变。
4. **桌面端按页拆分**：文件页、账号页、分享页各自成模块，共享的
   绘制/控件工具抽 `desktop/ui_common.py`；Win32 消息循环留在主文件。
5. 每一步都要求：CI（`.github/workflows/tests.yml`）全绿、黑盒集成
   测试不改断言、单文件降级路径仍可用（或明确在 CHANGELOG 宣布放弃）。

## 安全边界

- 服务端只存口令哈希（PBKDF2-HMAC-SHA256）；桌面端留档明文经 DPAPI
  加密，绑定当前 Windows 用户。
- 公网隧道默认 2 小时自动关闭，开启前强制强密码检查与警告。
- 所有文件路径经 `safe_path` 防穿越；私人空间另有 `guard_lock`。
- 仓库不含真实口令、公网地址、日志与用户文件（见 `.gitignore`）。
