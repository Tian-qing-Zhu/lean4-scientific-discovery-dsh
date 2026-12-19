# SciDiscovery for Mac — Lean 4 科学发现与自进化 macOS 原生客户端

极简 **Claude for Mac 沉浸式无边框红绿灯风格 · 森林翡翠绿（Botanical Forest Green）** 原生 macOS 桌面应用（`arm64` Apple Silicon 原生编译 + Retina `1024px` `.icns` 图标 + `.dmg` 拖拽安装包 + ` macOS 系统钥匙串` 加密存储）。

## 一、macOS 原生桌面特性

1. **Claude Desktop 同款沉浸式无边框标题栏与系统级集成**
   - 采用 `NSWindowStyleMaskFullSizeContentView` + `titlebarAppearsTransparent`，红黄绿窗口控制按钮自然嵌入左侧鼠尾草绿边栏顶部，支持边栏顶部与顶栏空白处原生拖拽移动与双击缩放。
   - **右上角 macOS 系统状态栏常驻图标（`∀` `NSStatusItem`）**：实时显示当前会话 Token 消耗（如 `∀ 1280t`），一键唤出主窗口、新建课题、触发 `P0` 数据整编或打开 `⌘,` 路由配置。
   - **Finder 文件拖拽与 `NSSavePanel` 原生保存**：支持将 `.csv` / `.tsv` / `.dat` / `.txt` 原始实验数据或 `.lean` 源码直接拖至 Dock 图标（或按 `⌘O` 导入），按 `⌘S` 弹出原生 macOS 保存面板导出 `.lean` 证明与 `.md` 方案。
   - **实时「刷新版本」小标识与前后端热重载**：顶栏右侧与左侧品牌区均内嵌实时构建指纹标识（如 `刷新版本 | v2.6.0 · #a4b9c2`）；后台每 12 秒自动巡检本地前端与 Python/TCB 代码变更，发现磁盘更新时自动亮起脉冲提示点（`发现新版本`），点击或按 `⌘R` 即可清缓存热同步最新前后端版本（`Shift` + 点击或 `⇧⌘R` 强制热重启后台 Python 引擎进程并保留当前输入草稿）。
   - **100% 离线 KaTeX → 原生 W3C MathML 出版级矢量公式排版**：内置离线 `katex.min.js` 编译语义 `<math>` 树并由 macOS WebKit `WKWebView` 调用系统 `STIX Two Math` 矢量字体渲染，完美支持跨行 `$$...$$`、`\begin{aligned}`、嵌套分式/根式、7 维 SI 量纲向量与流式公式实时补全。
   - **快慢双挡（`⚡ 探索挡 Explore` / `🛡️ 发刊挡 Strict-Release`）一键切换**：底部输入栏直接切换预实验敏捷迭代或发刊级 `ProofReceipt` + 4 轴 `Claim` 严格审计。
   - **Stage -1 实验物理与生命科学双栖「课题探索罗盘 (`Compass`)」**：支持给定研究大方向与实验室现有手段/仪器约束，联查 PubMed / EuropePMC / bioRxiv / arXiv / OpenAlex 真实文献断层，经 SymPy 比率荧光增益抵消证明与 $3\sigma$ 重复次数信噪比预算审计后，在右侧抽屉渲染「二维帕累托甜点图 + 圣杯三阶降维阶梯 + 旗舰判决课题卡」，支持一键 `.vault/` 双盲脱敏立项进入主方程锁定、Lean 4 证明与中英双语讲义。
   - **已签名 `.app` 与拖拽安装 `.dmg`**：包含 `AppIcon.icns`（10 级 Retina 分辨率图标）与 `/Applications` 快捷安装软链，拖入「应用程序」文件夹后仍自动关联本地 `lean_workspace`（Mathlib4 + `SciDiscovery` 库）。

2. ** macOS 系统钥匙串（Keychain Access）加密的多平台 Token 调动**
   - API Key 默认通过 `/usr/bin/security` 加密存入 **macOS 登录钥匙串**（服务名 `org.scidiscovery.lean4-client`），磁盘配置文件 `config.json` **零明文落盘**。
   - 内置 **11 大国内外与本地模型通道** + 自定义兼容网关：
     * **国际直连**：Google Gemini（原生 `v1beta` REST / OpenAI 兼容）、OpenAI / ChatGPT（`o3` / `o4-mini` / `gpt-4.1`）、Anthropic Claude（原生 `/v1/messages`）、OpenRouter 全球单 Key 聚合
     * **国内主力与聚合**：DeepSeek 官方 API（`deepseek-chat` V3 + `deepseek-reasoner` R1）、SiliconFlow 硅基流动、阿里云百炼（DashScope）、Moonshot Kimi、智谱 GLM（BigModel）
     * **本机免 Key 通道**：**本机 Gemini 4 / Claude 5.5 订阅直通（自动识别已登录的 `agy` CLI，零 API Key 开箱即用）** + 本地 Ollama / LM Studio / vLLM（`127.0.0.1:11434`）+ 本机 DSH Astra 证明桥接

## 二、macOS 原生菜单栏与快捷键一览

| 快捷键 | 功能 |
| :--- | :--- |
| `⌘,` | 打开「Token 调动与模型路由设置」 |
| `⇧⌘K` | 直接打开「API Keys 管理（macOS 钥匙串）」 |
| `⌘N` | 新建科学发现课题 |
| `⌘O` | 导入原始实验数据（`.csv`/`.dat`/`.txt`）或 `.lean` 源码 |
| `⌘S` | 通过 macOS 原生面板导出当前右侧产物（`.lean` / `.md`） |
| `⌘1` ~ `⌘6` | 一键执行 `P0` 数据预整编 / 判决性实验分离定理 / Lean 4 即时核验 / `Harness²` 13-TCB 巡检 / 双语演算讲义 / **`🧭 课题探索罗盘`** |
| `⌘R` / `⇧⌘R` | 一键刷新至最新客户端版本 / 强制热重启后台 Python 引擎并清缓存刷新 |
| `⌘\` / `⇧⌘A` / `⇧⌘L` | 切换左侧导航栏 / 切换右侧 Claude 产物抽屉 / 切换浅色羊皮纸与深色森林主题 |

## 三、安装与重新打包

- **直接运行应用**：双击 `dist/SciDiscovery.app`
- **安装包安装**：打开 `dist/SciDiscovery-2.6.0-macOS-arm64.dmg`，将 `SciDiscovery.app` 拖入 `Applications`
- **从源码重新编译 `.app` 与 `.dmg`**：
  ```bash
  ./client/macos/build_mac_app.sh
  ```
