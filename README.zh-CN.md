![Ivan-VHS / OPlague](assets/ivan-vhs-brand.svg)

# OPlague

**检查驱动。决定权始终在你。**

OPlague 是本地硬件与驱动检查工作台。它结合只读 Windows 设备清单、有界 INF/ZIP/UDRV 包检查、hardware ID 匹配、GPU 遥测快照以及带来源信息的报告。

**适合：** 需要在维护决策前获得证据的系统管理员、IT 支持、维修服务和 driver QA 团队。

**核心流程：** `盘点 → 检查 → 记录`

[快速开始](#快速开始) · [功能矩阵](docs/FEATURES.md) · [UDRV 格式](docs/UDRV_FORMAT_V1.md) · [架构](docs/ARCHITECTURE.md) · [安全策略](SECURITY.md)

[English](README.md) · [Русский](README.ru.md) · [Українська](README.uk.md) · [简体中文](README.zh-CN.md)

---

## OPlague 能做什么

- **盘点设备。** 只读获取 Windows Plug-and-Play 标识、状态和制造商元数据，不更改设备配置。
- **离线检查软件包。** 分析 INF、ZIP 和 UDRV 元数据，并明确限制路径、条目、大小及压缩比例。
- **匹配 hardware ID。** 建立精确匹配候选关系。匹配结果仅供进一步审查，不是兼容性证书。
- **保留证据。** 生成有序报告、版本化设备快照和确定性内容指纹。
- **保留遥测来源。** 为支持的 GPU 读数记录数据来源；不可用值保持为未知。
- **跨平台工作。** Windows、Linux 和 macOS 均支持离线文件与报告工作流。实时 Plug-and-Play 盘点仅支持 Windows。

## 实现状态

| 领域 | 状态 | 边界 |
|---|---|---|
| 只读设备盘点、有界包检查、报告、候选图和遥测快照 | `DONE` | 仅用于检查与证据采集 |
| 可选原生诊断集成 | `PARTIAL` | 可选集成组件，并非完整应用栈迁移 |
| 驱动安装、卸载、修改或执行 payload | 不在范围内 | OPlague 不执行这些操作 |
| 兼容性认证 | 不提供 | 精确 ID 匹配只是候选，不代表批准 |

SHA-256 用于识别内容，不证明发布者身份或签名可信度。Authenticode 状态仅针对选定文件报告，不构成安全结论。详见[功能矩阵](docs/FEATURES.md)和[安全策略](SECURITY.md)。

## 快速开始

要求：Python 3.10+。实时设备盘点需要 Windows；支持的离线检查可在 Windows、Linux 和 macOS 上运行。

```sh
python -m venv .venv
python oplague_app.py
```

检查 UDRV 软件包并输出 JSON：

```sh
python tools/udrv_inspector.py path/to/package.udrv --json
```

检查器会验证 manifest、声明的文件清单、大小、哈希以及路径/资源限制。它不会安装、加载、解压或执行包内容。

## 安全模型

OPlague 是检查工作台，不是驱动更新器、安装器或兼容性 oracle。

- 导入文件均视为不可信数据，并在 parser/resource 限制下处理。
- 不安装、加载、解压或执行包 payload。
- 设备盘点为只读；OPlague 不启用、禁用、移除或重新配置设备。
- 匹配候选和遥测数据是待审查证据，而不是执行指令。
- 哈希用于识别字节；发布者签名需要独立验证和信任策略。

## 常见问题

**OPlague 能安装或修复驱动吗？** 不能。它检查元数据并记录证据；任何会改变设备状态的操作都不属于本工具。

**hardware ID 匹配能证明驱动兼容吗？** 不能。它只建立精确匹配候选关系，不认证兼容性或安全性。

**支持哪些平台？** 实时 Windows Plug-and-Play 盘点仅支持 Windows。离线包检查和报告工作流支持 Windows、Linux 和 macOS。

## 文档与贡献

从[功能矩阵](docs/FEATURES.md)、[UDRV 格式](docs/UDRV_FORMAT_V1.md)、[设备兼容性图](docs/DEVICE_COMPATIBILITY_GRAPH.md)、[GPU 遥测桥接](docs/GPU_TELEMETRY_BRIDGE_V1.md)和[文档索引](docs/README.md)开始。

修改 parser、schema、匹配或遥测前请阅读 [CONTRIBUTING.md](CONTRIBUTING.md)。安全漏洞请通过 [SECURITY.md](SECURITY.md) 报告。OPlague 使用 [Apache-2.0 License](LICENSE)。

**工作原则：** 本地检查、保留来源、限制每个 parser、区分候选与结论。
