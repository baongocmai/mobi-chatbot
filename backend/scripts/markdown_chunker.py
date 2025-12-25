"""
Markdown Chunker optimized for BM25 keyword search
Extracts title/subtitle from heading structure for better search precision

IMPROVEMENTS:
- Accurate token counting with AutoTokenizer
- RecursiveCharacterTextSplitter for better text splitting
- Content cleaning (remove extra whitespace)
- Logic heading detection ("Phần x", "Điều x")
- Enhanced table splitting with part_info
"""

import re
import json
import uuid
from typing import List, Dict, Optional, Tuple, Any
from dataclasses import dataclass, asdict
from pathlib import Path
from datetime import datetime

from langchain_text_splitters import RecursiveCharacterTextSplitter
from transformers import AutoTokenizer
import logging

logger = logging.getLogger(__name__)


@dataclass
class ChunkMetadata:
    """Enhanced metadata for each chunk"""
    chunk_id: str
    file_id: str  # UUID for file
    title: str  # Level 1 or 2 heading (##, ###)
    sub_title: str  # Level 3+ heading or empty
    title_exact: str  # For exact match filtering (normalized)
    sub_title_exact: str  # For exact match filtering (normalized)
    chunk_type: str  # "text", "table"
    raw_content: str
    token_count: int
    source_file: str  # Original filename
    part_info: str  # "Part 1 of 3" for split chunks
    extracted_at: str  # ISO timestamp


