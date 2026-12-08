<p align="right"><strong>中文</strong> | <a href="./README_EN.md">English</a></p>

# AI 小说转剧本工具

基于大语言模型的小说自动改编工具，支持将多章节小说文本转换为结构化影视剧本（YAML 格式），降低小说作者的剧本改编门槛。

## 核心功能

- 📝 **多章节解析**：自动识别章节边界，支持超长文本分块处理
- 🎭 **结构化输出**：严格遵循 YAML Schema，输出场景(Scene)、节拍(Beat)、对白/动作/心理/转场
- ✅ **Schema 校验**：内置 JSON Schema 校验，确保输出格式规范
- 🌐 **Web 界面**：可视化操作，粘贴小说 → 一键生成 → 在线预览/下载 YAML
- 📄 **设计文档**：完整的 Schema 设计 rationale，说明每个字段的设计原因

## 快速开始

```bash
# 1. 克隆仓库
git clone https://github.com/Edgarzwj/novel-to-script.git
cd novel-to-script
```

先看[剧本 Schema](schema/script_schema.yaml)和[演示说明](demo_script.md)。下面按原设计中的顶层 `web/app.py` 说明服务配置；当前仓库根目录的文件布局与设计示意不同。

```bash
# 2. 安装依赖
pip install -r requirements.txt

# 3. 配置 API Key（支持 Kimi/DeepSeek/通义千问等 OpenAI 兼容接口）
export KIMI_API_KEY="your-api-key"

# 4. 启动服务
python web/app.py

# 5. 浏览器打开 http://localhost:5000

```

## 技术栈

Python 3.10+
Flask
OpenAI SDK
PyYAML + JSONSchema
原生 HTML/JS

## 项目结构（设计示意）

```text
novel-to-script/
├── README.md
├── schema/
│   ├── script_schema.yaml
│   └── schema_design.md
├── src/
│   ├── __init__.py
│   ├── novel_parser.py
│   ├── script_generator.py
│   ├── yaml_validator.py
│   └── utils.py
├── web/
│   ├── app.py
│   ├── static/
│   │   └── style.css
│   └── templates/
│       └── index.html
├── prompts/
│   └── system_prompt_v1.txt
├── examples/
│   ├── input_novel.txt
│   └── output_script.yaml
├── requirements.txt
└── demo_script.md
```
