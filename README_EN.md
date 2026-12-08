<p align="right"><a href="./README.md">中文</a> | <strong>English</strong></p>

# AI Novel-to-Screenplay Tool

This project describes how to adapt a multi-chapter novel into a structured screenplay in YAML using a large language model. Authors can use the screenplay format to keep track of scenes, dialogue, and action as they adapt their prose for the screen.

## Designed workflow

- 📝 **Parse chapters.** Identify chapter boundaries and split long passages into manageable chunks.
- 🎭 **Structure the screenplay.** Organize each scene into beats for dialogue, action, thoughts, and transitions using the YAML schema.
- ✅ **Check the structure.** Validate the generated data against a JSON Schema.
- 🌐 **Work in a browser.** The proposed interface lets an author paste a novel, generate a screenplay, preview it, and download the YAML.
- 📄 **Understand the format.** The schema design notes explain the purpose of each field.

## Get started with the repository

The repository root contains `schema/`, `demo_script.md`, and `requirements.txt`. Start with the screenplay schema and demo to see how scenes and beats fit together. [Screenplay schema](schema/script_schema.yaml) · [Demo](demo_script.md)

```bash
git clone https://github.com/Edgarzwj/novel-to-script.git
cd novel-to-script
```

## Web service design

The design uses Python 3.10+, Flask, the OpenAI SDK, PyYAML, JSON Schema, and plain HTML and JavaScript. It targets OpenAI-compatible model APIs such as Kimi, DeepSeek, and Qwen.

The original service design assumes a root-level `web/app.py`, a model key supplied in `KIMI_API_KEY`, and a browser interface at `http://localhost:5000`. The checkout uses a different directory layout. The commands below document the intended service configuration and apply to an implementation arranged as shown in the design.

```bash
pip install -r requirements.txt
export KIMI_API_KEY="your-api-key"
python web/app.py
```

## Proposed project layout

This tree describes the paths used by the web service design.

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
