import re
from typing import List, Tuple


class NovelParser:
    """小说解析器：识别章节边界，智能分块"""
    
    # 常见章节标题模式
    CHAPTER_PATTERNS = [
        r'第[一二三四五六七八九十百零\d]+章[：:\s]+',  # 第一章 / 第1章：
        r'Chapter\s*\d+[\s:：]+',                       # Chapter 1:
        r'^\d+[\s、.．]\s*',                             # 1.  或 1、
        r'^[【\[]第[一二三四五六七八九十\d]+章[】\]]',    # 【第一章】
    ]
    
    def __init__(self, max_chunk_size: int = 6000):
        self.max_chunk_size = max_chunk_size
    
    def extract_chapters(self, text: str) -> List[Tuple[int, str, str]]:
        """
        提取章节列表
        返回: [(chapter_num, chapter_title, chapter_content), ...]
        """
        # 先尝试用正则切分
        pattern = '|'.join(f'({p})' for p in self.CHAPTER_PATTERNS)
        matches = list(re.finditer(pattern, text, re.MULTILINE | re.IGNORECASE))
        
        chapters = []
        if not matches:
            # 未识别到章节，将整个文本作为第1章
            chapters.append((1, "全文", text.strip()))
            return chapters
        
        # 处理章节前的前言/楔子
        if matches[0].start() > 0:
            prologue = text[:matches[0].start()].strip()
            if len(prologue) > 100:
                chapters.append((0, "前言/楔子", prologue))
        
        # 切分各章节
        for i, match in enumerate(matches):
            title = match.group(0).strip()
            start = match.end()
            end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
            content = text[start:end].strip()
            
            # 提取章节序号
            num_match = re.search(r'\d+', title)
            num = int(num_match.group()) if num_match else i + 1
            
            chapters.append((num, title, content))
        
        return chapters
    
    def chunk_text(self, text: str) -> List[str]:
        """
        将长文本按 max_chunk_size 分块，优先在段落边界切分
        """
        if len(text) <= self.max_chunk_size:
            return [text]
        
        chunks = []
        current = ""
        paragraphs = text.split('\n')
        
        for p in paragraphs:
            p = p.strip()
            if not p:
                continue
            
            # 如果单个段落就超过限制，强制截断
            if len(p) > self.max_chunk_size:
                if current:
                    chunks.append(current.strip())
                    current = ""
                # 按句子切分长段落
                sentences = re.split(r'([。！？.!?])', p)
                temp = ""
                for s in sentences:
                    if len(temp) + len(s) < self.max_chunk_size:
                        temp += s
                    else:
                        if temp:
                            chunks.append(temp.strip())
                        temp = s
                if temp:
                    current = temp + '\n\n'
                continue
            
            if len(current) + len(p) + 2 < self.max_chunk_size:
                current += p + '\n\n'
            else:
                if current:
                    chunks.append(current.strip())
                current = p + '\n\n'
        
        if current.strip():
            chunks.append(current.strip())
        
        return chunks
    
    def parse(self, text: str) -> List[dict]:
        """
        完整解析流程：先分章节，再对每个章节分块
        返回: [{chapter_num, chapter_title, chunks: [...]}, ...]
        """
        chapters = self.extract_chapters(text)
        result = []
        
        for num, title, content in chapters:
            chunks = self.chunk_text(content)
            result.append({
                "chapter_num": num,
                "chapter_title": title,
                "chunks": chunks,
                "total_length": len(content)
            })
        
        return result
