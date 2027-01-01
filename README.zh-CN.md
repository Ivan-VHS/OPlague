# OPlague — Windows 设备与驱动管理工作台

> 检查 Windows 硬件、分析驱动包、比较设备标识，并通过可追溯证据审查受控的设备管理操作。

[English (US)](README.md) · [Українська](README.uk.md) · [Русский](README.ru.md) · **简体中文**

<p align="center"><img src="docs/uiux/hero.svg" alt="OPlague device and driver management workbench preview" width="100%"></p>
<p align="center"><sub>Visual concept preview — not a verified screenshot of the running Workbench.</sub></p>

OPlague 是面向 Windows 的硬件清单与驱动生命周期工作台。它整合了有界驱动包检查、设备证据、兼容性候选关系、本地报告，以及独立受控的管理流程。核心原则是：检查过程不修改系统；任何系统变更都必须指定准确目标、明确批准并验证执行后的状态。

## 核心能力

- **设备清单：** 通过 Windows Plug-and-Play 获取设备标识、状态和制造商元数据。
- **驱动包检查：** 解析 INF、ZIP 和 UDRV 输入，并限制路径、条目、大小和解压资源。
- **完整性证据：** 验证清单、文件目录、声明大小、哈希以及部分 Authenticode 元数据。
- **兼容性审查：** 比较规范化硬件 ID，为人工审查生成候选关联。
- **本地证据记录：** 保存有序检查结果和摘要指纹。
- **受控管理：** 通过独立 Windows 管理流程执行指定的 PnP 设备操作和签名 INF 工作流。

## 安全模型

检查过程不会执行驱动包内容、加载被检查的 DLL 或更改设备状态。硬件 ID 匹配只是供审查的证据，并不等于完整兼容性认证。哈希用于识别字节内容，不是发布者签名；有效签名也不能证明驱动绝对安全。

设备或 Driver Store 变更属于独立事务，需要精确的设备或软件包、经过审阅的计划、明确的类型化确认、已提升权限的 Windows 会话、完整性检查、审计记录以及操作后的状态验证。受支持的更新/移除流程会先导出驱动包；自动回滚仅限于已验证的单设备更新场景。

OPlague 不烧录固件、不强制删除正在使用的驱动、不执行任意注册表编辑，也不提供通用的原始设备 IOCTL 接口。

## 工作台与技术栈

- 用于检查和本地工作流的 Python 桌面工作台。
- 包含 Slint 桌面组件和硬件适配器的 Rust workspace。
- Python 3.10+：Python 工作台和工具。
- Rust 1.85+ 与 Cargo：Rust workspace。
- Windows：实时 Plug-and-Play 采集和设备管理。受支持主机也可进行离线驱动包及已保存报告检查。

## 验证仓库

在仓库根目录运行统一检查入口：

```sh
make check
```

该命令会运行 Python 检查、Rust 格式验证、workspace 测试、Clippy 和 Slint 桌面构建。Windows 打包及 smoke test 由独立平台工作流维护。

## 文档

- [系统架构](docs/ARCHITECTURE.md)
- [设备工作台体验](docs/DEVICE_WORKBENCH_EXPERIENCE_V1.md)
- [前端迁移计划](docs/INTERNAL_FRONTEND_MIGRATION_V1.md)
- [安全政策](SECURITY.md)
- [发布版本](https://github.com/Ivan-VHS/OPlague/releases)
- [贡献指南](CONTRIBUTING.md) · [许可证](LICENSE)

## 搜索关键词

Windows 设备管理器 · 驱动包检查 · Plug and Play · INF 验证 · 硬件 ID 匹配 · Driver Store · Authenticode 元数据 · Rust Slint 桌面应用 · Windows 驱动生命周期
