# 词阶 CiJie v1.88.0 PWA 离线包说明

- 目录：`dist/cijie-pwa-v1.88/`。
- 入口：`index.html`（3,613,507 字节，SHA-256 `0709c60b11cc65c3b38c4db4864d822b4b227f1bf99eba9f7a06e0a9d197fc08`）。
- 清单：`manifest.webmanifest`（SHA-256 `ad744ce35b0f904090d9ea9d7504ac601b85a198c876d0d9c75ac9fbe964cd81`），`display=standalone`，`start_url=./index.html`，`scope=./`，`theme_color=#0f5c5c`。
- Service Worker：`sw.js`（SHA-256 `7d3bd671853cd267245427f2acd514742beb4ceabda095b2d11fc90ca4d44a64`），缓存 `cijie-pwa-v1.88.0`，预缓存 5 项，同源缓存优先、网络回退。
- 图标：192×192 / 512×512 原创 PNG，Python 标准库生成，无外部图片、无第三方字体。
- 安装：部署到 HTTPS 静态空间或 localhost；Chrome/Edge 地址栏安装或菜单 → 安装应用；iOS Safari 分享 → 添加到主屏幕。
- 回退：没有 HTTPS 或直接双击单文件时，仍使用 `dist/cijie-learning-loop-v1.88.html`；PWA 功能不影响单文件功能。
- 边界：桌面 Chromium 无头 E2E 已执行；真实 Android/iOS 手机矩阵仍待实测；PWA 不是原生 App，不提供应用商店分发。
