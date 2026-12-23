# Ren'Py Universal Unlock

一个用于 Ren'Py 的通用 Gallery / Replay 动态解锁脚本备份。脚本文件为 [game/zzz_universal_unlock.rpy](game/zzz_universal_unlock.rpy)。

## 功能

- 按 **F10** 临时切换解锁状态，解锁 Gallery 条件、Replay 入口，以及通过 `renpy.seen_image` / `renpy.seen_label` 判断的自定义内容。
- 按 **F9** 显示或隐藏左上角状态 HUD；HUD 隐藏时，F10 仍然有效。
- 关闭解锁后恢复 Gallery 按钮和图片的原始条件。
- 不修改 Ren'Py 的 persistent 或普通存档；开关状态仅在内存中生效。

## 安装

将 `game/zzz_universal_unlock.rpy` 放入 Ren'Py 项目的 `game/` 目录，然后启动游戏。若添加或移除脚本后发现旧逻辑仍残留，可清理项目的 `game/cache/` 目录并重启游戏。

## 快捷键

| 按键 | 操作 |
| --- | --- |
| F10 | 切换解锁状态 |
| F9 | 显示或隐藏 HUD |

此脚本会替换部分 Ren'Py 查询函数，并尝试兼容 `Replay`；不同 Ren'Py 版本或游戏自定义实现可能有差异，建议先在目标项目中确认运行效果。

## 文件

- `game/zzz_universal_unlock.rpy` — 原始 Ren'Py 脚本。
