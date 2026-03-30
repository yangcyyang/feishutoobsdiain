# Feishu to Obsidian

飞书文档导出 → Obsidian 清洗工具

## 前置步骤

> ⚠️ **重要：使用前必须先安装 Chrome 扩展**
>
> 安装 [Cloud Document Converter](https://chromewebstore.google.com/detail/cloud-document-converter/ehkomhhcinhikfddnmklbloahaakploh)
>
> 安装后，在飞书文档页面点击扩展图标即可下载 Markdown + 图片

## 功能

- 清理 HTML 样式标签 (`<span style="...">`)
- 解码 HTML 实体编码 (`&#x...;` → 中文)
- 将黄色/橙色高亮转换为 Markdown 粗体
- 压缩多余空行
- 自动复制图片到目标目录
- 生成 Obsidian 格式的 YAML frontmatter

## 安装

```bash
git clone https://github.com/yangcyyang/feishutoobsdiain.git
cd feishutoobsdiain
```

## 使用

```bash
python3 feishu2obsidian.py <飞书导出文件夹路径> [选项]

选项:
  --area AREA        目标分区 (默认: 50_资源)
  --output OUTPUT    输出文件夹名称
  --vault VAULT      Obsidian 仓库路径
```

### 示例

```bash
python3 feishu2obsidian.py "/Users/cy/Downloads/《某白皮书》" --area 40_知识库
```

## 输出结构

```
目标目录/
├── {folder_name}.md    # 清洗后的 Markdown
└── images/             # 图片目录
    ├── image_1.png
    ├── image_2.png
    └── ...
```

## License

MIT
