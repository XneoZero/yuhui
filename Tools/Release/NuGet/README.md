# yuhui · 玉林市育辉高级中学校园漫游

此包供手动提取桌面应用，不提供 .NET 类库，也不会自动安装或启动程序。只需要一个平台时，可直接从 [GitHub Releases](https://github.com/XneoZero/yuhui/releases) 下载对应的 ZIP。

1. 将下载的 `.nupkg` 文件扩展名改为 `.zip`，解压后进入 `tools` 文件夹。
2. 在该目录打开终端。Windows 可在 PowerShell 运行 `Get-FileHash *-Windows-x64.zip -Algorithm SHA256`，与 `SHA256SUMS.txt` 中对应的值核对。macOS 可运行 `shasum -a 256 -c SHA256SUMS.txt` 校验两个文件。
3. 校验通过后，选择对应系统的 ZIP 继续解压。

| 系统 | 启动方式 |
| --- | --- |
| Windows x64 | 完整解压 `*-Windows-x64.zip`，保留同目录的文件，双击 `yuhui/yuhui.exe`。 |
| macOS 12 及以上（Apple Silicon 或 Intel） | 在访达中解压 `*-macOS-Universal.zip`，将 `yuhui.app` 拖到「应用程序」后打开。此版本未经 Apple 公证，系统可能提示无法验证开发者。 |

单击窗口进入漫游，按 WASD 移动，用鼠标转向。按 Tab 俯视校园，按 Esc 释放鼠标。
