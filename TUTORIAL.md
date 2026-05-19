# 📖 使用教程 — CAD AI 建筑插件

## 环境准备（Windows）

```cmd
git clone https://github.com/Arxchibobo/cad-arch-ai-plugin.git
cd cad-arch-ai-plugin
pip install -r requirements.txt
set OPENAI_API_KEY=sk-你的key（AI 功能需要）
```

## 快速开始

### 功能 1: 查看图层清单

```cmd
python -m cad_plugin --input examples/sample.dxf --action inventory
```

输出所有图层及其实体数量、颜色等信息。

### 功能 2: 自动标注尺寸

为指定图层的所有线段添加尺寸标注：

```cmd
python -m cad_plugin --input examples/sample.dxf --action auto-dimension --layer WALL --output dimensioned.dxf
```

### 功能 3: 批量重命名图层

准备 `layers.json`：
```json
{
  "WALL": "A-WALL",
  "DOOR": "A-DOOR",
  "WINDOW": "A-WIND"
}
```

执行：
```cmd
python -m cad_plugin --input drawing.dxf --action rename-layers --map layers.json --output renamed.dxf
```

### 功能 4: AI 自然语言操作

用中文描述你想做什么：

```cmd
python -m cad_plugin ai "给所有 WALL 图层的线段添加尺寸标注"
python -m cad_plugin ai "把 0 图层的颜色改为红色"
python -m cad_plugin ai "删除所有空图层"
python -m cad_plugin ai "创建一个 10x5 的矩形在坐标 (0,0)"
```

AI 会生成对应的 ezdxf Python 代码并执行。

## 支持的操作

| 操作 | 命令 | 说明 |
|------|------|------|
| 图层清单 | `--action inventory` | 列出所有图层信息 |
| 自动标注 | `--action auto-dimension` | 为线段添加尺寸 |
| 重命名图层 | `--action rename-layers` | 批量改名 |
| 设置属性 | `--action set-properties` | 批量改颜色/线型 |
| 改颜色 | `--action change-color` | 改指定图层颜色 |
| 删除图层 | `--action delete-layer` | 删除空图层 |
| AI 模式 | `ai "描述"` | 自然语言操作 |

## 需要 AutoCAD 吗？

**不需要！** 基本功能全部基于 `ezdxf` 库，直接读写 DXF 文件。

如果安装了 AutoCAD，可以用 COM 自动化进行实时操作：
```cmd
python -m cad_plugin com --action draw-line --start 0,0 --end 100,100
```

## 适用场景

- 建筑施工图图层规范化
- 批量添加尺寸标注
- 图纸合规检查（图层命名规范）
- 重复性 CAD 操作自动化
