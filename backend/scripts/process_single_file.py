"""
Process single file through complete pipeline:
1. Extract markdown from docx/pdf
2. Clean markdown
3. Format with LLM
4. Index to Weaviate

Usage:
    python backend/scripts/process_single_file.py data/drive/raw/file.docx
    python backend/scripts/process_single_file.py data/drive/raw/file.pdf
"""
import sys
import subprocess
from pathlib import Path

# Setup paths
PROJECT_ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

def run_command(cmd, description):
    """Run command and check result"""
    print(f"\n{'='*80}")
    print(f"Step: {description}")
    print(f"{'='*80}")
    result = subprocess.run(cmd, shell=True, capture_output=False, text=True)
    if result.returncode != 0:
        print(f"Error in {description}")
        return False
    print(f"{description} completed")
    return True

def process_single_file(file_path: str):
    """Process single file through complete pipeline"""
    source_file = Path(file_path)
    
    if not source_file.exists():
        print(f"File not found: {file_path}")
        return False
    
    print(f"\n{'='*80}")
    print(f"PROCESSING FILE: {source_file.name}")
    print(f"{'='*80}")
    
    # Step 1: Extract markdown
    extract_script = PROJECT_ROOT / "backend" / "scripts" / "extract_markdown.py"
    extract_cmd = f'python "{extract_script}" "{source_file}"'
    if not run_command(extract_cmd, "Extract Markdown"):
        return False
    
    # Step 2: Clean markdown
    extracted_file = PROJECT_ROOT / "data" / "markdown" / "extracted" / f"{source_file.stem}.md"
    if not extracted_file.exists():
        print(f"Extracted file not found: {extracted_file}")
        return False
    
    clean_script = PROJECT_ROOT / "backend" / "scripts" / "markdown_cleaner.py"
    clean_cmd = f'python "{clean_script}" "{extracted_file}"'
    if not run_command(clean_cmd, "Clean Markdown"):
        return False
    
    # Step 3: Format with LLM
    cleaned_file = PROJECT_ROOT / "data" / "markdown" / "cleaned" / f"{source_file.stem}.md"
    if not cleaned_file.exists():
        print(f"Cleaned file not found: {cleaned_file}")
        return False
    format_script = PROJECT_ROOT / "backend" / "scripts" / "formatter_pipepline.py"
    format_cmd = f'python "{format_script}" "{cleaned_file}"'
    format_cmd = f'python backend/scripts/formatter_pipepline.py "{cleaned_file}"'
    if not run_command(format_cmd, "Format with LLM"):
        return False
    
    # Step 4: Index to Weaviate
    formatted_file = PROJECT_ROOT / "data" / "markdown" / "formatted" / f"{source_file.stem}.md"
    if not formatted_file.exists():
        print(f"Formatted file not found: {formatted_file}")
        return False
    
    # Create temp script to index single file
    index_script = f"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from process_data import process_single_markdown_file

file_path = Path("{formatted_file}")
if file_path.exists():
    process_single_markdown_file(file_path)
else:
    print(f"File not found: {{file_path}}")
"""
    
    temp_script_path = PROJECT_ROOT / "temp_index_single.py"
    temp_script_path.write_text(index_script, encoding='utf-8')
    
    index_cmd = f'python "{temp_script_path}"'
    result = run_command(index_cmd, "Index to Weaviate")
    
    # Cleanup
    temp_script_path.unlink(missing_ok=True)
    
    if result:
        print(f"\n{'='*80}")
        print(f"COMPLETE! File processed successfully")
        print(f"{'='*80}")
        print(f"Source: {source_file}")
        print(f"Extracted: {extracted_file}")
        print(f"Cleaned: {cleaned_file}")
        print(f"Formatted: {formatted_file}")
        print(f"Indexed to Weaviate")
        print(f"{'='*80}\n")
    
    return result

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python backend/scripts/process_single_file.py <file_path>")
        print("\nExample:")
        print("  python backend/scripts/process_single_file.py data/drive/raw/new_doc.docx")
        print("  python backend/scripts/process_single_file.py data/drive/raw/new_doc.pdf")
        sys.exit(1)
    
    file_path = sys.argv[1]
    success = process_single_file(file_path)
    sys.exit(0 if success else 1)
