<!-- OPlague README · zh · project maintainer: Ivan-VHS -->
<div align="center">
<img src="assets/screenshots/oplague-workbench.png" alt="OPlague 桌面工作台截图" width="100%" />
<img src="docs/uiux/oplague-prism-field-preview.svg" alt="OPlague 设备与驱动包证据视觉图" width="49%" />
<img src="assets/ui/oplague-prism-route.svg" alt="OPlague 检查路径视觉图" width="49%" />

# OPlague — Windows 设备与驱动管理工作台

**检查驱动包证据、审查兼容性，并且只执行明确授权且可审计的更改。**

[English](README.md) · [Українська](README.uk.md) · [Русский](README.ru.md) · [简体中文](README.zh-CN.md)

<img src="https://img.shields.io/badge/Platform-Windows-171717?style=for-the-badge" alt="Windows" />
<img src="https://img.shields.io/badge/Desktop-Rust%20%2B%20Slint-f0c94a?style=for-the-badge" alt="Rust and Slint" />
<img src="https://img.shields.io/badge/Native-Rust-171717?style=for-the-badge" alt="Rust workspace" />
<img src="https://img.shields.io/badge/README-4_languages-f0c94a?style=for-the-badge" alt="Four languages" />
</div>

## 项目简介

OPlague 是一款以 Windows 为主要目标的平台工作台，用于设备清单、驱动包检查、兼容性审查以及受控管理操作。项目将只读证据收集与可能改变设备状态的操作明确分离。

## 核心能力

- 收集 Plug-and-Play 设备标识、状态与制造商元数据。
- 检查 INF、ZIP 和 UDRV 驱动包，并限制路径、条目数量、文件大小与解压规模。
- 验证清单、文件库存、声明大小、哈希以及选定的 Authenticode 元数据。
- 比较规范化硬件 ID，生成供人工复核的候选兼容关系。
- 保存有序的本地证据记录与摘要指纹。
- 通过 Windows 管理路径支持选定的 PnP 操作和签名 INF 工作流。

## 检查流程

`设备清单 → 有界解析 → 验证完整性证据 → 比较硬件标识 → 人工审查 → 显式授权管理操作。`

## 技术栈

| Area | Details |
|---|---|
| 工作流与业务策略 | Reaper (.rpr) |
| 原生桌面外壳 | Rust / Slint |
| 原生工作区 | Rust |
| 主要目标平台 | Windows |
| 驱动包格式 | INF、ZIP 与 UDRV |
| 证据 | 清单、哈希与选定签名元数据 |

## 快速开始

**启动原生工作台**

```powershell
cargo run --manifest-path apps/desktop/Cargo.toml
```

**构建并测试 Rust 工作区**

```bash
cargo build --workspace
cargo test --workspace
```

## 安全模型

检查过程不会执行驱动包载荷、加载被检查的 DLL 或改变设备状态。硬件 ID 匹配只是复核信号，不是兼容性认证。哈希用于识别字节内容，不等同于发布者签名。管理操作必须保持显式授权。

## 文档

- [设备兼容性图谱](docs/DEVICE_COMPATIBILITY_GRAPH.md)
- [UDRV 驱动包格式](docs/UDRV_FORMAT_V1.md)
- [Red Sparrow 安全防护](docs/RED_SPARROW_GUARD.md)
- [统一项目契约](docs/UNIFIED_PROJECT_CONTRACT.md)
- [安全策略](SECURITY.md)
- [Contributing](CONTRIBUTING.md)
- [许可证](LICENSE)

## 项目维护者

[ Ivan-VHS ](https://github.com/Ivan-VHS)
