# OPlague — 只读硬件清单与驱动包检查工具

OPlague 是一款本地优先的 Windows 设备清单和跨平台离线驱动包分析工作站。它读取设备与驱动包元数据、比较 hardware ID 并生成带来源记录的证据报告，不会安装或修改驱动。

## 儿童小课堂

OPlague 用于查看设备和驱动包信息。它不是驱动安装器、修复工具或兼容性认证器。

## 先看证据，再做决定

- Windows Plug-and-Play 清单：设备标识、状态和制造商元数据。
- 离线检查 INF、ZIP 和 UDRV，并限制路径、条目、大小和压缩资源。
- hardware ID 精确匹配只生成待审查候选，不构成兼容认证。
- Evidence cases 保存有序 JSON 记录、来源信息和 hash chain。
- 不可用的 telemetry 数值保持未知，不会被伪造。
- OPL 可表达类型化、受限、只读的检查与报告工作流。

## 更安全的驱动研究方式

OPlague 不安装、删除、启用、禁用、卸载或修改驱动。它不会运行包 payload、加载检查中的 DLL 或刷写 firmware。导入文件始终视为不可信数据，并受到 parser 和资源限制。Hash 用于识别字节，不代表发布者签名。

实时 Plug-and-Play 清单仅支持 Windows。离线文件和报告分析可在支持的桌面平台运行。

## 开始使用

**要求：** Python 3.10+。

~~~sh
python oplague_app.py
~~~

检查选定的 UDRV 包：

~~~sh
python tools/udrv_inspector.py path/to/package.udrv --json
~~~

比较 evidence snapshot 与驱动包：

~~~sh
python -m tools.rollback_evidence --snapshot path/to/before-change.snapshot.json --package archive/previous-driver.udrv
~~~

OPL 计划可通过 python -m oplague.lang check examples/config-audit.opl 校验，并通过 python -m oplague.lang run examples/config-audit.opl 执行。离线测试命令为 python -m unittest discover -s tests -v。

## 探索工作台

- [功能矩阵](docs/FEATURES.md) · [架构](docs/ARCHITECTURE.md)
- [UDRV 格式](docs/UDRV_FORMAT_V1.md) · [OPL 语言](docs/OPL_LANGUAGE_V1.md)
- [Evidence Case v1](docs/OPLAGUE_EVIDENCE_CASE_V1.md) · [设备兼容性图](docs/DEVICE_COMPATIBILITY_GRAPH.md)
- [GPU telemetry bridge](docs/GPU_TELEMETRY_BRIDGE_V1.md) · [安全策略](SECURITY.md)

CI、Windows desktop 和 CodeQL 徽章链接到实时 workflow。2026-12-08 最近一次 mainline 检查中，CI 与 desktop build 失败，而 CodeQL 成功。截图刷新 workflow 也未能成功完成。

## OPlague 的原则

本地检查。保存来源。限制每个 parser。区分候选与结论。不要在检查工具中执行会改变设备的操作。

修改 parser、schema、matching 或 telemetry 前请阅读 [CONTRIBUTING.md](CONTRIBUTING.md)。OPlague 使用 [Apache-2.0](LICENSE) 许可证。