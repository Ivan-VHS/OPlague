# OPlague — 设备与驱动证据检查工作台

> 项目总览：[Ivan-VHS 项目组合索引](https://github.com/Ivan-VHS/Reaper/blob/main/docs/IVAN_VHS_PORTFOLIO_INDEX.md).

![OPlague — Ivan-VHS portfolio hero](docs/uiux/hero.svg)

**IVAN-VHS / IMPERIAL NOIR & GLASS.** 本项目采用统一的作品集视觉外壳，同时保留 OPlague 的只读边界、证据模型与技术限制。[作品集品牌规范](https://github.com/Ivan-VHS/Reaper/blob/main/docs/IVAN_VHS_PORTFOLIO_BRAND_STANDARD_V1.md)。

**只读 Windows 设备清单、驱动证据与兼容性检查工作台。**

OPlague 收集本地设备信息，检查驱动包并生成带有来源记录的证据报告。产品仅提供设备清单、软件包分析、签名证据、兼容性比较和只读审查计划，不修改系统。

OPlague 是一款本地设备与驱动包检查工具。它以只读方式收集设备信息，检查用户选定的软件包元数据，比较硬件标识，并生成带来源信息的报告。它用于帮助用户理解数据，不负责安装驱动，也不会替用户自动作出结论。


## 设备与驱动检查

桌面版展示设备清单、软件包与签名证据、标识符比较，以及供人工审阅的描述性变更计划。计划只是报告，不是执行授权。

OPlague 不会暂存、安装、更新、删除、启用、禁用、重启或回滚设备/驱动程序。它不会调用 PnPUtil、启动提权服务或请求管理员权限。

设备清单、软件包检查、签名验证和计划生成均为只读操作。OPlague 不执行系统写入，也不刷写固件。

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
| 设备清单 | 收集 PnP 标识符与状态 | 只读；不改变设备状态 |
| 驱动包证据 | 检查 INF 元数据、签名、标识符和哈希 | 不暂存、不安装、不更新、不删除 |
| 驱动包检查 | 路径、条目、大小、哈希和元数据限制 | 没有恶意软件或绝对安全 |
| 签名检查 | 签名、发布者和时间戳元数据 | 已签名驱动一定安全 |
| Hardware-ID 匹配 | 精确的规范化标识符 | 完整设备兼容性 |
| UDRV v1 | 版本化清单和文件完整性元数据 | 安装或加载驱动 |
| OPL v1 | 类型化、有界、工作区受限的检查计划 | 任意主机代码执行 |
| Evidence Case v1 | 本地 JSON 记录与追加式 hash chain | 数字签名或不可否认性 |
| Rust desktop | 基于 Slint 的设备清单界面 | 与所有 Python 检查能力完全等价 |

**要求：** Python 3.10 或更高版本。实时设备清单需要 Windows；离线文件与报告检查也可在其他平台运行。

设备清单、软件包检查、签名验证和计划生成均为只读操作。OPlague 不安装、更新、删除、启用、禁用、重启或回滚设备/驱动程序。它不会执行软件包 payload 或加载待检查的 DLL，也不对刷写固件提供支持。Hash 用于识别字节，不等于发布者签名。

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
