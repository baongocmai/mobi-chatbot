import re
from pathlib import Path
from typing import List
import html
from processor.utils import get_logger

logger = get_logger(__name__)

# Define project root
PROJECT_ROOT = Path(__file__).parent.parent.parent

class MarkdownCleaner:
    def __init__(self):
        self.image_comment_pattern = r'<!-- image -->'
        self.figure_pattern = r'^Hình\s+\d+.*$'
        self.useless_titles = ['portal cloud', 'tài liệu hướng dẫn sử dụng', 'tài liệu hdsd', 'khoi day tiem nang']

    
    def remove_image_comments(self, lines: List[str]) -> List[str]:
        return [line for line in lines if not re.search(self.image_comment_pattern, line)]

    def is_caption_line(self, lines: List[str], i: int) -> bool:
            """Dòng được xem là caption nếu ngắn, không bắt đầu bằng dấu bullet/heading."""
            text = lines[i].strip()
            if not text:
                return False
            if text.startswith(("-", "+", "*", "#")):
                return False
            if re.search(r'Bước\s*\d+', text, re.IGNORECASE):
                return False
            if len(text) > 45:
                return False

            prev_line = lines[i - 1].strip() if i > 0 else ''
            next_line = lines[i + 1].strip() if i + 1 < len(lines) else ''

            if prev_line == "" or prev_line.startswith('#') or prev_line == '<!-- image -->':
                return True
            if next_line == "" or next_line.startswith('#') or next_line.startswith(("-", "+", "*")):
                return True
            return False
        
    def remove_figure_captions(self, lines: List[str]) -> List[str]:
        cleaned_lines = []
        i = 0
        while i < len(lines):
            current = lines[i].strip()

            # Xóa dòng "Hình X ..."
            if re.match(self.figure_pattern, current):
                i += 1
                if i < len(lines) and self.is_caption_line(lines, i):
                    i += 1
                if i < len(lines) and lines[i].strip() == "<!-- image -->":
                    i += 1
                continue

            # Xóa <!-- image --> và caption sau đó
            if current == "<!-- image -->":
                i += 1
                if i < len(lines) and self.is_caption_line(lines, i):
                    i += 1
                continue

            # Xóa caption đơn lẻ
            if self.is_caption_line(lines, i):
                i += 1
                continue

            cleaned_lines.append(lines[i])
            i += 1

        return cleaned_lines
    
    # def remove_figure_captions(self, lines: List[str]) -> List[str]:
    #     cleaned_lines = []

    #     i = 0
    #     while i < len(lines):
    #         current = lines[i].strip()

    #         # Xóa dòng "Hình X ..." dù có caption hay không
    #         if re.match(self.figure_pattern, current):
    #             i += 1
    #             # Nếu dòng tiếp theo là caption → bỏ luôn
    #             if i < len(lines) and is_caption_line(lines[i]):
    #                 i += 1
    #             # Nếu dòng tiếp theo nữa là <!-- image --> → bỏ luôn
    #             if i < len(lines) and lines[i].strip() == "<!-- image -->":
    #                 i += 1
    #             continue

    #         # Xóa bất kỳ dòng <!-- image --> đơn lẻ nào
    #         if current == "<!-- image -->":
    #             i += 1
    #             # continue
    #             # Nếu dòng tiếp theo là caption → remove
    #             if i < len(lines) and is_caption_line(lines[i]):
    #                 i += 1
    #             continue

    #         cleaned_lines.append(lines[i])
    #         i += 1

    #     return cleaned_lines

    
    def remove_useless_titles(self, lines: List[str]) -> List[str]:
          cleaned_lines = []
          for line in lines:
              stripped = line.strip().lower()

              # Loại bỏ các ký tự mở đầu như heading, bullet, hoặc khoảng trắng
              normalized = re.sub(r'^[#\-\+\*\•\●\s]+', '', stripped).strip()

              # Nếu dòng sau khi loại bỏ chỉ còn một cụm từ vô nghĩa → bỏ
              if normalized in self.useless_titles:
                  continue

              cleaned_lines.append(line)
          return cleaned_lines


    def remove_table_of_contents(self, lines: List[str]) -> List[str]:
        cleaned_lines = []
        in_toc = False
        for line in lines:
            stripped = line.strip().lower()
            if 'mục lục' in stripped or 'muc luc' in stripped:
                in_toc = True
                continue
            if in_toc and (stripped.startswith('##') or stripped.startswith('# ')):
                in_toc = False
                cleaned_lines.append(line)
                continue
            if in_toc and ('.' * 3 in line or '|' in line):
                continue
            if not in_toc:
                cleaned_lines.append(line)
        return cleaned_lines

    def remove_bullet_icons(self, lines: List[str]) -> List[str]:
        return [line.replace('', '').strip() if '' in line else line for line in lines]

    def decode_html_entities(self, lines: List[str]) -> List[str]:
        """Chuyển các HTML entity (như &gt;) về ký tự thật ('>')"""
        return [html.unescape(line) for line in lines]

    def normalize_weird_bullets(self, lines: List[str]) -> List[str]:
        """
        Chuyển các bullet kiểu '- -', '-+', '+-', '++', '--', '+ +', ' - +',... về dấu '- ' chuẩn ở đầu dòng.
        """
        cleaned = []
        for line in lines:
            # Tìm indentation ban đầu
            indent_match = re.match(r'^(\s*)', line)
            indent = indent_match.group(1) if indent_match else ''

            # Loại bỏ indentation để xử lý phần bullet
            content = line.lstrip()

            # Xử lý các pattern bullet lạ
            patterns = [
                r'^[-+]\s*[-+]\s*',      # '- -', '-+', '+-', '++', '- +', '+ -', etc.
                r'^[-+]{2,}\s*',         # '--', '+++', etc.
                r'^[-+]\s+[-+]\s*',      # '- +', '+ -' với nhiều space
                r'^\+\s+',               # '+ ' đơn lẻ (thêm case này)
                r'^\+(?!\s)',            # '+' không có space sau (thêm case này)
            ]

            for pattern in patterns:
                if re.match(pattern, content):
                    content = re.sub(pattern, '- ', content)
                    break

            cleaned.append(indent + content)

        return cleaned

    def normalize_step_bullets(self, lines: List[str]) -> List[str]:
        cleaned_lines = []
        # Cho phép: "- Bước 1:", "-Bước 1 :", "- Bước 1 :", ...
        pattern = re.compile(r'^(\s*)- ?Bước\s*(\d+)\s*[:：]', re.IGNORECASE)

        for line in lines:
            match = pattern.match(line)
            if match:
                indent = match.group(1)  # Giữ indentation gốc
                step_num = match.group(2)
                # Loại bỏ "- Bước X :" ở đầu
                content = re.sub(r'^(\s*)- ?Bước\s*\d+\s*[:：]\s*', '', line)
                new_line = f"{indent}{step_num}. Bước {step_num}: {content}"
                cleaned_lines.append(new_line)
            else:
                cleaned_lines.append(line)

        return cleaned_lines

    def remove_useless_headings(self, lines: List[str]) -> List[str]:
        cleaned_lines = []
        for line in lines:
            stripped = line.strip()
            if stripped.startswith('#'):
                heading_content = re.sub(r'^#+\s*', '', stripped).strip()
                normalized = heading_content.lower().strip()
                normalized_clean = re.sub(r'[^\w\s]', '', normalized)

                # Bỏ nếu tiêu đề thuộc danh sách vô nghĩa
                if normalized_clean in self.useless_titles:
                    continue

                # Kiểm tra xem heading có bắt đầu bằng số không
                if re.match(r'^\d', heading_content):
                    cleaned_lines.append(line)  #  giữ nguyên heading nếu bắt đầu bằng số
                else:
                    cleaned_lines.append(heading_content)  # chuyển về text nếu không có số
            else:
                cleaned_lines.append(line)
        return cleaned_lines


    def remove_excess_whitespace(self, lines: List[str]) -> List[str]:
        cleaned_lines = []
        prev_blank = False
        for line in lines:
            is_blank = not line.strip()
            if not is_blank or not prev_blank:
                cleaned_lines.append(line)
            prev_blank = is_blank
        while cleaned_lines and not cleaned_lines[-1].strip():
            cleaned_lines.pop()
        return cleaned_lines

    def remove_empty_bullets(self, lines: List[str]) -> List[str]:
        """
        Xóa các bullet point rỗng (chỉ có dấu - * + mà không có nội dung)
        """
        cleaned = []
        for line in lines:
            stripped = line.strip()
            # Kiểm tra xem có phải bullet rỗng không: chỉ có dấu bullet + khoảng trắng
            if re.match(r'^\s*[-*+]\s*$', line):
                # Bỏ qua dòng bullet rỗng
                continue
            else:
                cleaned.append(line)
        return cleaned

    def clean_markdown(self, content: str) -> str:
        lines = content.split('\n')
        lines = self.decode_html_entities(lines)
        lines = self.remove_bullet_icons(lines)
        lines = self.normalize_weird_bullets(lines)
        lines = self.normalize_step_bullets(lines)
        lines = self.remove_image_comments(lines)
        lines = self.remove_figure_captions(lines)
        lines = self.remove_useless_titles(lines)
        lines = self.remove_table_of_contents(lines)
        lines = self.remove_useless_headings(lines)
        lines = self.remove_excess_whitespace(lines)
        lines = self.remove_empty_bullets(lines) 
        return '\n'.join(lines)


