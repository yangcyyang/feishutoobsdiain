#!/usr/bin/env python3
"""
feishu2obsidian.py — 飞书文档导出 → Obsidian 清洗工具
=====================================================

用法：
    python3 feishu2obsidian.py <飞书导出文件夹>
    python3 feishu2obsidian.py <飞书导出文件夹> --output <目标文件夹>
    python3 feishu2obsidian.py <飞书导出文件夹> --vault <Vault根目录> --area 30_研究

示例：
    python3 feishu2obsidian.py ~/Documents/《GEO白皮书》
    python3 feishu2obsidian.py ~/Documents/《GEO白皮书》 --area 30_研究

处理内容：
    ✅ 解码 HTML 实体（&#x47; → G，&#x8FD9; → 这 等乱码）
    ✅ 剥离 <span> 等 HTML 标签，保留文字
    ✅ 图片复制到输出目录，路径自动修正
    ✅ 清理多余空行
    ✅ 添加 Obsidian frontmatter
"""

import re
import html
import sys
import shutil
import argparse
from pathlib import Path
from datetime import datetime


# ── 默认 Vault 路径（可通过 --vault 参数覆盖）──────────────────────────────
DEFAULT_VAULT = Path("/Users/cy/Documents/03 life/AI design/OrbitOS-CN")
DEFAULT_AREA  = "50_资源"  # 默认输出到 50_资源，可用 --area 指定


# ══════════════════════════════════════════════════════════════════════════════
# 核心清洗函数
# ══════════════════════════════════════════════════════════════════════════════

def clean_content(content: str, img_old_prefix: str) -> str:
    """对 Markdown 文本进行全量清洗，返回干净的文本。"""

    # 1. 解码所有 HTML 实体
    #    &#x47; → G   &#x8FD9; → 这   &amp; → &   &lt; → <   等
    content = html.unescape(content)

    # 2. 剥离 <span> 标签，保留内部文字（支持多行）
    content = re.sub(r'<span[^>]*>(.*?)</span>', r'\1', content, flags=re.DOTALL)

    # 3. 处理其他常见 HTML 标签
    content = re.sub(r'<br\s*/?>', '\n', content, flags=re.IGNORECASE)
    content = re.sub(r'</?(?:div|p|section)[^>]*>', '\n', content, flags=re.IGNORECASE)
    content = re.sub(r'<[^>]+>', '', content)  # 清除其余所有标签

    # 4. 修正图片路径
    #    原路径: images/《文件夹名》-filename.png  →  images/filename.png
    if img_old_prefix:
        content = content.replace(img_old_prefix, 'images/')

    # 5. 收尾：清理多余空行（4 个以上 → 2 个）
    content = re.sub(r'\n{4,}', '\n\n\n', content)

    # 6. 去除每行行尾空格
    lines = [line.rstrip() for line in content.split('\n')]
    content = '\n'.join(lines)

    # 7. 确保文件末尾以单个换行结束
    content = content.rstrip('\n') + '\n'

    return content


def build_frontmatter(title: str, source_path: str, area: str, tags: list[str]) -> str:
    """生成 Obsidian frontmatter 块。"""
    today = datetime.now().strftime('%Y-%m-%d')
    tag_str = ', '.join(f'"{t}"' for t in tags)
    return f"""---
title: "{title}"
area: {area}
tags: [{tag_str}]
created: {today}
source: "飞书导出 / {source_path}"
status: reference
---
"""


# ══════════════════════════════════════════════════════════════════════════════
# 主流程
# ══════════════════════════════════════════════════════════════════════════════

