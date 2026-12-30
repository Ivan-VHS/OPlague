# OPlague：设备与驱动管理工作台

> 以 Windows 为主要目标的设备、驱动和软件包证据检查工作台；管理性操作必须经过明确授权并留下审计记录。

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

请参阅 [CONTRIBUTING.md](CONTRIBUTING.md)、[SECURITY.md](SECURITY.md) 和 [LICENSE](LICENSE)。
