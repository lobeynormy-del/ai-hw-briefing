# AI+HV 2035 自动化简报生成器

**学号**：3125009475  
**姓名**：吴建龙  
**选择路径**：路径2（生成 PNG 图片）  
**GitHub 仓库**：https://github.com/lobeynormy-del/ai-hw-briefing


## 项目简介
本程序读取论文 `paper.txt`（AI+HV 2035: Shaping the Next Decade），利用 DeepSeek API 提取核心信息（核心定义、三大抽象层级、技术时间轴），并生成一张双语信息图 `briefing.png`，用于快速汇报。


## 运行环境
- Python 3.10 / 3.11
- 依赖库：`requests`, `matplotlib`


## 安装依赖：
```bash
pip install requests matplotlib
```

## API Key 配置
本程序通过环境变量 DEEPSEEK_API_KEY 读取 DeepSeek API Key。

Windows CMD：set DEEPSEEK_API_KEY=sk-你的真实Key

Mac/Linux：export DEEPSEEK_API_KEY="sk-你的真实Key"


## 使用方法
将论文全文（或至少关键章节）保存为 paper.txt，与脚本放在同一目录。

运行脚本：python generate_briefing.py

等待 API 调用完成，生成 extracted_info.json 和 briefing.png


## Prompt 设计思路
角色设定：要求模型扮演“资深技术分析师”，只输出合法 JSON。

输出格式：强制要求包含 title_en/zh、core_vision.definition_en/zh、three_levels.*.keywords_en/zh、timeline.*.technologies_en/zh。

双语要求：明确要求模型同时输出英文原句和中文翻译，确保生成图片可中英文对照。

内容约束：禁止幻觉，信息缺失时返回 null；时间轴技术必须是论文具体名词（如 3D Integration），而非简单倍数。

分块与筛选：将论文切分为 1800 字符的块（重叠 300 字符），通过关键词打分选取前 3 个最相关的块发送给 API，有效控制 token 消耗（约 6000 输入字符，token 约 4000-7000）


## 遇到的问题与解决方案
中文字体显示方框：设置 plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei', ...]

PPT 生成后无法打开（内容损坏）：放弃 PPT，改用 matplotlib 生成 PNG 图片，彻底避免兼容性问题

卡片内文字超出边框：将中英文合并为一行（如 • 3D integration (3D集成)），增大卡片高度，调整 Y 坐标

Token 消耗过高：仅发送相关 Chunk（前 3 个高分块），限制总字符 6000，一次调用完成所有提取


## 输出文件说明
extracted_info.json：API 返回的双语结构化数据。

briefing.png：最终简报图片（分辨率 300 dpi），可直接用于汇报。


## 项目状态
已完成全部考核要求：文档加载、LLM 提取、JSON 输出、信息图生成。视觉呈现清晰，信息完整。
