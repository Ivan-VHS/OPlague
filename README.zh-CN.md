# OPlague

<p align="center"><img src="assets/ivan-vhs-brand.svg" alt="Ivan-VHS — OPlague" width="100%"></p>


## 🧸 儿童小课堂

**这是什么？** OPlague 是一个谨慎的检查工具，用来读取电脑设备和驱动包的信息并比较标识；它不是维修工具。

**怎样开始？** 先阅读上面的 **Requirements and quick start**。只检查你自己选择的文件，运行命令前请让成年人或维护者帮忙。

**请记住：** 文档中的检查方式是只读的：不会安装、加载、解压或运行驱动。硬件 ID 匹配只表示一个候选项，不代表安全或兼容。

**小词典：** driver = 帮助电脑与设备沟通的说明；hardware ID = 设备标签；只读 = 只看，不改。


[English](README.md) · [Українська](README.uk.md) · [Русский](README.ru.md) · [简体中文](README.zh-CN.md)

OPlague 是一款本地设备与驱动证据分析工作台，帮助你更清楚地了解系统底层硬件。它将只读设备盘点、受限驱动包检查、硬件 ID 匹配和带来源信息的遥测整合到一个专注的工作环境中。

OPlague 不会把文件名或标识符匹配当成最终结论，而是建立一条可检查的证据链：输入、规范化元数据、候选关系，以及可以独立审阅的本地报告。


## 先看证据，再做决定

- **设备盘点。** 只读获取 Windows Plug-and-Play 信息，不更改设备配置。
- **驱动包检查。** 在明确的条目数量、路径、大小和压缩限制下检查 INF、ZIP 与 UDRV 元数据。
- **硬件 ID 分析。** 规范化标识符并建立精确匹配的候选关系，不把匹配结果包装成兼容性认证。
- **本地证据报告。** 生成有序检查记录、版本化 JSON 快照和确定性的报告摘要。
- **回滚就绪证据。** 将归档的软件包字节与基线快照进行哈希比对，不安装、删除或恢复驱动。
- **带来源的遥测。** 保留受支持 GPU 遥测的数据来源；不可用的测量保持未知，不会被臆造。
- **跨平台离线工作流。** 可在 Windows、Linux 和 macOS 上检查受支持的文件与报告；实时 Plug-and-Play 盘点仅适用于 Windows。
- **原生扩展。** 可选集成只有在显式选择可信库时才会启用。

## 更安全的驱动研究方式

OPlague 是检查工具，不是驱动更新器、安装器或兼容性裁判。它不会安装、删除、启用、卸载或修改驱动；不会执行驱动包内容或解压导入的驱动归档，也不会把元数据匹配变成安全认证。

导入文件均视为不可信输入。解析器会执行资源限制；哈希用于识别内容变化，但不是发行者签名。每个候选项都只是待审阅的证据，而不是自动执行的指令。

## 开始使用

**环境要求：** 当前工具需要 Python 3.10+。实时设备盘点需要 Windows；受支持的离线文件与报告工作流也可在其他平台运行。

~~~sh
python oplague_app.py
~~~

检查选定的 UDRV 软件包：

~~~sh
python tools/udrv_inspector.py path/to/package.udrv --json
~~~

检查器会验证清单、声明的文件目录、大小、哈希以及路径/资源约束。它不会安装、加载、解压或执行软件包内容。

检查之前保存的软件包是否仍以完全相同的字节存在：

~~~sh
python -m tools.rollback_evidence --snapshot path/to/before-change.snapshot.json --package archive/previous-driver.udrv
~~~

这只是只读哈希证据，并不执行回滚。退出码 0 表示所有基线哈希均已找到；3 表示证据不完整；2 表示输入无效。

## 探索工作台

[功能矩阵](docs/FEATURES.md) · [架构](docs/ARCHITECTURE.md) · [信息架构](docs/INFORMATION_ARCHITECTURE.md) · [UDRV 格式](docs/UDRV_FORMAT_V1.md) · [设备兼容图](docs/DEVICE_COMPATIBILITY_GRAPH.md) · [GPU 遥测桥接](docs/GPU_TELEMETRY_BRIDGE_V1.md) · [文档索引](docs/README.md)

集成与发行边界请参阅[联邦集成](docs/FEDERATED_INTEGRATION.md)、[发行分发](docs/RELEASE.md)和[安全政策](SECURITY.md)。

## OPlague 的原则

本地检查。保留来源。限制每一个解析器。区分候选项与结论。让检查路径远离设备修改。

修改解析器、数据模式、匹配或遥测前，请阅读 [CONTRIBUTING.md](CONTRIBUTING.md)。OPlague 采用 [Apache-2.0 License](LICENSE)；请保留第三方声明与署名。
