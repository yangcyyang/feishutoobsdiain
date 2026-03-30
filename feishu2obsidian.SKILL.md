---
name: feishu2obsidian
version: 1.0.1
description: "飞书文档导出 → Obsidian 清洗工具。【前置步骤：需先安装 Chrome 扩展 https://chromewebstore.google.com/detail/cloud-document-converter/ehkomhhcinhikfddnmklbloahaakploh 下载飞书文档】触发信号：(1) 用户提供一个文件夹路径，该路径看起来像飞书导出（含「《》」书名号、或路径包含中文文档名、或用户说「飞书导出/飞书文档/feishu」）；(2) 用户说「整理成 Obsidian 格式」「转成 obsidian 能看的」「帮我清洗一下这个 md」；(3) 用户抱怨导出的 markdown 里有乱码、span 标签、&#x 这类 HTML 实体；(4) 用户说「把这个文件夹放进 vault」「导入到 obsidian」。处理内容：解码 HTML 实体乱码、剥离 <span> 标签、复制图片并修正路径、清理多余空行、添加 frontmatter。"
---

# feishu2obsidian

将飞书导出文件夹一键处理为 Obsidian 可读的干净 Markdown 文档。

## ⚠️ 前置步骤：安装浏览器扩展

**必须先安装 Chrome 扩展才能下载飞书文档：**

🔗 **Cloud Document Converter**
https://chromewebstore.google.com/detail/cloud-document-converter/ehkomhhcinhikfddnmklbloahaakploh

### 使用步骤：
1. 点击上方链接安装 Chrome 扩展
2. 在飞书文档页面点击扩展图标
3. 选择导出格式（推荐 Markdown）
4. 下载得到一个 zip 文件或文件夹
5. 解压后将文件夹路径提供给本 skill

---

## 脚本位置

```
/Users/cy/Documents/03 life/AI design/OrbitOS-CN/99_系统/脚本/feishu2obsidian.py
```

## 触发信号识别

用户通常会以以下方式提供输入，注意识别：

- 直接粘贴路径：`/Users/cy/Documents/《某文档》`
- 拖拽文件夹到终端带引号：`'/Users/cy/Documents/《某文档》'`
- 描述性语言：「帮我整理这个飞书文档」「把这个文件夹转成 Obsidian 格式」

**如果用户没有提供路径，先询问：** 「请提供飞书导出的文件夹路径（直接拖入文件夹即可）」

## 执行流程

### 第一步：确认参数

从用户输入中提取：

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `src` | 飞书导出文件夹路径（必填） | — |
| `--area` | 输出到 Vault 的哪个分区 | `50_资源` |
| `--output` | 完全自定义输出路径（可选） | — |

常用分区映射：
- 学习资料、白皮书、参考手册 → `50_资源`
- 深度研究、调研报告 → `30_研究`
- 项目文档 → `20_项目`

根据文件夹名称或用户描述，**智能推断合适的分区**，不必每次都询问。

### 第二步：执行脚本

```bash
python3 "/Users/cy/Documents/03 life/AI design/OrbitOS-CN/99_系统/脚本/feishu2obsidian.py" \
  "<src_path>" \
  --area "<area>"
```

如果用户指定了 `--output`：
```bash
python3 ".../feishu2obsidian.py" "<src_path>" --output "<output_path>"
```

### 第三步：报告结果

脚本执行完后，向用户汇报：

```
✅ 处理完成

📄 输出文件：<输出路径>/文档名.md
🖼️  图片：X 张（已复制到 images/ 子文件夹）
📊 行数：原始 X 行 → 清洗后 X 行
```

如有 `⚠️` 警告（少量 HTML 残留），告知用户可能需要人工检查对应段落。

## 常见错误处理

| 错误 | 原因 | 解决方式 |
|------|------|---------|
| `路径不存在` | 路径错误或含空格未转义 | 请用户重新提供，提示用引号包裹路径 |
| `未找到 .md 文件` | 文件夹结构不对（非飞书标准导出） | 告知用户需要飞书「导出为 Markdown」的标准格式 |
| `Permission denied` | Python 脚本无执行权限 | 运行 `chmod +x` 修复 |

## 什么是「飞书标准导出」格式

本技能处理的是飞书文档通过「导出 → Markdown & 图片」功能生成的文件夹，其结构为：

```
《文档名》/
├── 《文档名》.md      ← 主文档（含 HTML 标签和实体编码）
└── images/           ← 图片文件夹（文件名带文档名前缀）
    ├── 《文档名》-abc123.png
    └── 《文档名》-image.png
```
