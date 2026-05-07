# check-proxy-status

跨平台快速查看本机 **代理环境变量**、**7890 端口**、**mihomo / Clash 相关进程**；macOS 下额外读取 **系统网页代理**（`networksetup`）。适用于网络异常时自查。

依赖：**Python 3**，无第三方库。

## 本地运行

```bash
python3 check-proxy-status.py
```

Windows（若已安装 Python Launcher）：

```bat
py check-proxy-status.py
```

## 远程一键执行（curl | python）

以下内容从 GitHub **默认分支**（`main`）拉取脚本并交给本机 Python 执行。**请先阅读下方安全提示。**

**macOS / Linux：**

```bash
curl -fsSL https://raw.githubusercontent.com/simmzl/check-proxy-status/main/check-proxy-status.py | python3 -
```

**Windows（PowerShell，示例用 `py`，可按环境改为 `python`）：**

```powershell
curl.exe -fsSL https://raw.githubusercontent.com/simmzl/check-proxy-status/main/check-proxy-status.py | py -
```

**固定到某一提交（可复现、避免分支移动）：** 将上方 URL 中的 `main` 换成 commit SHA，例如 `https://raw.githubusercontent.com/simmzl/check-proxy-status/abcdef1/check-proxy-status.py`。

## 安全提示

`curl … | python` 会执行从网络下载的代码。请只使用你信任的仓库与 URL；生产环境优先 `git clone` 后本地检查再运行。

## 输出说明（摘要）

| 区块 | 说明 |
|------|------|
| 环境变量代理 | `HTTP(S)_PROXY`、`ALL_PROXY`、`NO_PROXY` 等 |
| 7890 本机探测 | 尝试连接 `127.0.0.1:7890` |
| 系统详情 | macOS：`lsof`；Windows：`netstat` |
| 相关进程 | 名称匹配 mihomo / clash / sing-box 等 |
| macOS 系统代理 | 常见网卡的网页代理开关 |

默认端口与关键词可在 `check-proxy-status.py` 顶部修改 `PORT`、`KEYWORDS`。

## 仓库

https://github.com/simmzl/check-proxy-status
