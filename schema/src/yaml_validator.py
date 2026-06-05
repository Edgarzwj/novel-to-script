import os
import yaml
import jsonschema
from typing import Tuple, List


def validate_script(script: dict) -> Tuple[bool, List[str]]:
    """
    校验剧本是否符合 Schema
    返回: (是否通过, 错误列表)
    """
    schema_path = os.path.join(
        os.path.dirname(__file__), 
        '..', 
        'schema', 
        'script_schema.yaml'
    )
    
    with open(schema_path, 'r', encoding='utf-8') as f:
        schema = yaml.safe_load(f)
    
    validator = jsonschema.Draft7Validator(schema)
    errors = sorted(validator.iter_errors(script), key=lambda e: e.path)
    
    if not errors:
        return True, []
    
    error_msgs = []
    for error in errors:
        path = '/'.join(str(p) for p in error.path) if error.path else 'root'
        error_msgs.append(f"[{path}] {error.message}")
    
    return False, error_msgs
