# OPlague — Windows 设备与驱动管理工作台

> 以 Windows 为主要目标的设备、驱动和软件包证据检查工作台；管理性操作必须经过明确授权并留下审计记录。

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

请参阅 [CONTRIBUTING.md](CONTRIBUTING.md)、[SECURITY.md](SECURITY.md) 和 [LICENSE](LICENSE)。
