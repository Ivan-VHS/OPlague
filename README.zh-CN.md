<!-- OPlague README · 简体中文 · top-tier repository identity v1 -->
<div align="center">
<img src="config/assets/screenshots/oplague-workbench.png" alt="OPlague desktop workbench screenshot" width="100%" />
<img src="docs/uiux/oplague-prism-field-preview.svg" alt="OPlague device and package evidence visual" width="49%" />
<img src="config/assets/ui/oplague-prism-route.svg" alt="OPlague inspection route visual" width="49%" />

# OPlague — Windows 设备与驱动管理工作台

**检查软件包证据，审查兼容性，只执行经过明确授权和审计的更改。**

[English](README.md) · [Українська](README.uk.md) · [Русский](README.ru.md) · [简体中文](README.zh-CN.md)

<img src="https://img.shields.io/badge/Platform-Windows-171717?style=for-the-badge" alt="Windows target" />
<img src="https://img.shields.io/badge/Desktop-Rust%20%2B%20Slint-d4af37?style=for-the-badge" alt="Rust and Slint desktop" />
<img src="https://img.shields.io/badge/Packages-INF%20%7C%20ZIP%20%7C%20UDRV-171717?style=for-the-badge" alt="INF ZIP and UDRV packages" />
</div>

## 项目概览

OPlague 是面向 Windows 的设备与驱动工作台，支持设备清单、驱动包检查、兼容性审查以及受保护的管理操作。只读证据收集与可能改变设备状态的操作被明确分离。

## 核心能力

- 采集即插即用设备标识、状态和制造商元数据。
- 在路径、条目数量、大小和解压限制下检查 INF、ZIP 与 UDRV 软件包。
- 验证清单、文件列表、声明大小、哈希及选定的 Authenticode 元数据。
- 比较规范化硬件 ID，并为人工审查提供候选兼容关系。
- 保存有序的本地证据记录和摘要指纹。
- 仅通过 Windows 管理路径执行选定的 PnP 操作和签名 INF 工作流。

## 检查与授权流程

```text
设备清单 → 限制内解析 → 验证完整性证据 → 比较硬件标识 → 人工审查 → 明确授权管理操作。
```

## 快速开始

主要目标平台为 Windows。桌面工作台使用 Rust/Slint；构建工作区需要 Rust 工具链。

启动桌面工作台：

```powershell
cargo run --manifest-path apps/desktop/Cargo.toml
```

## 安全与信任边界

检查过程不会执行软件包载荷、加载被检查 DLL 或改变设备状态。硬件 ID 匹配仅是审查线索，不是兼容性认证。哈希用于标识字节内容，并不能证明发布者身份。管理操作必须显式授权。

## 架构职责

Reaper 负责应用策略、工作流决策与验证。Rust/Slint 提供原生 Windows 桌面宿主及受授权的设备管理边界。

## 文档

- [Device compatibility graph](docs/DEVICE_COMPATIBILITY_GRAPH.md)
- [UDRV package format](docs/UDRV_FORMAT_V1.md)
- [Red Sparrow safety guard](docs/RED_SPARROW_GUARD.md)
- [Unified project contract](docs/UNIFIED_PROJECT_CONTRACT.md)
- [Security policy](docs/SECURITY.md)
- [Contributing](docs/CONTRIBUTING.md)
- [License](LICENSE)

## 构建与验证

```bash
cargo build --workspace
cargo test --workspace
```

## 参与贡献与许可

Contributions should follow [CONTRIBUTING.md](docs/CONTRIBUTING.md). Report vulnerabilities using [SECURITY.md](docs/SECURITY.md). Licensing terms are in [LICENSE](LICENSE).

---

<sub>Maintained by [Ivan-VHS](https://github.com/Ivan-VHS). Device changes remain explicit, authorized and separate from read-only inspection.</sub>
