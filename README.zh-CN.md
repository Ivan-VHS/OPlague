# OPlague — 设备与驱动证据检查工作台

<!-- README_LANGUAGE_SWITCHER -->
**语言：** [English](README.md) · [简体中文](README.zh-CN.md) · [Русский](README.ru.md) · [Українська](README.uk.md)
<!-- /README_LANGUAGE_SWITCHER -->
> 项目总览：[Ivan-VHS 项目组合索引](https://github.com/Ivan-VHS/Reaper/blob/main/docs/IVAN_VHS_PORTFOLIO_INDEX.md).

![OPlague — Ivan-VHS portfolio hero](docs/uiux/hero.svg)

**IVAN-VHS / IMPERIAL NOIR & GLASS.** 本项目采用统一的作品集视觉外壳，同时保留 OPlague 的只读边界、证据模型与技术限制。[作品集品牌规范](https://github.com/Ivan-VHS/Reaper/blob/main/docs/IVAN_VHS_PORTFOLIO_BRAND_STANDARD_V1.md)。

**Windows 硬件清单、驱动分析与受控设备/驱动管理工具。**

OPlague 收集本地设备信息，检查驱动包并生成带有来源记录的证据报告。它还提供独立的、需明确批准的 Windows PnP 设备与 Driver Store 管理路径。

OPlague 是一款本地设备与驱动包检查工具。它以只读方式收集设备信息，检查用户选定的软件包元数据，比较硬件标识，并生成带来源信息的报告。它用于帮助用户理解数据，不负责安装驱动，也不会替用户自动作出结论。


## 设备与驱动管理

桌面版新增独立管理选项卡。支持启用、禁用或重启选定的 PnP 设备；将已签名 INF 包加入 Driver Store；为唯一的证据匹配候选设备安装/更新驱动；移除未使用且非启动关键的 OEM 驱动包。

每项更改都会先生成计划并显示风险，然后要求输入确认短语。用户必须以已提升权限的 Windows 会话启动 OPlague；应用不会自动提权。更新/移除前会导出旧驱动包。自动回滚仅限于已验证的新驱动只绑定到目标设备的情形。

清单和包检查仍是非修改流程。当前变更后端仅支持 Windows；不支持固件刷写、强制删除活动驱动、原始设备 IOCTL 或任意注册表修改。

## 主要工作流

## 可以检查什么

- **设备清单。** 只读获取 Windows Plug-and-Play 标识、状态和制造商信息，不修改设备配置。
- **驱动包元数据。** 在路径、条目数量、文件大小和压缩率限制内检查 INF、ZIP 和 UDRV 元数据。
- **签名信息。** 读取所选文件的 Authenticode 状态、签名者和时间戳信息；这不是通用的恶意软件或安全结论。
- **硬件 ID 候选项。** 规范化标识并查找精确匹配。匹配结果只是人工复核线索，不代表兼容性认证。
- **本地证据。** 生成有序报告、版本化 JSON 快照、内容指纹和哈希链证据记录。
- **可重复检查。** OPL 是用于支持格式的类型化、只读检查流程的受限语言。
- **跨平台离线工作流。** 支持的文件和报告工作流可在 Windows、Linux 和 macOS 上运行；实时 Plug-and-Play 设备清单仅支持 Windows。

| 组件 | 当前职责 | 不能证明 |
|---|---|---|
| 设备清单 | Windows PnP 元数据 | 驱动健康状态 |
| 设备管理 | 对单个 PnP 实例启用、禁用或重启 | 计划、确认和管理员权限 |
| Driver Store 管理 | 暂存/安装签名 INF，移除未使用 OEM 包 | 备份、审计，不使用 force |
| 驱动包检查 | 路径、条目、大小、哈希和元数据限制 | 没有恶意软件或绝对安全 |
| 签名检查 | 签名、发布者和时间戳元数据 | 已签名驱动一定安全 |
| Hardware-ID 匹配 | 精确的规范化标识符 | 完整设备兼容性 |
| UDRV v1 | 版本化清单和文件完整性元数据 | 安装或加载驱动 |
| OPL v1 | 类型化、有界、工作区受限的检查计划 | 任意主机代码执行 |
| Evidence Case v1 | 本地 JSON 记录与追加式 hash chain | 数字签名或不可否认性 |
| Rust desktop | 基于 Slint 的设备清单界面 | 与所有 Python 检查能力完全等价 |

**要求：** Python 3.10 或更高版本。实时设备清单需要 Windows；离线文件与报告检查也可在其他平台运行。

包检查流程不会修改系统。设备和 Driver Store 变更必须经过精确目标、限时计划、键入式确认、已提升权限的 Windows 会话、签名/哈希检查、操作后验证和本地审计。OPlague 不刷写固件、不执行包 payload、不强制删除活动驱动，也不保证所有设备都可回滚。Hash 用于识别字节，不等于发布者签名。

![OPlague 工作台界面预览](assets/screenshots/oplague-workbench.png)

检查 UDRV 软件包并输出 JSON：

| 主题 | 规范入口 |
|---|---|
| 已交付功能与成熟度 | [功能矩阵](docs/FEATURES.md) · [开发状态](docs/FEATURES.md) |
| 系统边界与模块职责 | [架构](docs/ARCHITECTURE.md) |
| 驱动包交换格式 | [UDRV v1](docs/UDRV_FORMAT_V1.md) |
| OPL 语法与语义 | [OPL v1 语言规范](docs/OPL_LANGUAGE_V1.md) |
| 数学与证据契约 | [数学索引](math/README.md) |
| 已记录的工程决策 | [ADR](docs/adr/README.md) |

检查并运行 OPL 示例：

~~~sh
python -m oplague.lang check examples/config-audit.opl
python -m oplague.lang run examples/config-audit.opl
~~~

运行离线测试：

~~~sh
python -m unittest discover -s tests -v
~~~

OPL 当前支持的语言范围见 [OPL v1 参考](docs/OPL_LANGUAGE_V1.md)，本地证据记录见 [Evidence Case v1 指南](docs/OPLAGUE_EVIDENCE_CASE_V1.md)。

## 安全边界

OPlague 是检查工具，不是驱动管理器、更新器、安装程序或修复工具。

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
