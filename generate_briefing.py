import os
import json
import time
import requests
import matplotlib.pyplot as plt
import matplotlib.patches as patches

# =========================================================
# AI+HW 2035 Auto Briefing Generator
# Final Version: Merged lines + Larger fonts
# =========================================================

# ================== 配置 ==================
API_KEY = os.getenv("DEEPSEEK_API_KEY")  # 推荐使用环境变量
PAPER_FILE = "paper.txt"

MODEL_NAME = "deepseek-chat"

CHUNK_SIZE = 1800
OVERLAP = 300
MAX_INPUT_CHARS = 6000

OUTPUT_JSON = "extracted_info.json"
OUTPUT_PNG = "briefing.png"

# ================== 安全检查 ==================
if not API_KEY:
    raise ValueError(
        "未检测到 API Key，请先设置环境变量：DEEPSEEK_API_KEY"
    )

# ================== 读取论文 ==================
with open(PAPER_FILE, "r", encoding="utf-8") as f:
    full_text = f.read()
print(f"\n论文总长度: {len(full_text)} 字符")

# =========================================================
# 模块1：Chunking
# =========================================================
def chunk_text(text, chunk_size=CHUNK_SIZE, overlap=OVERLAP):
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end]
        chunks.append(chunk)
        start += chunk_size - overlap
    return chunks

chunks = chunk_text(full_text)
print(f"已切分 Chunk 数量: {len(chunks)}")

# =========================================================
# 模块2：筛选最相关 Chunk
# =========================================================
KEYWORDS = [
    "intelligence per joule",
    "1000x",
    "hardware",
    "algorithm",
    "application",
    "3d integration",
    "photonics",
    "neuromorphic",
    "near-term",
    "far-term",
    "2-5 years",
    "6-10 years",
]

def score_chunk(chunk):
    score = 0
    lower = chunk.lower()
    for kw in KEYWORDS:
        if kw.lower() in lower:
            score += 1
    return score

ranked_chunks = sorted(chunks, key=score_chunk, reverse=True)
selected_chunks = ranked_chunks[:3]
combined_text = "\n\n---\n\n".join(selected_chunks)
combined_text = combined_text[:MAX_INPUT_CHARS]
print(f"最终发送长度: {len(combined_text)} 字符")

