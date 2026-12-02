![Ivan-VHS / OPlague](assets/ivan-vhs-brand.svg)

# OPlague

**先看证据，再决定是否操作驱动程序。**

OPlague 是一款面向 IT 支持团队、系统管理员、维修服务和驱动程序 QA 人员的本地设备与驱动检查工作台。它将只读 Windows 设备清单、受限的 INF/ZIP/UDRV 软件包检查、硬件 ID 匹配以及保留来源信息的报告整合在一起。

**适用场景：** 在进行任何单独的维护操作之前，先弄清设备和软件包元数据究竟能够证明什么。

**标志性流程：** `盘点 → 检查 → 记录`

- 在 Windows 上查看实时 Plug-and-Play 设备清单，并通过离线流程检查所选软件包。
- 将导入文件视为不可信输入并施加资源限制；不会安装、解压或执行软件包内容。
- 精确硬件 ID 匹配只代表候选关系，不代表兼容性认证或安全结论。

[功能概览](docs/FEATURES.md) · [UDRV 格式](docs/UDRV_FORMAT_V1.md) · [安全政策](SECURITY.md)

[English](README.md) · [Українська](README.uk.md) · [Русский](README.ru.md) · [简体中文](README.zh-CN.md)

---

## 实现状态与证据

当前项目契约将以下能力标记为已实现：只读 Windows Plug-and-Play 设备清单、受限 INF/ZIP/UDRV 检查、确定性检查报告、归一化指标比较、基于精确硬件 ID 的候选关系图、版本化设备快照，以及只读 NVIDIA 遥测导出。Windows、Linux 和 macOS 均支持离线文件/报告工作流；实时 Plug-and-Play 清单仅支持 Windows。

Rust/Pytyliki 原生诊断消费者为 `PARTIAL`：它是需要显式选择的集成组件，并不代表已经完整迁移到 Rust/Slint。安装、删除、修改驱动或执行驱动包内容都不属于 OPlague 的功能。精确 ID 匹配只是候选关系，不是兼容性认证；SHA-256 摘要用于识别内容，并不等同于发布者签名。

| 领域 | 状态 |
|---|---|
| 只读设备清单、受限软件包检查、报告、候选图和遥测快照 | `DONE` |
| 可选 Rust 诊断 ABI 消费者 | `PARTIAL` |
| 驱动安装/修复与兼容性认证 | 不在项目范围内 |

`DONE` 要求已有交付代码及相关验证。`PARTIAL` 表示仅交付了明确限定的部分。`STUB` 表示占位实现，`MISSING` 表示仓库中不存在，`DEPRECATED` 表示已被替代。详见[功能矩阵](docs/FEATURES.md)和[安全策略](SECURITY.md)。

## 先看证据，再做决定

- **设备盘点。** 只读获取 Windows Plug-and-Play 信息，不更改设备配置。
- **驱动包检查。** 在明确的条目数量、路径、大小和压缩限制下检查 INF、ZIP 与 UDRV 元数据。
- **硬件 ID 分析。** 规范化标识符并建立精确匹配的候选关系，不把匹配结果包装成兼容性认证。
- **本地证据报告。** 生成有序检查记录、版本化 JSON 快照和确定性的报告摘要。
- **带来源的遥测。** 保留受支持 GPU 遥测的数据来源；不可用的测量保持未知，不会被臆造。
- **跨平台离线工作流。** 可在 Windows、Linux 和 macOS 上检查受支持的文件与报告；实时 Plug-and-Play 盘点仅适用于 Windows。
- **原生扩展。** 可选集成只有在显式选择可信库时才会启用。

## 更安全的驱动研究方式

OPlague 是检查工具，不是驱动更新器、安装器或兼容性裁判。它不会安装、删除、启用、卸载或修改驱动；不会执行驱动包内容或解压导入的驱动归档，也不会把元数据匹配变成安全认证。

导入文件均视为不可信输入。解析器会执行资源限制；哈希用于识别内容变化，但不是发行者签名。每个候选项都只是待审阅的证据，而不是自动执行的指令。

## 开始使用

**环境要求：** 当前工具需要 Python 3.10+。实时设备盘点需要 Windows；受支持的离线文件与报告工作流也可在其他平台运行。

~~~sh
python -m venv .venv
python oplague_app.py
~~~

检查选定的 UDRV 软件包：

~~~sh
python tools/udrv_inspector.py path/to/package.udrv --json
~~~

检查器会验证清单、声明的文件目录、大小、哈希以及路径/资源约束。它不会安装、加载、解压或执行软件包内容。

## 探索工作台

[功能矩阵](docs/FEATURES.md) · [架构](docs/ARCHITECTURE.md) · [信息架构](docs/INFORMATION_ARCHITECTURE.md) · [UDRV 格式](docs/UDRV_FORMAT_V1.md) · [设备兼容图](docs/DEVICE_COMPATIBILITY_GRAPH.md) · [GPU 遥测桥接](docs/GPU_TELEMETRY_BRIDGE_V1.md) · [文档索引](docs/README.md)

集成与发行边界请参阅[联邦集成](docs/FEDERATED_INTEGRATION.md)、[发行分发](docs/RELEASE.md)和[安全政策](SECURITY.md)。

## OPlague 的原则

本地检查。保留来源。限制每一个解析器。区分候选项与结论。让检查路径远离设备修改。

修改解析器、数据模式、匹配或遥测前，请阅读 [CONTRIBUTING.md](CONTRIBUTING.md)。OPlague 采用 [Apache-2.0 License](LICENSE)；请保留第三方声明与署名。

