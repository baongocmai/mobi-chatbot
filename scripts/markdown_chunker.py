"""
Markdown Chunker optimized for BM25 keyword search
Extracts title/subtitle from heading structure for better search precision
"""

import re
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass
from pathlib import Path


@dataclass
class ChunkMetadata:
    """Metadata for each chunk"""
    chunk_id: str
    title: str  # Level 1 or 2 heading (##, ###)
    sub_title: str  # Level 3+ heading or empty
    title_exact: str  # For exact match filtering
    sub_title_exact: str  # For exact match filtering
    chunk_type: str  # "heading", "table", "text"
    raw_content: str
    token_count: int
    file_name: str
    chunk_index: int


class MarkdownChunker:
    """
    Chunk markdown files while preserving heading structure
    Optimized for BM25 search with title/subtitle extraction
    """
    
    def __init__(
        self, 
        max_tokens: int = 450,
        overlap_tokens: int = 50,
        split_table_mode: str = "auto"
    ):
        """
        Args:
            max_tokens: Maximum tokens per chunk
            overlap_tokens: Overlap between chunks
            split_table_mode: "auto", "row", "group", "token"
        """
        self.max_tokens = max_tokens
        self.overlap_tokens = overlap_tokens
        self.split_table_mode = split_table_mode
        
    def estimate_tokens(self, text: str) -> int:
        """Estimate tokens (rough approximation: 1 token ≈ 4 chars for Vietnamese)"""
        return len(text) // 4
    
    def extract_headings(self, line: str) -> Optional[Tuple[int, str]]:
        """
        Extract heading level and text
        Returns: (level, heading_text) or None
        """
        match = re.match(r'^(#{1,6})\s+(.+)', line.strip())
        if match:
            level = len(match.group(1))
            heading_text = match.group(2).strip()
            return (level, heading_text)
        return None
    
    def is_table(self, lines: List[str]) -> bool:
        """Check if lines contain a markdown table"""
        for line in lines:
            if '|' in line and line.strip().startswith('|'):
                return True
        return False
    
    def split_table(self, table_lines: List[str]) -> List[str]:
        """
        Split table into smaller chunks based on split_table_mode
        """
        if self.split_table_mode == "auto":
            # Automatically determine split strategy based on table size
            total_tokens = self.estimate_tokens('\n'.join(table_lines))
            if total_tokens <= self.max_tokens:
                return ['\n'.join(table_lines)]
            else:
                return self._split_table_by_rows(table_lines)
        
        elif self.split_table_mode == "row":
            return self._split_table_by_rows(table_lines)
        
        elif self.split_table_mode == "group":
            return self._split_table_by_groups(table_lines)
        
        else:  # token
            return self._split_table_by_tokens(table_lines)
    
    def _split_table_by_rows(self, table_lines: List[str]) -> List[str]:
        """Split table by rows, keeping header"""
        if len(table_lines) < 3:
            return ['\n'.join(table_lines)]
        
        header = table_lines[0]
        separator = table_lines[1] if len(table_lines) > 1 else ""
        data_rows = table_lines[2:]
        
        chunks = []
        current_chunk = [header, separator]
        current_tokens = self.estimate_tokens(header + separator)
        
        for row in data_rows:
            row_tokens = self.estimate_tokens(row)
            if current_tokens + row_tokens <= self.max_tokens:
                current_chunk.append(row)
                current_tokens += row_tokens
            else:
                if len(current_chunk) > 2:  # Has data rows
                    chunks.append('\n'.join(current_chunk))
                current_chunk = [header, separator, row]
                current_tokens = self.estimate_tokens(header + separator + row)
        
        if len(current_chunk) > 2:
            chunks.append('\n'.join(current_chunk))
        
        return chunks if chunks else ['\n'.join(table_lines)]
    
    def _split_table_by_groups(self, table_lines: List[str], group_size: int = 5) -> List[str]:
        """Split table into groups of rows"""
        if len(table_lines) < 3:
            return ['\n'.join(table_lines)]
        
        header = table_lines[0]
        separator = table_lines[1] if len(table_lines) > 1 else ""
        data_rows = table_lines[2:]
        
        chunks = []
        for i in range(0, len(data_rows), group_size):
            group = data_rows[i:i + group_size]
            chunk_lines = [header, separator] + group
            chunks.append('\n'.join(chunk_lines))
        
        return chunks if chunks else ['\n'.join(table_lines)]
    
    def _split_table_by_tokens(self, table_lines: List[str]) -> List[str]:
        """Split table by token count"""
        return self._split_table_by_rows(table_lines)  # Same as row-based
    
    def chunk_by_structure(
        self, 
        content: str, 
        file_name: str
    ) -> List[ChunkMetadata]:
        """
        Chunk markdown by structure, preserving headings
        
        Returns:
            List of ChunkMetadata with title/subtitle extracted
        """
        lines = content.split('\n')
        chunks = []
        
        current_level1 = ""  # ## heading
        current_level2 = ""  # ### heading
        current_lines = []
        current_type = "text"
        chunk_index = 0
        
        def finalize_chunk():
            nonlocal chunk_index, current_lines, current_level1, current_level2, current_type
            
            if not current_lines:
                return
            
            text = '\n'.join(current_lines).strip()
            if not text:
                return
            
            # Determine title and sub_title
            title = current_level1 if current_level1 else "Untitled"
            sub_title = current_level2 if current_level2 else ""
            
            # Split if too large
            token_count = self.estimate_tokens(text)
            
            if token_count <= self.max_tokens:
                # Single chunk
                chunks.append(ChunkMetadata(
                    chunk_id=f"{file_name}_{chunk_index}",
                    title=title,
                    sub_title=sub_title,
                    title_exact=title,
                    sub_title_exact=sub_title,
                    chunk_type=current_type,
                    raw_content=text,
                    token_count=token_count,
                    file_name=file_name,
                    chunk_index=chunk_index
                ))
                chunk_index += 1
            else:
                # Split large chunk recursively
                sub_chunks = self._split_large_chunk(text)
                for sub_text in sub_chunks:
                    chunks.append(ChunkMetadata(
                        chunk_id=f"{file_name}_{chunk_index}",
                        title=title,
                        sub_title=sub_title,
                        title_exact=title,
                        sub_title_exact=sub_title,
                        chunk_type=current_type,
                        raw_content=sub_text,
                        token_count=self.estimate_tokens(sub_text),
                        file_name=file_name,
                        chunk_index=chunk_index
                    ))
                    chunk_index += 1
            
            current_lines = []
        
        i = 0
        while i < len(lines):
            line = lines[i]
            heading = self.extract_headings(line)
            
            if heading:
                level, heading_text = heading
                
                # Finalize previous chunk
                finalize_chunk()
                
                # Update heading context
                if level <= 2:  # ## or #
                    current_level1 = heading_text
                    current_level2 = ""
                elif level == 3:  # ###
                    current_level2 = heading_text
                
                current_type = "heading"
                i += 1
                continue
            
            # Check for table
            if line.strip().startswith('|'):
                # Collect table lines
                table_lines = []
                while i < len(lines) and ('|' in lines[i] or lines[i].strip() == ''):
                    if lines[i].strip():
                        table_lines.append(lines[i])
                    i += 1
                
                if table_lines:
                    # Finalize previous chunk
                    finalize_chunk()
                    
                    # Split table if needed
                    table_chunks = self.split_table(table_lines)
                    for table_chunk in table_chunks:
                        chunks.append(ChunkMetadata(
                            chunk_id=f"{file_name}_{chunk_index}",
                            title=current_level1 if current_level1 else "Untitled",
                            sub_title=current_level2 if current_level2 else "",
                            title_exact=current_level1 if current_level1 else "Untitled",
                            sub_title_exact=current_level2 if current_level2 else "",
                            chunk_type="table",
                            raw_content=table_chunk,
                            token_count=self.estimate_tokens(table_chunk),
                            file_name=file_name,
                            chunk_index=chunk_index
                        ))
                        chunk_index += 1
                    
                    current_type = "text"
                continue
            
            # Regular text
            if line.strip():
                current_lines.append(line)
                current_type = "text"
            
            i += 1
        
        # Finalize last chunk
        finalize_chunk()
        
        return chunks
    
    def _split_large_chunk(self, text: str) -> List[str]:
        """
        Split large chunk using RecursiveCharacterTextSplitter strategy
        """
        # Split by paragraphs first
        paragraphs = re.split(r'\n\n+', text)
        
        chunks = []
        current_chunk = []
        current_tokens = 0
        
        for para in paragraphs:
            para_tokens = self.estimate_tokens(para)
            
            if para_tokens > self.max_tokens:
                # Paragraph too large, split by sentences
                if current_chunk:
                    chunks.append('\n\n'.join(current_chunk))
                    current_chunk = []
                    current_tokens = 0
                
                sentences = re.split(r'(?<=[.!?])\s+', para)
                for sentence in sentences:
                    sent_tokens = self.estimate_tokens(sentence)
                    if current_tokens + sent_tokens <= self.max_tokens:
                        current_chunk.append(sentence)
                        current_tokens += sent_tokens
                    else:
                        if current_chunk:
                            chunks.append(' '.join(current_chunk))
                        current_chunk = [sentence]
                        current_tokens = sent_tokens
            
            elif current_tokens + para_tokens <= self.max_tokens:
                current_chunk.append(para)
                current_tokens += para_tokens
            else:
                if current_chunk:
                    chunks.append('\n\n'.join(current_chunk))
                current_chunk = [para]
                current_tokens = para_tokens
        
        if current_chunk:
            chunks.append('\n\n'.join(current_chunk))
        
        return chunks if chunks else [text]
    
    def chunk_file(self, file_path: Path) -> List[ChunkMetadata]:
        """
        Chunk a markdown file
        
        Args:
            file_path: Path to markdown file
        
        Returns:
            List of ChunkMetadata
        """
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        return self.chunk_by_structure(content, file_path.stem)


