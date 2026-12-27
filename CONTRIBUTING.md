# 参与协作

本文件说明团队成员如何加入、如何提交改动以及如何同步软件进度。仓库采用 GPL-3.0 许可证，提交即表示同意按该许可证发布改动。

## 一、加入仓库

1. 仓库所有者进入 GitHub 仓库的 **Settings → Collaborators**，点击 **Add people**，输入成员的 GitHub 用户名并授予 **Write** 权限。
2. 受邀成员在 GitHub 通知中接受邀请后，即可克隆仓库、推送分支、创建 Issue 与 Pull Request。
3. 未获 Write 权限的贡献者可以先 Fork 仓库，在个人副本中修改后发起 Pull Request。
4. 新成员加入后，请先阅读 [README.md](README.md)、[ROADMAP.md](ROADMAP.md) 与 [CHANGELOG.md](CHANGELOG.md)，即可获取当前软件进度与待改进清单。

## 二、本地准备

1. 准备 Windows 10 或 Windows 11，并安装 Python 3.12 或 3.13（安装时勾选 Add python.exe to PATH）。
2. 克隆仓库：`git clone <仓库地址>`，然后进入仓库目录。
3. 安装依赖：`pip install -r requirements.txt`。
4. 启动服务：双击根目录的 `启动服务.bat`；遇到启动或依赖异常时，双击 `检测修复.bat`。
5. 需要打包时，使用 `desktop` 目录下的三个 `.spec` 文件，并先按本机 Python 环境调整其中的 `pathex` 路径。

## 三、提交改动的流程

1. 主分支 `手机互传——手机与电脑互传文件工具源码` 用作已验证的发布线，请避免直接向主分支推送未经测试的改动。
2. 从主分支创建独立分支，例如 `fix/account-ttl` 或 `feat/team-sync`，在分支上完成修改。
3. 提交信息写明改动范围与原因，例如「修复临时账号到期后旧凭证未失效」。
4. 推送分支后发起 Pull Request，说明改动内容、影响范围与验证结果，并关联对应 Issue。
5. 维护者核对敏感文件、运行测试结果与版本说明后合并；合并完成后按发布流程打 tag 并上传安装包。

## 四、禁止提交的内容

本仓库仅保存源代码与文档。`.gitignore` 已屏蔽运行期配置、日志、缓存、用户文件与二进制构建产物，提交前请再次确认未包含下列内容：

- 口令与密钥相关：`后台设置.txt`、`.session_key`、`auth.txt`、`authfails.json`
- 运行期数据：`devices.json`、`messages.json`、`groups.json`、`delreq.json`、`seen.json`、`lock.json`、`desktop.json`、`port.txt`、`share_dir.txt`、`公网地址.txt`、`公网访问已启用.txt`
- 日志与备份：`*.log`、`*.bak*`、`cfgbak/`
- 缓存与用户目录：`_uploadcache/`、`_zipcache/`、`thumbcache/`、`deleted/`、`共享文件/`、`私人空间/`、`访客上传/`、`备份/`
- 含真实口令的本机文档：`操作手册.txt`、`如何让别人访问.txt`、`手机互传-部署包-*.zip`
- 可执行文件与依赖目录：`*.exe`、`build/`、`dist/`、`.venv/`、`__pycache__/`

运行版程序与仓库源码应分开维护，按目录白名单同步已确认的源码改动，不要直接把运行目录整体提交。

## 五、同步进度与提出改进

1. 发现缺陷或希望改进功能时，新建 Issue 并选用「问题反馈」或「改进建议」模板，写清版本号、复现步骤与预期结果。
2. 任务状态通过仓库 Projects 看板维护，分为待办、进行中、待验证与已完成。
3. 每个已发布版本对应一个 GitHub Release，包含安装包与变更说明；版本汇总见 [CHANGELOG.md](CHANGELOG.md)。
4. 新确认的待改进事项由维护者补充到 [ROADMAP.md](ROADMAP.md) 的待改进清单中，并注明关联 Issue。
