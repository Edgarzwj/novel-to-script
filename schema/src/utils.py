import yaml
import json


def script_to_yaml(script: dict) -> str:
    """将剧本对象转换为格式化的 YAML 字符串"""
    return yaml.dump(
        script, 
        allow_unicode=True, 
        sort_keys=False, 
        default_flow_style=False,
        indent=2,
        width=100
    )


def script_to_json(script: dict) -> str:
    """将剧本对象转换为 JSON 字符串"""
    return json.dumps(script, ensure_ascii=False, indent=2)


def save_script(script: dict, filepath: str, format: str = 'yaml'):
    """保存剧本到文件"""
    if format == 'yaml':
        content = script_to_yaml(script)
    else:
        content = script_to_json(script)
    
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)
    
    return filepath