class MarkdownChunker:
    """
    Improved chunker with:
    - Accurate token counting (AutoTokenizer)
    - RecursiveCharacterTextSplitter for text
    - Better table handling with part_info
    - Logic heading detection
    - Content cleaning
    """
    
    def __init__(
        self, 
        max_tokens: int = 450,
        overlap_tokens: int = 50,
        split_table_mode: str = "auto",
        lines_per_group: int = 5
    ):
        """
        Args:
            max_tokens: Maximum tokens per chunk
            overlap_tokens: Overlap between chunks for context preservation
            split_table_mode: "auto", "row", "group", "token"
            lines_per_group: Number of rows per group in "group" mode
        """
        self.max_tokens = max_tokens
        self.overlap_tokens = overlap_tokens
        self.split_table_mode = split_table_mode
        self.lines_per_group = lines_per_group
        
        # Initialize AutoTokenizer for accurate counting
        self.tokenizer = AutoTokenizer.from_pretrained("intfloat/multilingual-e5-small")
        
        # RecursiveCharacterTextSplitter for intelligent text splitting
        self.text_splitter = RecursiveCharacterTextSplitter.from_huggingface_tokenizer(
            self.tokenizer,
            chunk_size=self.max_tokens,
            chunk_overlap=self.overlap_tokens,
            separators=["\n\n", "\n", ". ", " ", ""]
        )
        
    def count_tokens(self, text: str) -> int:
        """Accurate token counting using model's tokenizer"""
        return len(self.tokenizer.encode(
            text, 
            add_special_tokens=True, 
            truncation=True, 
            max_length=512
        ))
    
    def clean_content(self, text: str) -> str:
        """Clean chunk content - remove extra whitespace"""
        # Remove multiple blank lines
        text = re.sub(r'\n\s*\n+', '\n\n', text)
        # Remove multiple spaces
        text = re.sub(r'[ \t]+', ' ', text)
        return text.strip()
    
    def normalize_for_exact_match(self, text: str) -> str:
        """Normalize text for exact filtering (lowercase, strip)"""
        return text.strip().lower() if text else ""
    
    def extract_headings(self, line: str) -> Optional[Tuple[int, str]]:
        """
        Extract markdown heading level and text
        Returns: (level, heading_text) or None
        """
        match = re.match(r'^(#{1,6})\s+(.+)', line.strip())
        if match:
            level = len(match.group(1))
            heading_text = match.group(2).strip()
            return (level, heading_text)
        return None
    
    def detect_logic_heading(self, line: str) -> Optional[str]:
        """
        Detect logic heading patterns like 'Phần 1.', 'Điều 5:', 'Mục 2'
        Returns: Full heading text or None
        """
        match = re.match(
            r"^(Phần|Điều|Mục|Chương)\s+\d+[\.:]?[\s\-]*(.+)", 
            line.strip(), 
            re.IGNORECASE
        )
        if match:
            return line.strip()
        return None
    
    def find_table_boundaries(self, content: str) -> List[Tuple[int, int]]:
        """Find table start and end line numbers in content"""
        lines = content.split('\n')
        boundaries = []
        in_table = False
        table_start = 0
        
        process_table(
        self, 
        table_lines: List[str], 
        heading: str, 
        subheading: str
    ) -> List[Dict[str, Any]]:
        """
        Process table with appropriate splitting strategy
        Returns list of dicts with raw_content, part_info, title, sub_title
        """
        # Clean table lines
        table_lines = [line for line in table_lines if line.strip()]
        
        if len(table_lines) < 3:
            return []
        
        table_content = '\n'.join(table_lines)
        token_count = self.count_tokens(table_content)
        
        if self.split_table_mode == "auto":
            # Auto-select strategy based on size
            if token_count <= self.max_tokens:
                # Small table - keep whole
                return [{
                    "raw_content": table_content,
                    "part_info": "",
                    "title": heading,
                    "sub_title": subheading
                }]
            elif token_count <= self.max_tokens * 2:
                # Medium table - split by groups
                return self._split_table_by_group(table_lines, heading, subheading)
            else:
                # Large table - split by token limit
                return self._split_table_by_token(table_lines, heading, subheading)
        
        elif self.split_table_mode == "token":
            return self._split_table_by_token(table_lines, heading, subheading)
        token(
        self, 
        table_lines: List[str], 
        heading: str, 
        subheading: str
    ) -> List[Dict[str, Any]]:
        """Split table by token limit, keeping header in each chunk"""
        if len(table_lines) < 3:
            return []
        
        header = table_lines[0]
        separator = table_lines[1]
        data_rows = [r for r in table_lines[2:] if r.strip() and '|' in r]
        
        chunks = []
        current_chunk = [header, separator]
        
        for row in data_rows:
            test_chunk = '\n'.join(current_chunk + [row])
            token_count = self.count_tokens(test_chunk)
            
            if token_count > self.max_tokens and len(current_chunk) > 2:
                # Save current chunk
                chunks.append('\n'.join(current_chunk))
                current_chunk = [header, separator, row]
            else:
                current_chunk.append(row)
        
        # Add final chunk
        if len(current_chunk) > 2:
            chunks.append('\n'.join(current_chunk))
        
        # Add part_info
        total_parts = len(chunks)
        results = []
        for idx, chunk_text in enumerate(chunks, start=1):
            part_info = f"Part {idx} of {total_parts}" if total_parts > 1 else ""
            results.append({
                "raw_content": chunk_text,
                "part_info": part_info,
                "title": heading,
                "sub_title": subheading
            })
        
        return results
    
    def _split_table_by_group(
        self, 
        table_lines: List[str], 
        heading: str, 
        subheading: str
    ) -> List[Dict[str, Any]]:
        """Split table into groups of N rows"""
        if len(table_lines) < 3:
            return []
        
        header = table_lines[0]
        separator = table_lines[1]
        data_rows = [r for r in table_lines[2:] if r.strip() and '|' in r]
        
        chunks = []
        for i in range(0, len(data_rows), self.lines_per_group):
            group = data_rows[i:i + self.lines_per_group]
            chunk_text = '\n'.join([header, separator] + group)
            chunks.append(chunk_text)
        
        # Add part_info
        total_parts = len(chunks)
        results = []
        for idx, chunk_text in enumerate(chunks, start=1):
            part_info = f"Part {idx} of {total_parts}" if total_parts > 1 else ""
            results.append({
                "raw_content": chunk_text,
                "part_info": part_info,
                "title": heading,
                "sub_title": subheading
            })
        
        return results
    
    def _split_table_by_row(
        self, 
        table_lines: List[str], 
        heading: str, 
        subheading: str
    ) -> List[Dict[str, Any]]:
        """Split table row by row (for very wide tables)"""
        if len(table_lines) < 3:
            return []
        
        header = table_lines[0]
        separator = table_lines[1]
        data_rows = [r for r in table_lines[2:] if r.strip() and '|' in r]
        
        results = []
        for idx, row in enumerate(data_rows, start=1):
            chunk_text = '\n'.join([header, separator, row])
            results.append({
                "raw_content": chunk_text,
                "part_info": f"Row {idx} of {len(data_rows)}",
                "title": heading,
                "sub_title": subheading
            })
        
        return results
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
    
    
    def split_text_chunk(
        self, 
        text: str, 
        heading: str, 
        subheading: str
    ) -> List[Dict[str, Any]]:
        """Split large text using RecursiveCharacterTextSplitter"""
        # Clean content first
        text = self.clean_content(text)
        
        if not text:
            return []
        
        token_count = self.count_tokens(text)
        
        # CRITICAL: Don't split procedural steps (Bước 1, 2, 3...)
        # These should stay together for better RAG retrieval
        has_steps = bool(re.search(r'Bước\s+\d+[\.:：]', text, re.IGNORECASE))
        
        # If has steps, be more lenient with token limit
        effective_max = self.max_tokens * 1.8 if has_steps else self.max_tokens
        
        if token_count <= effective_max:
            # Small enough or has steps - single chunk
            return [{
                "raw_content": text,
                "part_info": "",
                "title": heading,
                "sub_title": subheading
            }]
        
        # Only split if really necessary AND no procedural steps
        if has_steps:
            # Keep together even if large, up to 2x max_tokens
            if token_count <= self.max_tokens * 2:
                return [{
                    "raw_content": text,
                    "part_info": "",
                    "title": heading,
                    "sub_title": subheading
                }]
        
        # Split with RecursiveCharacterTextSplitter
        split_chunks = self.text_splitter.split_text(text)
        
        total_parts = len(split_chunks)
        results = []
        for idx, chunk_text in enumerate(split_chunks, start=1):
            part_info = f"Part {idx} of {total_parts}" if total_parts > 1 else ""
            results.append({
                "raw_content": chunk_text,
                "part_info": part_info,
                "title": heading,
                "sub_title": subheading
            })
        
        return results
    
    def chunk_by_structure(
        self, 
        content: str, 
        file_id: str,
        source_file: str
    ) -> List[ChunkMetadata]:
        """
        Main chunking logic with structural awareness
        
        Args:
            content: Markdown content
            file_id: UUID for the file
            source_file: Original filename
            
        Returns:
            List of ChunkMetadata objects
        """
        extracted_at = datetime.now().isoformat()
        lines = content.split('\n')
        chunks = []
        
        current_heading = ""
        current_subheading = ""
        current_chunk = []
        chunk_counter = 0
        
        # Check if document has any headings
        has_heading = any(
            self.extract_headings(line) or self.detect_logic_heading(line) 
            for line in lines
        )
        
        # If no headings -> split entire content with RecursiveCharacterTextSplitter
        if not has_heading:
            logger.warning(f"No headings found in {source_file}, using full-text splitting")
            split_chunks = self.text_splitter.split_text(content)
            
            for i, chunk_text in enumerate(split_chunks):
                chunk_counter += 1
                chunks.append(ChunkMetadata(
                    chunk_id=f"text_{chunk_counter}",
                    file_id=file_id,
                    title="",
                    sub_title="",
                    title_exact="",
                    sub_title_exact="",
                    chunk_type="text",
                    raw_content=self.clean_content(chunk_text),
                    token_count=self.count_tokens(chunk_text),
                    source_file=source_file,
                    part_info="",
                    extracted_at=extracted_at
                ))
            
            return chunks
        
        # Process with structure awareness
        table_boundaries = self.find_table_boundaries(content)
        
        i = 0
        while i < len(lines):
            line = lines[i]
            
            # Check if in table
            in_table = any(start <= i <= end for start, end in table_boundaries)
            
            if in_table:
                # Process table
                table_start = next(start for start, end in table_boundaries if start <= i <= end)
                table_end = next(end for start, end in table_boundaries if start <= i <= end)
                table_lines = lines[table_start:table_end+1]
                
                # Finalize previous text chunk
                if current_chunk:
                    chunk_text = '\n'.join(current_chunk)
                    for sub_chunk in self.split_text_chunk(chunk_text, current_heading, current_subheading):
                        chunk_counter += 1
                        chunks.append(ChunkMetadata(
                            chunk_id=f"text_{chunk_counter}",
                            file_id=file_id,
                            title=sub_chunk["title"],
                            sub_title=sub_chunk["sub_title"],
                            title_exact=self.normalize_for_exact_match(sub_chunk["title"]),
                            sub_title_exact=self.normalize_for_exact_match(sub_chunk["sub_title"]),
                            chunk_type="text",
                            raw_content=self.clean_content(sub_chunk["raw_content"]),
                            token_count=self.count_tokens(sub_chunk["raw_content"]),
                            source_file=source_file,
                            part_info=sub_chunk["part_info"],
                            extracted_at=extracted_at
                        ))
                    current_chunk = []
                
                # Process table
                for table_chunk in self.process_table(table_lines, current_heading, current_subheading):
                    chunk_counter += 1
                    chunks.append(ChunkMetadata(
                        chunk_id=f"table_{chunk_counter}",
                        file_id=file_id,
                        title=table_chunk["title"],
                        sub_title=table_chunk["sub_title"],
                        title_exact=self.normalize_for_exact_match(table_chunk["title"]),
                        sub_title_exact=self.normalize_for_exact_match(table_chunk["sub_title"]),
                        chunk_type="table",
                        raw_content=self.clean_content(table_chunk["raw_content"]),
                        token_count=self.count_tokens(table_chunk["raw_content"]),
                        source_file=source_file,
                        part_info=table_chunk["part_info"],
                        extracted_at=extracted_at
                    ))
                
                i = table_end + 1
                continue
            
            # Check for markdown heading
            heading = self.extract_headings(line)
            if heading:
                level, heading_text = heading
                
                # Finalize previous chunk
                if current_chunk:
                    chunk_text = '\n'.join(current_chunk)
                    for sub_chunk in self.split_text_chunk(chunk_text, current_heading, current_subheading):
                        chunk_counter += 1
                        chunks.append(ChunkMetadata(
                            chunk_id=f"text_{chunk_counter}",
                            file_id=file_id,
                            title=sub_chunk["title"],
                            sub_title=sub_chunk["sub_title"],
                            title_exact=self.normalize_for_exact_match(sub_chunk["title"]),
                            sub_title_exact=self.normalize_for_exact_match(sub_chunk["sub_title"]),
                            chunk_type="text",
                            raw_content=self.clean_content(sub_chunk["raw_content"]),
                            token_count=self.count_tokens(sub_chunk["raw_content"]),
                            source_file=source_file,
                            part_info=sub_chunk["part_info"],
                            extracted_at=extracted_at
                        ))
                    current_chunk = []
                
                # Update heading context
                if level == 2:
                    current_heading = heading_text
                    current_subheading = ""
                elif level == 3:
                    current_subheading = heading_text
                
                i += 1
                continue
            
            # Check for logic heading
            logic_heading = self.detect_logic_heading(line)
            if logic_heading:
                # Finalize previous chunk
                if current_chunk:
                    chunk_text = '\n'.join(current_chunk)
                    for sub_chunk in self.split_text_chunk(chunk_text, current_heading, current_subheading):
                        chunk_counter += 1
                        chunks.append(ChunkMetadata(
                            chunk_id=f"text_{chunk_counter}",
                            file_id=file_id,
                            title=sub_chunk["title"],
                            sub_title=sub_chunk["sub_title"],
                            title_exact=self.normalize_for_exact_match(sub_chunk["title"]),
                            sub_title_exact=self.normalize_for_exact_match(sub_chunk["sub_title"]),
                            chunk_type="text",
                            raw_content=self.clean_content(sub_chunk["raw_content"]),
                            token_count=self.count_tokens(sub_chunk["raw_content"]),
                            source_file=source_file,
                            part_info=sub_chunk["part_info"],
                            extracted_at=extracted_at
                        ))
                    current_chunk = []
                
                current_heading = logic_heading
                current_subheading = ""
            
            # Accumulate line
            current_chunk.append(line)
            i += 1
        
        # Finalize last chunk
        if current_chunk:
            chunk_text = '\n'.join(current_chunk)
            for sub_chunk in self.split_text_chunk(chunk_text, current_heading, current_subheading):
                chunk_counter += 1
                chunks.append(ChunkMetadata(
                    chunk_id=f"text_{chunk_counter}",
                    file_id=file_id,
                    title=sub_chunk["title"],
                    sub_title=sub_chunk["sub_title"],
                    title_exact=self.normalize_for_exact_match(sub_chunk["title"]),
                    sub_title_exact=self.normalize_for_exact_match(sub_chunk["sub_title"]),
                    chunk_type="text",
                    raw_content=self.clean_content(sub_chunk["raw_content"]),
                    token_count=self.count_tokens(sub_chunk["raw_content"]),
                    source_file=source_file,
                    part_info=sub_chunk["part_info"],
                    extracted_at=extracted_at
                ))
        
        # Filter out empty chunks
        chunks = [c for c in chunks if c.raw_content.strip() and c.token_count >= 20]
        
        logger.info(f"File {source_file} generated {len(chunks)} chunks")
        return chunks
    
    def chunk_file(self, file_path: Path, file_id: str = None) -> List[Dict[str, Any]]:
        """
        Process a single markdown file
        
        Returns:
            List of chunk dictionaries (compatible with JSONL format)
        """
        if file_id is None:
            file_id = str(uuid.uuid4())
        
        content = file_path.read_text(encoding='utf-8')
        chunks = self.chunk_by_structure(content, file_id, file_path.name)
        
        # Convert to dict format
        return [asdict(chunk) for chunk in chunks]
    
    def process_directory(self, input_dir: Path, output_dir: Path):
        """Process all markdown files in directory"""
        input_dir = Path(input_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        
        markdown_files = list(input_dir.glob("*.md"))
        if not markdown_files:
            logger.warning(f"No markdown files found in {input_dir}")
            return
        
        logger.info(f"Found {len(markdown_files)} markdown files")
        
        all_chunks = []
        for file_path in markdown_files:
            try:
                chunks = self.chunk_file(file_path)
                all_chunks.extend(chunks)
                
                # Save per-file chunks
                file_out = output_dir / f"{file_path.stem}_chunks.jsonl"
                with open(file_out, 'w', encoding='utf-8') as f:
                    for chunk in chunks:
                        json.dump(chunk, f, ensure_ascii=False)
                        f.write('\n')
                
                logger.info(f"✓ {file_path.name}: {len(chunks)} chunks → {file_out.name}")
            
            except Exception as e:
                logger.error(f"✗ Error processing {file_path.name}: {e}", exc_info=True)
        
        # Save combined chunks
        combined_out = output_dir / "chunks.jsonl"
        with open(combined_out, 'w', encoding='utf-8') as f:
            for chunk in all_chunks:
                json.dump(chunk, f, ensure_ascii=False)
                f.write('\n')
        
        logger.info(f"\n✓ Total: {len(all_chunks)} chunks → {combined_out}")
        logger.info(f"✓ Output directory: {output_dir}")


def main():
    """Example usage"""
    chunker = MarkdownChunker(
        max_tokens=450,
        overlap_tokens=50,
        split_table_mode="auto",
        lines_per_group=5
    )
    
    # Example: Process single file
    # chunks = chunker.chunk_file(Path("data/markdown/formatted/example.md"))
    
    # Example: Process directory
    input_path = Path("data/markdown/formatted")
    output_path = Path("data/chunks")
    chunker.process_directory(input_path, output_path)


if __name__ == "__main__":
    main()