def main():
    """Test chunker with sample markdown"""
    chunker = MarkdownChunker(max_tokens=450, split_table_mode="auto")
    
    sample_md = """
## I. TỔNG QUAN HỆ THỐNG

### 1. Mục đích và ý nghĩa của Tài liệu

Tài liệu này hướng dẫn sử dụng Portal Cloud để quản lý dịch vụ.

### 2. Phạm vi áp dụng

Áp dụng cho khách hàng sử dụng MobiFone Cloud.

## II. GIỚI THIỆU CÁC CHỨC NĂNG

### 1. Các chức năng chính

| STT | Tính năng | Mô tả |
|-----|-----------|-------|
| 1   | VM        | Máy ảo |
| 2   | Volume    | Ổ đĩa  |

### 2. Hướng dẫn chi tiết

Bước 1: Đăng nhập vào hệ thống
Bước 2: Chọn menu tính năng
Bước 3: Cấu hình dịch vụ
"""
    
    chunks = chunker.chunk_by_structure(sample_md, "test_file")
    
    print(f"Total chunks: {len(chunks)}\n")
    for i, chunk in enumerate(chunks):
        print(f"Chunk {i+1}:")
        print(f"  Title: {chunk.title}")
        print(f"  Sub-title: {chunk.sub_title}")
        print(f"  Type: {chunk.chunk_type}")
        print(f"  Tokens: {chunk.token_count}")
        print(f"  Content preview: {chunk.raw_content[:100]}...")
        print()


if __name__ == "__main__":
    main()
