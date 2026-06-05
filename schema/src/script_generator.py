import os
import yaml
import re
from typing import List, Dict, Optional, Tuple
from openai import OpenAI


class ScriptGenerator:
    def __init__(self, api_key: str, base_url: str = "https://api.moonshot.cn/v1", model: str = "kimi-latest"):
        self.client = OpenAI(api_key=api_key, base_url=base_url)
        self.model = model
        
        prompt_path = os.path.join(
            os.path.dirname(__file__), 
            '..', 
            'prompts', 
            'system_prompt_v1.txt'
        )
        with open(prompt_path, 'r', encoding='utf-8') as f:
            self.system_prompt = f.read()
    
    def generate_chunk(self, chunk_text: str, chapter_num: int, chunk_index: int, total_chunks: int, context: str = "") -> Optional[Dict]:
        """处理单个文本块"""
        
        prefix = f"【第{chapter_num}章，第{chunk_index+1}/{total_chunks}部分】\n"
        if context:
            prefix += f"【前文摘要】{context}\n\n"
        
        user_msg = prefix + "请改编以下小说文本：\n\n" + chunk_text
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": self.system_prompt},
                    {"role": "user", "content": user_msg}
                ],
                temperature=0.5,
                max_tokens=8000
            )
            
            content = response.choices[0].message.content
            return self._extract_yaml(content)
        except Exception as e:
            print(f"API 调用失败: {e}")
            return None
    
    def _extract_yaml(self, text: str) -> Optional[Dict]:
        """从 LLM 输出中提取并解析 YAML"""
        # 尝试提取 ```yaml ... ``` 代码块
        yaml_match = re.search(r'```yaml\s*(.*?)\s*```', text, re.DOTALL)
        if yaml_match:
            yaml_text = yaml_match.group(1)
        else:
            # 尝试提取 ``` ... ```
            yaml_match = re.search(r'```\s*(.*?)\s*```', text, re.DOTALL)
            if yaml_match:
                yaml_text = yaml_match.group(1)
            else:
                yaml_text = text.strip()
        
        # 清理可能的尾部注释或说明
        yaml_text = re.split(r'\n\s*#?\s*待续', yaml_text)[0]
        
        try:
            return yaml.safe_load(yaml_text)
        except yaml.YAMLError as e:
            print(f"YAML 解析失败: {e}")
            # 尝试修复常见 YAML 错误
            return self._fix_and_parse(yaml_text)
    
    def _fix_and_parse(self, text: str) -> Optional[Dict]:
        """尝试修复常见 YAML 格式错误后重新解析"""
        # 修复未闭合的引号
        lines = text.split('\n')
        fixed_lines = []
        for line in lines:
            # 简单修复：如果行内有奇数个引号，尝试补全
            if line.count('"') % 2 == 1 and not line.strip().endswith('"'):
                line += '"'
            fixed_lines.append(line)
        
        try:
            return yaml.safe_load('\n'.join(fixed_lines))
        except Exception:
            return None
    
    def generate(self, parsed_novel: List[dict]) -> Dict:
        """
        完整生成剧本
        parsed_novel: NovelParser.parse() 的输出
        """
        all_scenes = []
        all_characters = []
        title = ""
        author = ""
        genre = ""
        
        for chapter in parsed_novel:
            chapter_num = chapter["chapter_num"]
            chunks = chapter["chunks"]
            chapter_scenes = []
            
            context = ""
            
            for i, chunk in enumerate(chunks):
                print(f"  处理第{chapter_num}章，块 {i+1}/{len(chunks)}...")
                
                result = self.generate_chunk(
                    chunk, chapter_num, i, len(chunks), context
                )
                
                if not result:
                    continue
                
                # 提取元数据（仅第一章）
                if chapter_num == 1 and i == 0:
                    title = result.get('title', '未命名剧本')
                    author = result.get('author', '未知作者')
                    genre = result.get('genre', '未知类型')
                
                # 合并角色（去重）
                chars = result.get('characters', [])
                existing_names = {c['name'] for c in all_characters}
                for c in chars:
                    if c['name'] not in existing_names:
                        all_characters.append(c)
                        existing_names.add(c['name'])
                
                # 提取场景
                scenes = result.get('scenes', [])
                for j, scene in enumerate(scenes):
                    # 重新编号确保全局唯一
                    scene['scene_id'] = f"S{chapter_num:02d}E{j+1:02d}"
                    chapter_scenes.append(scene)
                    
                    # 更新上下文（取 plot_summary 作为摘要）
                    if 'plot_summary' in scene:
                        context = f"上一场：{scene['plot_summary']}"
                
                all_scenes.extend(chapter_scenes)
        
        # 重新全局编号场景
        for i, scene in enumerate(all_scenes):
            chapter_hint = scene['scene_id'][1:3]
            scene['scene_id'] = f"S{chapter_hint}E{i+1:02d}"
        
        return {
            "title": title,
            "author": author,
            "genre": genre,
            "total_scenes": len(all_scenes),
            "characters": all_characters,
            "scenes": all_scenes
        }
