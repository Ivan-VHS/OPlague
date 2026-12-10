# OPlague — 入门指南

本指南介绍如何安全地盘点设备并检查驱动程序包。

## 1. OPlague 的用途

OPlague 收集本地硬件元数据，检查选定的驱动程序包文件，比较规范化硬件标识符，并生成带来源信息的证据报告。检查流程仅执行只读操作。它不会安装、删除、启用或禁用驱动程序，不会加载驱动程序、执行包内载荷、刷写固件，也不会认证驱动程序是否安全或兼容。

实时 Plug-and-Play 设备采集仅适用于 Windows。离线软件包和已保存报告的工作流可在受支持的主机上运行。

## 2. 环境要求

- Python 3.10+：用于 Python Workbench 和工具。
- Rust 1.85+ 与 Cargo：用于 Rust workspace。
- Windows：用于实时 Plug-and-Play 设备采集。

## 3. 启动 Python Workbench

在仓库根目录运行：

~~~sh
python oplague_app.py
~~~

使用界面检查受支持的本地设备和软件包元数据。导入文件应视为不可信输入；解析器会执行输入大小和资源限制。

## 4. 检查软件包

检查 UDRV 软件包：

~~~sh
python tools/udrv_inspector.py path/to/package.udrv --json
~~~

请检查输入来源、解析器警告、签名元数据、哈希以及未知字段。硬件 ID 匹配仅表示候选关系，需要人工复核，并不等于完整兼容性结论。哈希用于标识字节内容，不是发布者签名。

## 5. 尝试 OPL 示例

先检查 inspection plan，再运行：

~~~sh
python -m oplague.lang check examples/config-audit.opl
python -m oplague.lang run examples/config-audit.opl
~~~

受支持的 OPL 流程具有类型约束、资源边界和 workspace 限制，不是任意主机代码执行环境。

## 6. 运行测试并构建 Rust workspace

~~~sh
python -m unittest discover -s tests -v
cargo build --workspace
cargo test --workspace
cargo run -p oplague-desktop
~~~

Slint 桌面程序是独立的 Rust 应用层；不要假设它已经覆盖 Python 的全部检查流程。

## 7. 后续阅读

请先阅读[文档索引](docs/README.md)、[架构](docs/ARCHITECTURE.md)、[功能矩阵](docs/FEATURES.md)、[UDRV v1 格式](docs/UDRV_FORMAT_V1.md)和[OPL 语言](docs/OPL_LANGUAGE_V1.md)。

## 首次贡献检查清单

保持软件包解析的边界，并在报告中保留数据来源。为异常输入增加测试；不要把检查流程变成隐式驱动安装或执行流程。
