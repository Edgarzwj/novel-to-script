import os
import sys

# 添加 src 到路径
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from flask import Flask, render_template, request, jsonify, send_file
from src.novel_parser import NovelParser
from src.script_generator import ScriptGenerator
from src.yaml_validator import validate_script
from src.utils import script_to_yaml, save_script
import tempfile

app = Flask(__name__, template_folder='templates', static_folder='static')

# 配置
API_KEY = os.getenv("KIMI_API_KEY", "")
BASE_URL = os.getenv("KIMI_BASE_URL", "https://api.moonshot.cn/v1")
MODEL = os.getenv("KIMI_MODEL", "kimi-latest")

generator = None
if API_KEY:
    generator = ScriptGenerator(API_KEY, base_url=BASE_URL, model=MODEL)


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/api/convert', methods=['POST'])
def convert():
    if not generator:
        return jsonify({"error": "API Key 未配置，请设置 KIMI_API_KEY 环境变量"}), 500
    
    data = request.get_json()
    if not data:
        return jsonify({"error": "请求体为空"}), 400
    
    novel_text = data.get('novel', '').strip()
    if not novel_text:
        return jsonify({"error": "小说文本不能为空"}), 400
    
    if len(novel_text) < 100:
        return jsonify({"error": "小说文本太短，至少 100 字"}), 400
    
    try:
        # 1. 解析小说
        parser = NovelParser(max_chunk_size=6000)
        parsed = parser.parse(novel_text)
        
        total_chars = sum(ch['total_length'] for ch in parsed)
        total_chunks = sum(len(ch['chunks']) for ch in parsed)
        
        # 2. 生成剧本
        script = generator.generate(parsed)
        
        # 3. 校验
        is_valid, errors = validate_script(script)
        
        # 4. 生成 YAML
        yaml_str = script_to_yaml(script)
        
        return jsonify({
            "success": True,
            "meta": {
                "total_chars": total_chars,
                "total_chunks": total_chunks,
                "chapters": len(parsed),
                "scenes": script.get('total_scenes', 0)
            },
            "script": script,
            "yaml": yaml_str,
            "valid": is_valid,
            "errors": errors
        })
        
    except Exception as e:
        import traceback
        return jsonify({
            "error": str(e),
            "traceback": traceback.format_exc()
        }), 500


@app.route('/api/download', methods=['POST'])
def download():
    """下载 YAML 文件"""
    data = request.get_json()
    script = data.get('script')
    
    if not script:
        return jsonify({"error": "无剧本数据"}), 400
    
    yaml_str = script_to_yaml(script)
    
    # 创建临时文件
    fd, path = tempfile.mkstemp(suffix='.yaml', prefix='script_')
    with os.fdopen(fd, 'w', encoding='utf-8') as f:
        f.write(yaml_str)
    
    return send_file(path, as_attachment=True, download_name=f"{script.get('title', 'script')}.yaml")


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
