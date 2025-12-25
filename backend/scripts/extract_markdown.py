import os
import json
import torch
from datetime import datetime
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor, as_completed

from processor.utils import get_logger

logger = get_logger(__name__)

# Define project root
PROJECT_ROOT = Path(__file__).parent.parent.parent


def convert_single(file_path_str: str, output_dir_str: str):
    # Import trong tiến trình con (bắt buộc)
    from docling.datamodel.pipeline_options import (
        AcceleratorDevice,
        AcceleratorOptions,
        PdfPipelineOptions,
        TableStructureOptions
    )
    from docling.document_converter import (
        DocumentConverter,
        PdfFormatOption,
        WordFormatOption,
    )
    from docling.pipeline.simple_pipeline import SimplePipeline
    from docling_core.transforms.serializer.markdown import (
        MarkdownDocSerializer,
        MarkdownParams,
        ImageRefMode,
    )
    from processor.file_manager import save_text

    file_path = Path(file_path_str)
    output_dir = Path(output_dir_str)

    try:
        start = datetime.now()

        device = AcceleratorDevice.AUTO
        pdf_pipeline_options = PdfPipelineOptions(
            ocr=False,
            do_table_structure=True,
            table_structure_options=TableStructureOptions(do_cell_matching=True),
            accelerator_options=AcceleratorOptions(num_threads=2, device=device)  # <= chỉnh theo máy
        )

        pdf_format_option = PdfFormatOption(pipeline_options=pdf_pipeline_options)
        word_format_option = WordFormatOption(pipeline_cls=SimplePipeline)

        converter = DocumentConverter(
            format_options={
                "pdf": pdf_format_option,
                "docx": word_format_option,
            }
        )

        result = converter.convert(file_path)
        if not result.document:
            return f"Không lấy được nội dung từ: {file_path.name}"

        serializer = MarkdownDocSerializer(
            doc=result.document,
            params=MarkdownParams(image_mode=ImageRefMode.PLACEHOLDER)
        )
        md_text = serializer.serialize().text

        base_name = file_path.stem
        markdown_path = output_dir / f"{base_name}.md"
        markdown_path.parent.mkdir(parents=True, exist_ok=True)
        markdown_path.write_text(md_text, encoding="utf-8")

        metadata = {
            "file_id": base_name,
            "source_file": file_path.name,
            "output_markdown": markdown_path.name,
            "text_length": len(md_text),
            "num_words": len(md_text.split()),
            "num_lines": len(md_text.splitlines()),
            "extracted_at": datetime.now().isoformat()
        }

        meta_path = output_dir / "metadata" / f"{base_name}.json"
        meta_path.parent.mkdir(parents=True, exist_ok=True)
        meta_path.write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8")

        duration = (datetime.now() - start).total_seconds()
        return f"Done: {file_path.name} ({duration:.2f}s)"

    except Exception as e:
        return f"Failed: {file_path.name} - {e}"


def convert_folder(input_dir: Path, output_dir: Path, max_workers: int = 4):
    supported_ext = [".pdf", ".docx"]
    files = [p for p in input_dir.iterdir() if p.suffix.lower() in supported_ext]
    logger.info(f"Tìm thấy {len(files)} file hợp lệ trong {input_dir}")

    with ProcessPoolExecutor(max_workers=max_workers) as executor:
        futures = [
            executor.submit(convert_single, str(file_path), str(output_dir))
            for file_path in files
        ]

        for future in as_completed(futures):
            logger.info(future.result())

    logger.info("Hoàn tất convert tất cả file bằng Docling.")


if __name__ == "__main__":
    import sys
    
    # Check if single file argument provided
    if len(sys.argv) > 1:
        # Process single file
        file_path = Path(sys.argv[1])
        if not file_path.exists():
            logger.error(f"File not found: {file_path}")
            sys.exit(1)
        
        output_dir = PROJECT_ROOT / "data" / "markdown/extracted"
        output_dir.mkdir(parents=True, exist_ok=True)
        
        logger.info(f"Processing single file: {file_path}")
        convert_single_file(file_path, output_dir)
    else:
        # Process entire folder
        input_dir = PROJECT_ROOT / "data" / "drive/raw" 
        output_dir = PROJECT_ROOT / "data" / "markdown/extracted"
        convert_folder(input_dir, output_dir, max_workers=4)

