# OPlague：设备与驱动管理工作台

<!-- README_LANGUAGE_SWITCHER -->
**语言：** [English](README.md) · [简体中文](README.zh-CN.md) · [Русский](README.ru.md) · [Українська](README.uk.md)
<!-- /README_LANGUAGE_SWITCHER -->
> 项目总览：[Ivan-VHS 项目组合索引](https://github.com/Ivan-VHS/Reaper/blob/main/docs/IVAN_VHS_PORTFOLIO_INDEX.md).

[English](README.md) · [Українська](README.uk.md) · [Русский](README.ru.md) · **简体中文**

## 功能

- 通过固定的只读查询收集当前 Windows Plug and Play 设备记录。
- 在文件大小、路径、条目数量和解压规模限制下检查 INF 元数据与 ZIP 包结构。
- 验证 UDRV 清单、载荷文件清单、声明大小和哈希，不执行包内载荷。
- 生成有序检查报告和可重复的汇总指纹。
- 比较规范化设备配置，并且只根据精确硬件 ID 匹配生成候选兼容关系。
- 可选择通过 Pytyliki ABI 进行原生指标交叉验证。

## 安全模型

默认检查过程不会修改系统。兼容性候选只是供人工审查的证据，不构成驱动推荐或认证。PnP 和 Driver Store 的变更属于独立事务，需要明确批准并记录审计信息。磁盘上存在某个软件包，并不代表它可信或已安装。

## 快速开始

在仓库根目录启动 Python 桌面工作台：

~~~powershell
py -3 oplague_app.py
~~~

主要桌面体验面向 Windows。Python 检查和分析工具在本地运行，并对处理的数据设置边界。

## 原生工作区

仓库还包含用于桌面应用和原生设备管理组件的 Rust 工作区。需要 Rust 1.85 或更高版本：

~~~bash
cargo build --workspace
cargo test --workspace
~~~

## 文档

- [项目契约](docs/UNIFIED_PROJECT_CONTRACT.md)
- [设备兼容性图](docs/DEVICE_COMPATIBILITY_GRAPH.md)
- [UDRV 格式](docs/UDRV_FORMAT_V1.md)
- [安全模块](docs/RED_SPARROW_GUARD.md)

## 参与和许可证

- 不安装、删除、启用、禁用、卸载或修改驱动与设备。
- 不加载或执行被检查的二进制文件，也不解压导入的驱动归档。
- 将导入文件视为不可信数据，并对资源使用和路径进行限制。
- 哈希用于识别内容及检测变化，不等同于发布者签名。
- 哈希链可以帮助发现记录变化，但不是数字签名。
- 硬件 ID 匹配和遥测数据仅供复核，不会自动批准操作。

## 视觉系统

OPlague 的桌面界面采用 Ivan-VHS 产品共用的 **MORA** 设计系统。规范主题名称为 **MORA Light** 和 **MORA Dark**。设备状态、签名信息、警告和错误始终通过文字明确表达，而不会只依赖颜色。

## 项目文档

[功能矩阵](docs/FEATURES.md) · [架构](docs/ARCHITECTURE.md) · [信息架构](docs/INFORMATION_ARCHITECTURE.md) · [OPL 语言参考](docs/OPL_LANGUAGE_V1.md) · [UDRV 格式](docs/UDRV_FORMAT_V1.md) · [发布说明](docs/RELEASE.md) · [文档索引](docs/README.md)

许可证：[Apache-2.0](LICENSE)。

## 新手资源

- [入门指南](GETTING_STARTED.zh-CN.md)
- [常见问题](FAQ.zh-CN.md)

## 仓库工程完整性
项目 0→100 验收地图见[工程完整性配置](docs/REPOSITORY_ENGINEERING_COMPLETENESS_V1.md)。路径与工作流机器契约见[repository-completeness.v1.json](repository-completeness.v1.json)。运行 `python tools/verify_repository_completeness.py` 进行检查。

## 内部前端迁移与架构

当前 HTML/JavaScript/CSS、Slint 和 Tkinter 界面均记录在 [Internal Frontend Migration v1](docs/INTERNAL_FRONTEND_MIGRATION_V1.md)、`.vhs/frontend-migration.v1.json` 和 `examples/frontend-migration.oplag` 中。Reaper 是视图/应用语义的目标语言；Pytyliki 是计划中的 native host/rendering owner。OPLAG 只记录清单，不负责渲染 UI。在替代实现可执行并通过 parity tests 之前，现有前端仍作为兼容界面保留。

```text
设备 / 驱动包 / 已保存报告
          |
          v
   有界 inspection adapters
          |
   +------+------+
   v             v
设备事实       包事实
   +------+------+
          v
    证据 + 变更计划
          |
          v
     本地 JSON 报告
          |
          v
   已批准的事务计划
          |
     PnPUtil + 审计 + 验证
```

Python Workbench 通过 `oplague_app.py` 启动。Rust workspace 包含 `oplague-core`、`oplague-hardware` 和 `oplague-desktop`；它是独立的应用与 adapter 表面。

## 设备管理操作的边界

设备管理仅针对一个明确目标。每次变更都需要准确的 PnP instance、未过期的计划、typed confirmation、已提升权限的 Windows session、驱动包/签名检查、操作后状态验证和本地审计记录。

只读库存和包检查可作为 evidence workflow 使用。管理流程仅支持 Windows；不支持刷写固件、强制删除正在使用的驱动、原始 device IOCTL 或任意注册表编辑。OPlague 不执行 package payload、不加载被检查的 DLL，也不认证硬件兼容性。Hash 只能识别字节，不能代替发布者签名。

## 环境与安装

- Python 3.10+：Python Workbench 和工具。
- Rust 1.85+ 与 Cargo：Rust workspace。
- Windows：实时 Plug-and-Play 采集。

从仓库目录安装 OPlague 用户态包：

```sh
python .ivhs-package-manager/installer.py
python .ivhs-package-manager/installer.py list
python .ivhs-package-manager/installer.py install <package-id> --target ~/Applications/OPlague
python .ivhs-package-manager/installer.py verify --target ~/Applications/OPlague
```

每个包安装在独立子目录。使用 `list` 输出的精确 ID。该安装器只安装 OPlague user-space application packages，**不会安装、更新、启用或加载设备驱动**。参见[安装器指南](.ivhs-package-manager/README.md)和[软件包目录](.ivhs-package-manager/catalog.json)。

## 构建、测试与 CLI

Python inspection Workbench 与 Rust/Slint desktop workspace 的运行时边界不同，但可通过一个仓库命令一起验证：

```sh
make check
```

此命令运行 Python CLI/Workbench 测试和检查、Rust formatting、workspace tests、Clippy 及 Slint desktop build。Windows portable Python package 另有独立的 Windows packaging/smoke-test workflow。

启动 Python Workbench：

```sh
python oplague_app.py
```

生成待审核的驱动安装/更新计划：

```sh
python -m tools.oplague_cli dry-run plan driver-plan-input.json > driver-plan.json
```

在已提升权限的 Windows terminal 中应用已审核计划或管理一个精确设备：

```powershell
python -m tools.oplague_cli driver apply driver-plan.json --backup-dir D:\OPlagueBackups --confirm "APPLY OPLAGUE DRIVER CHANGE"
python -m tools.oplague_cli driver device restart "PCI\VEN_1234&DEV_5678\INSTANCE" --confirm "APPLY OPLAGUE DRIVER CHANGE"
```

其他检查入口：

```sh
python tools/udrv_inspector.py path/to/package.udrv --json
python -m oplague.lang check examples/config-audit.opl
python -m oplague.lang run examples/config-audit.opl
python -m oplag check examples/cloud-platform.oplag
python -m oplag build examples/cloud-platform.oplag --output build/cloud-platform.manifest.json
python -m unittest discover -s tests -v
cargo build --workspace
cargo test --workspace
cargo run -p oplague-desktop
```

OPLAG v2 cloud plan 是 provider-neutral typed plan 和 manifest；它不会直接 provision 云资源。Rust workspace 使用 edition 2024，默认禁止 unsafe Rust；Slint 生成绑定具有范围很窄的代码生成例外。构建 native desktop target 不会让 Windows-only device collection 变得可移植。

## 证据、文档和联邦检查

Evidence Case v1 使用本地 JSON 记录和 append-only hash chain；它不声称提供数字签名或不可否认性。参见 [Evidence Case guide](docs/OPLAGUE_EVIDENCE_CASE_V1.md)。

- [Architecture](docs/ARCHITECTURE.md)
- [Feature matrix](docs/FEATURES.md)
- [UDRV v1 format](docs/UDRV_FORMAT_V1.md)
- [OPL language](docs/OPL_LANGUAGE_V1.md)
- [OPLAG Cloud Language v2](docs/OPLAG_CLOUD_LANGUAGE_V2.md)
- [Steward transaction architecture](docs/DRIVER_TRANSACTION_ARCHITECTURE_V1.md)
- [ChatGPT × GitHub Steward Station](docs/CHATGPT_GITHUB_STATION_V1.md)
- [Security policy](SECURITY.md) · [Contributing](CONTRIBUTING.md)

OPlague 在 `.vhs/toolchain.json` 中发布只读 Python、Rust 和 OPL 验证阶段。从本地 Reaper checkout 运行：

```sh
python tools/federated_toolchain.py --project oplague
```

共享 runner 不会安装、移除、启用、禁用或加载驱动。OPlague 使用 [Apache-2.0](LICENSE)。更改 parser、schema、匹配或 evidence 语义前请阅读 [CONTRIBUTING.md](CONTRIBUTING.md)。