# =========================================================
# 模块3：LLM API 调用
# =========================================================
def call_llm(prompt, retry=3):
    url = "https://api.deepseek.com/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    data = {
        "model": MODEL_NAME,
        "messages": [
            {
                "role": "system",
                "content": (
                    "You are a senior technology analyst.\n"
                    "Only output valid JSON.\n"
                    "Do not include markdown.\n"
                    "Do not explain anything.\n"
                    "If information is missing, return null.\n"
                )
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        "temperature": 0.1,
        "response_format": {"type": "json_object"}
    }
    for attempt in range(retry):
        try:
            response = requests.post(url, headers=headers, json=data, timeout=60)
            response.raise_for_status()
            result = response.json()
            usage = result.get("usage", {})
            print(
                f"Token 使用: "
                f"{usage.get('prompt_tokens',0)} + "
                f"{usage.get('completion_tokens',0)}"
            )
            content = result["choices"][0]["message"]["content"]
            return json.loads(content)
        except Exception as e:
            print(f"\n第 {attempt+1} 次失败: {e}")
            if attempt < retry - 1:
                print("正在重试...\n")
                time.sleep(2)
            else:
                raise e

# =========================================================
# Prompt（确保返回 definition_zh）
# =========================================================
prompt = f"""
Extract structured technical insights from the paper.

Requirements:
1. Only output valid JSON.
2. No markdown.
3. No explanations.
4. Use concise technical phrases.
5. If information is missing, return null.
6. Do NOT hallucinate unsupported claims.

Required JSON structure:

{{
    "title_en": "",
    "title_zh": "",

    "core_vision": {{
        "definition_en": "",
        "definition_zh": "",
        "goal": "1000x Intelligence per Joule"
    }},

    "three_levels": {{
        "Hardware": {{
            "keywords_en": [],
            "keywords_zh": []
        }},
        "Algorithm": {{
            "keywords_en": [],
            "keywords_zh": []
        }},
        "Application": {{
            "keywords_en": [],
            "keywords_zh": []
        }}
    }},

    "timeline": {{
        "near_term": {{
            "years": "2-5 years",
            "technologies_en": [],
            "technologies_zh": []
        }},
        "far_term": {{
            "years": "6-10 years",
            "technologies_en": [],
            "technologies_zh": []
        }}
    }}
}}

Paper Content:
{combined_text}
"""

print("\n正在调用 DeepSeek API...\n")
data = call_llm(prompt)

# =========================================================
# 保存 JSON
# =========================================================
with open(OUTPUT_JSON, "w", encoding="utf-8") as f:
    json.dump(data, f, indent=2, ensure_ascii=False)
print("JSON 已保存")

# =========================================================
# 模块4：信息图生成（合并行 + 增大字体）
# =========================================================
plt.rcParams['font.sans-serif'] = [
    'Microsoft YaHei',
    'SimHei',
    'DejaVu Sans'
]
plt.rcParams['axes.unicode_minus'] = False

# 颜色
BG = "#F4F6F9"
DARK = "#183153"
BLUE = "#2F5D8C"
GREEN = "#2E8B57"
ORANGE = "#D17A22"
GRAY = "#666666"
WHITE = "#FFFFFF"

# 创建画布
fig = plt.figure(figsize=(18, 11), facecolor=BG)
ax = fig.add_axes([0,0,1,1])
ax.set_xlim(0, 18)
ax.set_ylim(0, 11)
ax.axis("off")

# 标题
ax.text(9, 10.4, data["title_en"], fontsize=30, fontweight="bold", ha="center", color=DARK)
ax.text(9, 9.95, data["title_zh"], fontsize=20, ha="center", color=BLUE)

# 核心愿景框
vision_box = patches.FancyBboxPatch(
    (2.2, 8.6), 13.6, 0.9,
    boxstyle="round,pad=0.03",
    linewidth=1.5, edgecolor=BLUE, facecolor=WHITE
)
ax.add_patch(vision_box)
ax.text(9, 9.1, data["core_vision"]["goal"], fontsize=22, fontweight="bold", ha="center", color=DARK)

# 合并核心定义行：英文（中文）
def_text = f"{data['core_vision']['definition_en']}（{data['core_vision'].get('definition_zh', '')}）"
ax.text(9, 8.7, def_text, fontsize=14, ha="center", color=GRAY)

# 三层结构卡片（高度适当降低，因为每项只占一行）
levels = ["Hardware", "Algorithm", "Application"]
positions = [3.2, 9, 14.8]
titles_zh = {"Hardware": "硬件层", "Algorithm": "算法层", "Application": "应用层"}

# 卡片高度从3.6降到2.8（因为5项单行，每项0.45，总高~2.25+标题0.6）
card_height = 2.8
card_y_start = 5.0   # 原4.5上调0.5，避免与核心愿景框重叠
title_rect_y = card_y_start + card_height - 0.6  # 标题栏位于卡片顶部
title_text_y = title_rect_y + 0.3
keywords_start_y = title_rect_y - 0.4

for i, level in enumerate(levels):
    x = positions[i]
    # 卡片背景
    card = patches.FancyBboxPatch(
        (x-2.3, card_y_start), 4.6, card_height,
        boxstyle="round,pad=0.04",
        linewidth=1.5, edgecolor=BLUE, facecolor=WHITE
    )
    ax.add_patch(card)
    # 标题栏
    ax.add_patch(patches.Rectangle((x-2.3, title_rect_y), 4.6, 0.6, facecolor=DARK))
    # 标题文字
    ax.text(x, title_text_y, f"{level}\n{titles_zh[level]}", fontsize=14, fontweight="bold",
            ha="center", va="center", color="white")

    keywords_en = data["three_levels"][level]["keywords_en"]
    keywords_zh = data["three_levels"][level]["keywords_zh"]
    y = keywords_start_y
    for en, zh in zip(keywords_en[:5], keywords_zh[:5]):
        merged = f"• {en} ({zh})"
        ax.text(x, y, merged, fontsize=11, ha="center", color=DARK)
        y -= 0.45

# 时间轴标题
ax.text(9, 4.1, "Technology Roadmap", fontsize=24, fontweight="bold", ha="center", color=DARK)
ax.text(9, 3.75, "技术趋势路线图", fontsize=15, ha="center", color=BLUE)

# 时间轴主体
ax.plot([2, 16], [2.7, 2.7], linewidth=2, color="#B0B0B0")
ax.plot(2, 2.7, "o", color=DARK, markersize=10)
ax.text(2, 2.35, "Now", fontsize=9, ha="center", color=GRAY)

# 近期
near_x = 6
ax.plot(near_x, 2.7, "o", color=GREEN, markersize=12)
ax.text(near_x, 3.2, "Near-term\n(2-5 years)", fontsize=12, fontweight="bold", ha="center", color=GREEN)
near_en = data["timeline"]["near_term"]["technologies_en"]
near_zh = data["timeline"]["near_term"]["technologies_zh"]
y = 2.15
for en, zh in zip(near_en[:4], near_zh[:4]):
    merged = f"• {en} ({zh})"
    ax.text(near_x, y, merged, fontsize=10, ha="center", color=DARK)
    y -= 0.4

# 远期
far_x = 13
ax.plot(far_x, 2.7, "o", color=ORANGE, markersize=12)
ax.text(far_x, 3.2, "Far-term\n(6-10 years)", fontsize=12, fontweight="bold", ha="center", color=ORANGE)
far_en = data["timeline"]["far_term"]["technologies_en"]
far_zh = data["timeline"]["far_term"]["technologies_zh"]
y = 2.15
for en, zh in zip(far_en[:4], far_zh[:4]):
    merged = f"• {en} ({zh})"
    ax.text(far_x, y, merged, fontsize=10, ha="center", color=DARK)
    y -= 0.4

# 箭头
ax.annotate('', xy=(16, 2.7), xytext=(14.2, 2.7),
            arrowprops=dict(arrowstyle='->', color="#A0A0A0", lw=2))

# 页脚
ax.text(9, 0.5, "AI+HW 2035 Auto Briefing Generator | Powered by DeepSeek",
        fontsize=10, ha="center", color="#999999")

# 导出
plt.savefig(OUTPUT_PNG, dpi=300, bbox_inches="tight", facecolor=BG)
print(f"\n✅ 信息图已生成: {OUTPUT_PNG}")
print("\n🎉 全流程完成！")