def process(src_folder: Path, output_root: Path, area: str) -> None:
    print(f"\n{'─'*55}")
    print(f"📂 来源：{src_folder}")
    print(f"📁 目标：{output_root}")
    print(f"{'─'*55}")

    # ── 1. 找到主 MD 文件 ──────────────────────────────────────────────────
    md_files = sorted(src_folder.glob('*.md'), key=lambda f: f.stat().st_size, reverse=True)
    if not md_files:
        print("❌ 未找到任何 .md 文件，退出。")
        sys.exit(1)

    main_md = md_files[0]
    if len(md_files) > 1:
        print(f"📄 找到 {len(md_files)} 个 MD 文件，使用最大的：{main_md.name}")
    else:
        print(f"📄 MD 文件：{main_md.name}")

    # ── 2. 确定输出文件夹名（清洗掉书名号等特殊字符）──────────────────────
    raw_name   = src_folder.name                                   # 《GEO白皮书：AI...》
    clean_name = re.sub(r'[《》【】\[\]<>:：\*\?\"\'|\\\/]', '', raw_name).strip()
    clean_name = re.sub(r'\s+', ' ', clean_name)                   # 合并多余空格

    output_dir = output_root / clean_name
    output_dir.mkdir(parents=True, exist_ok=True)
    print(f"📁 输出目录：{output_dir}")

    # ── 3. 处理图片 ────────────────────────────────────────────────────────
    images_src = src_folder / 'images'
    img_old_prefix = ''

    if images_src.exists():
        images_dst = output_dir / 'images'
        images_dst.mkdir(exist_ok=True)

        # 图片原始前缀格式：images/《文件夹名》-filename.png
        # 由 MD 文件名推断（通常与文件夹同名）
        img_old_prefix = f"images/{main_md.stem}-"

        copied = 0
        for img in images_src.iterdir():
            if img.is_file():
                # 清洗图片文件名：去掉文件名中的文档名前缀
                new_name = img.name
                prefix_to_strip = f"{main_md.stem}-"
                if new_name.startswith(prefix_to_strip):
                    new_name = new_name[len(prefix_to_strip):]

                shutil.copy2(img, images_dst / new_name)
                copied += 1

        print(f"🖼️  复制图片：{copied} 张 → {images_dst}")
    else:
        print("ℹ️  未找到 images 文件夹，跳过图片处理")

    # ── 4. 读取 & 清洗 MD ──────────────────────────────────────────────────
    print("🔤 清洗 Markdown 文本...")
    with open(main_md, 'r', encoding='utf-8') as f:
        raw = f.read()

    original_lines = raw.count('\n')
    cleaned = clean_content(raw, img_old_prefix)
    final_lines = cleaned.count('\n')
    print(f"   行数：{original_lines} → {final_lines}（减少 {original_lines - final_lines} 行）")

    # ── 5. 检查 & 添加 frontmatter ─────────────────────────────────────────
    if not cleaned.lstrip().startswith('---'):
        fm = build_frontmatter(
            title=clean_name,
            source_path=str(src_folder),
            area=area,
            tags=['飞书导入', '参考资料']
        )
        cleaned = fm + cleaned
        print("📋 已添加 Obsidian frontmatter")
    else:
        print("📋 文件已有 frontmatter，保留原有")

    # ── 6. 验证清洗结果 ────────────────────────────────────────────────────
    remaining_spans    = len(re.findall(r'<span', cleaned))
    remaining_entities = len(re.findall(r'&#x[0-9a-fA-F]+;', cleaned))
    image_refs         = len(re.findall(r'!\[.*?\]\(images/', cleaned))

    print(f"\n{'─'*40}")
    print(f"✅ 残留 <span> 标签  ：{remaining_spans}")
    print(f"✅ 残留 HTML 实体    ：{remaining_entities}")
    print(f"✅ 有效图片引用数    ：{image_refs}")

    if remaining_spans > 0 or remaining_entities > 0:
        print("⚠️  仍有少量 HTML 残留，可能是嵌套结构，建议人工检查")

    # ── 7. 写出文件 ────────────────────────────────────────────────────────
    output_md = output_dir / f"{clean_name}.md"
    with open(output_md, 'w', encoding='utf-8') as f:
        f.write(cleaned)

    size_kb = output_md.stat().st_size / 1024
    print(f"\n🎉 完成！")
    print(f"   输出文件：{output_md}")
    print(f"   文件大小：{size_kb:.1f} KB")
    print(f"{'─'*55}\n")


# ══════════════════════════════════════════════════════════════════════════════
# 命令行入口
# ══════════════════════════════════════════════════════════════════════════════

def main():
    parser = argparse.ArgumentParser(
        description='飞书文档导出 → Obsidian Markdown 清洗工具',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例：
  python3 feishu2obsidian.py ~/Documents/《GEO白皮书》
  python3 feishu2obsidian.py ~/Documents/《GEO白皮书》 --area 30_研究
  python3 feishu2obsidian.py ~/Documents/《GEO白皮书》 --output ~/Desktop/output
        """
    )
    parser.add_argument('src',
                        help='飞书导出的文件夹路径（包含 .md 文件和 images 子文件夹）')
    parser.add_argument('--vault',
                        default=str(DEFAULT_VAULT),
                        help=f'Obsidian Vault 根目录（默认：{DEFAULT_VAULT}）')
    parser.add_argument('--area',
                        default=DEFAULT_AREA,
                        help=f'在 Vault 中输出到哪个分区（默认：{DEFAULT_AREA}）')
    parser.add_argument('--output',
                        default=None,
                        help='直接指定输出文件夹（优先级高于 --vault + --area）')

    args = parser.parse_args()

    src_folder = Path(args.src).expanduser().resolve()
    if not src_folder.exists():
        print(f"❌ 路径不存在：{src_folder}")
        sys.exit(1)
    if not src_folder.is_dir():
        print(f"❌ 路径不是文件夹：{src_folder}")
        sys.exit(1)

    if args.output:
        output_root = Path(args.output).expanduser().resolve()
    else:
        vault = Path(args.vault).expanduser().resolve()
        output_root = vault / args.area

    process(src_folder, output_root, args.area)


if __name__ == '__main__':
    main()