if __name__ == "__main__":
    import sys
    
    output_dir = PROJECT_ROOT / "data" / "markdown" / "cleaned"
    output_dir.mkdir(parents=True, exist_ok=True)
    cleaner = MarkdownCleaner()
    
    # Check if single file argument provided
    if len(sys.argv) > 1:
        # Process single file
        md_file = Path(sys.argv[1])
        if not md_file.exists():
            logger.error(f"File not found: {md_file}")
            sys.exit(1)
        
        logger.info(f"Processing single file: {md_file}")
        with md_file.open("r", encoding="utf-8") as f:
            raw_markdown = f.read()
        
        cleaned = cleaner.clean_markdown(raw_markdown)
        output_path = output_dir / md_file.name
        with output_path.open("w", encoding="utf-8") as f:
            f.write(cleaned)
        
        logger.info(f"Đã xử lý: {md_file.name}")
        logger.info(f"Lưu kết quả tại: {output_path}")
    else:
        # Process entire folder
        input_dir = PROJECT_ROOT / "data" / "markdown" / "extracted"
        for md_file in input_dir.glob("*.md"):
            with md_file.open("r", encoding="utf-8") as f:
                raw_markdown = f.read()

            cleaned = cleaner.clean_markdown(raw_markdown)
            output_path = output_dir / md_file.name
            with output_path.open("w", encoding="utf-8") as f:
                f.write(cleaned)

            logger.info(f"Đã xử lý: {md_file.name}")
            logger.info(f"Lưu kết quả tại: {output_path}")