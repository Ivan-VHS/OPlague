# OPlague

OPlague 是用于 Windows 设备清单、只读驱动包检查和兼容性证据分析的本地工作台，面向技术支持工程师与 QA 团队。

[English](README.md) · [Українська](README.uk.md) · [Русский](README.ru.md) · [简体中文](README.zh-CN.md)

<picture><source media="(prefers-color-scheme: dark)" srcset="assets/readme/dashboard.svg"><img src="assets/readme/dashboard-light.svg" alt="OPlague 概览：Windows 设备输入、有界包检查和候选证据报告" width="100%"></picture>

[![Windows build](https://img.shields.io/github/actions/workflow/status/Ivan-VHS/OPlague/desktop-build.yml?branch=main&style=flat-square&label=Windows%20build)](https://github.com/Ivan-VHS/OPlague/actions/workflows/desktop-build.yml) [![最近提交](https://img.shields.io/github/last-commit/Ivan-VHS/OPlague?style=flat-square)](https://github.com/Ivan-VHS/OPlague/commits/main) [![Apache-2.0](https://img.shields.io/github/license/Ivan-VHS/OPlague?style=flat-square)](LICENSE)

[快速开始](#快速开始) · [截图](#截图) · [架构](#架构) · [路线图](#路线图) · [文档](docs/README.md)

<p align="center"><a href="assets/screenshots/oplague-workbench.png"><img src="assets/screenshots/oplague-workbench.png" alt="OPlague 在 Windows 上运行的实际截屏" width="100%"></a></p>
<p align="center"><sub>1920×1080 · 点击图片可打开原始 PNG 文件。</sub></p>

这是由 Windows 打包工作流从真实运行的 OPlague 桌面应用截取的截图。横幅和流程图是原创 SVG 插图；界面图片没有通过生成或拼接制作。

### 架构一览

<p align="center"><img src="assets/readme/workflow.svg" alt="OPlague implemented data flow" width="100%"></p>

实际流程：Windows PnP 与用户选择的文件 → 有界 INF/ZIP 检查 → 规范化 ID 与哈希 → 候选证据报告。


[![Windows build](https://img.shields.io/github/actions/workflow/status/Ivan-VHS/OPlague/desktop-build.yml?branch=main&label=Windows%20build)](https://github.com/Ivan-VHS/OPlague/actions/workflows/desktop-build.yml)  [![Docs checks](https://img.shields.io/github/actions/workflow/status/Ivan-VHS/OPlague/docs.yml?branch=main&label=Docs%20checks)](https://github.com/Ivan-VHS/OPlague/actions/workflows/docs.yml)  [![License](https://img.shields.io/github/license/Ivan-VHS/OPlague)](LICENSE)


> **项目范围：** OPlague 是一款本地只读桌面工作台，用于 Windows Plug and Play 设备清单、INF/ZIP 驱动包元数据和基于证据的比较。它**不会安装、加载、解压或修改**驱动程序载荷。本仓库没有托管 Web Demo、远程 API 或生产设备管理服务。文档已于 **2026-11-22** 对照 `main` 分支核对。

## 项目用途与边界

OPlague 帮助操作者查看当前机器的设备记录、读取驱动包元数据，并比较规范化的硬件标识符。目标用户包括 Windows 支持工程师、硬件审查人员、QA 和研究驱动包内容或兼容性证据的开发者。

结果是证据记录和候选比较，而不是最终的安全或兼容性结论。硬件 ID 完全匹配并不能证明发布者可信、操作系统兼容、设备适用或安装安全。驱动部署不属于本产品范围。

### 工作台实际功能

| 模块 | 已实现行为 | 明确边界 |
|---|---|---|
| 设备清单 | 读取 Windows Plug and Play 身份、状态、制造商和 PNPDeviceID | 实时采集仅支持 Windows，只读 |
| INF 检查 | 读取选定元数据、硬件 ID 声明和目标架构 | 不执行 INF 指令 |
| ZIP 检查 | 检查路径、大小、压缩比、哈希和 INF 元数据 | 不解压或执行包载荷 |
| PE/COFF 检查 | 读取机器类型、optional header、节、entry point 和证书表位置 | 仅解析头部；不加载映像，也不作签名结论 |
| SPDX 文件清单 | 生成确定性的 SPDX 2.3 文件/哈希报告 | 不构建依赖图，也不推断许可证 |
| 兼容性图 | 根据精确规范化硬件 ID 建立候选关联 | 仅为候选，需要人工复核 |
| Metric Lab | 通过加权距离/方差比较用户输入的规范化配置 | 建议性分析，不是设备结论 |
| UDRV v1 | 验证 manifest、大小和 SHA-256 证据 | 完整性检查，不验证发布者身份 |
| 报告 | 生成结构化证据、汇总和指纹 | 不写入系统，也不安装驱动 |

应用包含四个主要标签页：**Devices**、**Package Inspection**、**Metric Lab** 和 **Compatibility Review**。主题可在 system/light/dark 之间切换；动态效果设置包括 Reduce Motion 和 Eco Visuals。

下图是桌面应用的实际截屏，不是浏览器预览。

本地二进制检查与清单导出：

```sh
python tools/pe_inspector.py driver.sys --output driver-pe-report.json
python tools/sbom_inventory.py ./staging --output staging.spdx.json
```

PE 检查仅读取头部。SPDX 报告记录哈希；未经验证的许可证信息保留为 `NOASSERTION`。


## 相关操作系统产品：DuckOS

七款 Mora 应用（Cockos、Kavun、Ka-bon、Gloverty、Po、Illidia 和 Unify）在独立的 [DuckOS 项目](https://github.com/Ivan-VHS/DuckOS/blob/main/docs/PREINSTALLED_APPLICATIONS.md)中定义。它们属于操作系统应用层，并不是 OPlague 的组成部分。本仓库不声称随附这些应用或提供其操作系统服务。OPlague 自身的能力和接口仍以本仓库的源代码、测试和版本化契约为准。

## Reaper 集成

## 插件运行策略

本地插件主机现在会限制输入/输出大小和并发调用，并记录处理器耗时与状态。请参阅[插件运行策略](docs/PLUGIN_EXECUTION_POLICY.md)。同步 Python 处理器的 deadline 在返回后检查，不会强制中断执行。

OPlague 可通过版本化的 Reaper C17 ABI，对已验证数据执行受限整数表达式计算。这不会将驱动控制、软件包安装或兼容性结论交给 Reaper。

详见 [Reaper 集成说明](docs/REAPER_RUNTIME_INTEGRATION.md)。

## 快速开始

启动桌面程序：

~~~sh
python oplague_app.py
~~~

运行项目检查和测试：

~~~sh
python -m compileall -q oplague_app.py oplage_app.py tests
python tools/validate_visual_canon.py ui_theme.py
python -m unittest discover -s tests -v
~~~

检查本地文件：

~~~sh
python tools/pe_inspector.py driver.sys --output driver-pe-report.json
python tools/sbom_inventory.py ./staging --output staging.spdx.json
python tools/udrv_inspector.py path/to/package.udrv --json
~~~

## 功能与边界

| 组件 | 当前实现 | 边界 |
|---|---|---|
| Windows PnP | 读取身份、状态和 PNPDeviceID | 仅 Windows 只读 |
| INF / ZIP | 元数据、硬件 ID、大小、路径、压缩比和哈希 | 不执行指令或解压 payload |
| PE/COFF | 头部、节、entry point 和证书表位置 | 不加载映像、不判断签名 |
| SPDX | SPDX 2.3 文件/哈希清单 | 不推断依赖或许可证结论 |
| 兼容性图 | 根据精确规范化硬件 ID 建立候选项 | 需要人工审核 |
| Metric Lab | 比较用户提供的规范化配置 | 仅供分析 |
| UDRV v1 | Manifest、大小和 SHA-256 | 完整性不等于发布者认证 |
| Gaming Lab | 可恢复的 Windows 电源计划会话和 frametime/CSV 分析 | 不修改驱动 |

OPlague **不会安装、加载、解压、删除或修改驱动**。硬件 ID 与哈希是分析证据，不证明兼容性、安全性或来源身份。

- [文档索引](docs/README.md) · [Reaper 运行时集成](docs/REAPER_RUNTIME_INTEGRATION.md)
- [DuckOS 与 Mora 集成](https://github.com/Ivan-VHS/DuckOS/blob/main/docs/GAMING_PERFORMANCE_INTEGRATION.md)
- [生态共享标准](https://github.com/Ivan-VHS/DuckOS/blob/main/docs/SHARED_STANDARDS.md)
- [项目演进阶梯](docs/PROJECT_LADDER.md) · [当前等级记录](.github/project-ladder.v1.json)

<picture><source media="(prefers-color-scheme: dark)" srcset="assets/readme/workflow-dark.svg"><img src="assets/readme/workflow.svg" alt="OPlague 从 Windows PnP 和用户文件到有界检查与证据报告的数据流" width="100%"></picture>

<p align="center"><a href="assets/screenshots/oplague-workbench.png"><img src="assets/screenshots/oplague-workbench.png" alt="OPlague Windows 设备与驱动证据工作台真实截图" width="100%"></a></p>
<sub>由桌面打包工作流捕获的真实 1920×1080 Windows 截图。上方 SVG 是架构图。</sub>

## 架构与限制

~~~mermaid
flowchart LR
 A[Windows PnP 或文件] --> B[有界解析器]
 B --> C[规范化 ID 与哈希]
 C --> D[候选比较]
 D --> E[证据报告]
~~~

| 输入 | 上限 |
|---|---:|
| INF / ZIP | 512 MiB |
| ZIP 条目 | 10,000 |
| ZIP 展开内容 | 2 GiB |
| 单个 INF | 2 MiB |
| ZIP 压缩比 | 200:1 |
| UDRV manifest / entries | 4 MiB / 10,000 |

## 兼容性

| 平台 | 当前范围 |
|---|---|
| Windows | 桌面 UI、实时 PnP、包检查和游戏会话 |
| Linux | 源码运行和已保存数据检查；无实时 Windows PnP |
| macOS | 已保存数据检查；不声明系统集成 |
| Python | 3.10+ |

## 路线图

- [x] 只读 PnP 和有界 INF/ZIP 检查。
- [x] PE/COFF 头分析、SPDX 文件清单和 UDRV v1。
- [x] 需要人工审核的候选兼容性图。
- [x] 可恢复的 Windows 电源会话。
- [ ] 仅凭独立证据和测试扩展信任验证。

参阅[文档](docs/README.md)、[架构](docs/ARCHITECTURE.md)、[贡献指南](CONTRIBUTING.md)和 [Issues](https://github.com/Ivan-VHS/OPlague/issues)。许可证：Apache-2.0。
