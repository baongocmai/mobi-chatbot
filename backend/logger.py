"""
Module cấu hình logging tập trung cho toàn bộ hệ thống backend.

Bao gồm:
- Logger chính mobifone_chatbot
- Console logger có màu 
- File logger ghi log mức INFO trở lên 
- Hàm get_logger(name) để lấy logger theo module
"""
import logging
import sys
import os
from pathlib import Path
from typing import Any

class ColoredFormatter(logging.Formatter):
    """
    Formatter tuỳ chỉnh dùng mã màu ANSI để in log ra console.

    Màu chỉ áp dụng cho levelname:
        DEBUG (cyan)
        INFO (green)
        WARNING (yellow)
        ERROR (red)
        CRITICAL (magenta)
    """    
    COLORS = {
        'DEBUG': '\033[36m',    # Cyan
        'INFO': '\033[32m',     # Green
        'WARNING': '\033[33m',  # Yellow
        'ERROR': '\033[31m',    # Red
        'CRITICAL': '\033[35m', # Magenta
        'RESET': '\033[0m'      # Reset
    }

    def format(self, record):
        log_color = self.COLORS.get(record.levelname, self.COLORS['RESET'])
        reset_color = self.COLORS['RESET']
        
        record.levelname = f"{log_color}{record.levelname}{reset_color}"
        
        return super().format(record)

def setup_logging(level: str = "INFO") -> logging.Logger:
    """
    Khởi tạo logger trung tâm cho ứng dụng với:
    - Console handler có màu
    - File handler ghi log vào chatbot.log (tùy chọn)

    Args:
        level (str): Mức log mặc định ("DEBUG", "INFO", "WARNING", ...)

    Returns:
        logging.Logger: Logger đã được cấu hình.
    """
    logger = logging.getLogger("mobifone_chatbot")
    logger.setLevel(getattr(logging, level.upper()))
    
    if logger.handlers:
        return logger
    
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.DEBUG)
    
    formatter = ColoredFormatter(
        '%(asctime)s | %(levelname)s | %(name)s:%(funcName)s:%(lineno)d | %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    # File handler - ALWAYS logs to backend/chatbot.log (absolute path)
    try:
        # IMPORTANT: Log file MUST be in backend/ folder, not root!
        # Using __file__ ensures we always write to backend/chatbot.log
        # regardless of where the script is run from
        log_dir = Path(__file__).parent.resolve()  # backend folder (absolute)
        log_file = log_dir / "chatbot.log"
        
        # Ensure we can write to log file
        log_file.touch(exist_ok=True)
        
        # Create file handler with auto-flush
        file_handler = logging.FileHandler(
            str(log_file), 
            mode='a', 
            encoding='utf-8',
            delay=False  # Open file immediately
        )
        file_handler.setLevel(logging.INFO)
        file_formatter = logging.Formatter(
            '%(asctime)s | %(levelname)s | %(name)s:%(funcName)s:%(lineno)d | %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        file_handler.setFormatter(file_formatter)
        
        # Override emit to force flush after each log
        original_emit = file_handler.emit
        def emit_with_flush(record):
            original_emit(record)
            file_handler.flush()
        file_handler.emit = emit_with_flush
        
        logger.addHandler(file_handler)
        logger.info(f"File logging enabled: {log_file}")
    except Exception as e:
        # Log to console if file logging fails
        logger.warning(f"File logging disabled: {e}")
    
    return logger

logger = setup_logging()

def get_logger(name: str = None) -> logging.Logger:
    """Lấy logger theo module"""
    if name:
        return logging.getLogger(f"mobifone_chatbot.{name}")
    return logger

