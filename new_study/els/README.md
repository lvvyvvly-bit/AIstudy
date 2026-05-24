# 俄罗斯方块 (Tetris)

使用 Python 3.11 + [pygame](https://www.pygame.org/) 编写的单机俄罗斯方块小游戏。（若你只装了多个 Python，请用 `py -3.11` 创建虚拟环境。）

## 环境准备（Windows PowerShell）

本机推荐 **Python 3.11**（与 `requirements.txt` 中的预编译 `pygame` 匹配）。安装好 3.11 后在 `els` 目录执行：

```powershell
py -3.11 -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

仅用 `python -m venv venv` 时，会先用到系统默认版本（未必是 3.11）。

## 运行

```powershell
python tetris.py
```

如遇执行策略阻止激活虚拟环境：

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

## 操作说明

| 按键 | 作用 |
|------|------|
| ← / → | 左右移动 |
| ↓ | 软降（加速下落） |
| ↑ | 顺时针旋转 |
| 空格 | 硬降（一落到底） |
| P | 暂停 / 继续 |
| ESC | 退出 |

消除行可获得分数；随等级提高，下落会逐渐变快。
