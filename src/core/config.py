"""
Cấu hình ứng dụng - quản lý API keys, ngôn ngữ hỗ trợ và settings.

Hỗ trợ 2 chế độ chạy:
- Installed mode: config lưu tại %APPDATA%\\ProTranslator\\config.json
- Portable mode: config lưu cùng thư mục với .exe (file portable.flag tồn tại
  hoặc thư mục portable_data tồn tại bên cạnh .exe)
"""
import json
import os
import sys
from pathlib import Path


def _get_app_dir() -> Path:
    """
    Xác định thư mục lưu config theo chế độ chạy.

    Chế độ portable được kích hoạt khi:
    - Có file 'portable.flag' bên cạnh .exe (hoặc bên cạnh main.py khi dev)
    - Hoặc có thư mục 'portable_data' bên cạnh

    Nếu không phải portable: dùng %APPDATA%\\ProTranslator (Windows)
    hoặc ~/.config/ProTranslator (Linux/Mac)
    """
    # Xác định thư mục chứa file thực thi
    if getattr(sys, 'frozen', False):
        # Đang chạy từ file .exe đã build bằng PyInstaller
        exe_dir = Path(sys.executable).parent
    else:
        # Đang chạy từ source code (dev mode)
        exe_dir = Path(__file__).resolve().parent.parent.parent

    # Kiểm tra signal portable
    portable_flag = exe_dir / 'portable.flag'
    portable_data_dir = exe_dir / 'portable_data'

    if portable_flag.exists() or portable_data_dir.exists():
        # Chế độ portable: lưu config trong portable_data/
        portable_data_dir.mkdir(parents=True, exist_ok=True)
        return portable_data_dir

    # Chế độ installed: lưu vào AppData
    if sys.platform == 'win32':
        base = Path(os.getenv('APPDATA', Path.home()))
    else:
        base = Path.home() / '.config'
    app_dir = base / 'ProTranslator'
    app_dir.mkdir(parents=True, exist_ok=True)
    return app_dir


# Thư mục lưu config - quyết định runtime
APP_DIR = _get_app_dir()
CONFIG_FILE = APP_DIR / 'config.json'

# Flag check để UI biết đang ở mode nào (hiện badge "Portable")
IS_PORTABLE = APP_DIR.name == 'portable_data'

# Các ngôn ngữ hỗ trợ - song chiều với tiếng Việt
SUPPORTED_LANGUAGES = {
    'vi': 'Tiếng Việt',
    'en': 'English',
    'ja': '日本語 (Japanese)',
    'ko': '한국어 (Korean)',
    'fr': 'Français (French)',
    'de': 'Deutsch (German)',
    'es': 'Español (Spanish)',
    'zh': '中文 (Chinese)',
}

# Tên ngôn ngữ đầy đủ để gửi cho LLM (giúp dịch chính xác hơn)
LANGUAGE_FULL_NAMES = {
    'vi': 'Vietnamese',
    'en': 'English',
    'ja': 'Japanese',
    'ko': 'Korean',
    'fr': 'French',
    'de': 'German',
    'es': 'Spanish',
    'zh': 'Chinese (Simplified)',
}

# Các model Claude có thể dùng
AVAILABLE_MODELS = {
    'claude-opus-4-7': 'Claude Opus 4.7 (Cao cấp nhất)',
    'claude-sonnet-4-6': 'Claude Sonnet 4.6 (Cân bằng)',
    'claude-haiku-4-5-20251001': 'Claude Haiku 4.5 (Nhanh, tiết kiệm)',
}

DEFAULT_CONFIG = {
    'api_key': '',
    'model': 'claude-sonnet-4-6',
    'source_lang': 'en',
    'target_lang': 'vi',
    'tone': 'business',
    'preserve_terms': [],
    'max_chunk_size': 3000,
}


def load_config() -> dict:
    """Đọc config từ file, nếu chưa có thì dùng mặc định."""
    if CONFIG_FILE.exists():
        try:
            with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
                cfg = json.load(f)
            for k, v in DEFAULT_CONFIG.items():
                cfg.setdefault(k, v)
            return cfg
        except Exception:
            return DEFAULT_CONFIG.copy()
    return DEFAULT_CONFIG.copy()


def save_config(config: dict) -> None:
    """Lưu config xuống file."""
    with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
        json.dump(config, f, ensure_ascii=False, indent=2)


def reset_config() -> None:
    """Xóa toàn bộ config (khôi phục mặc định)."""
    if CONFIG_FILE.exists():
        CONFIG_FILE.unlink()


def get_config_path() -> str:
    """Trả về đường dẫn file config (để hiển thị trong UI)."""
    return str(CONFIG_FILE)


# Mapping văn phong sang chỉ thị cho LLM
TONE_INSTRUCTIONS = {
    'business': (
        'Use professional, formal business language. '
        'Maintain corporate tone suitable for official documents, '
        'reports, and business communications. Be clear, concise, and respectful.'
    ),
    'casual': (
        'Use natural, conversational language that is friendly and easy to understand. '
        'Avoid overly formal or technical terms unless necessary.'
    ),
    'technical': (
        'Use precise technical terminology. Preserve all technical terms, '
        'product names, and industry-specific vocabulary. Maintain accuracy over fluency.'
    ),
    'academic': (
        'Use formal academic language. Maintain scholarly tone with precise terminology. '
        'Preserve citation formats and scientific conventions.'
    ),
}
