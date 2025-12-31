"""
配置文件
语音对话系统的所有配置参数
"""

import os
import json
from pathlib import Path
from datetime import datetime


class Config:
    """
    配置类
    集中管理所有系统配置参数和路径
    """

    # 项目根目录
    BASE_DIR = Path(__file__).parent.absolute()

    # ========== Flask基础配置 ==========
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    DEBUG = os.getenv('DEBUG', 'True').lower() == 'true'
    HOST = os.getenv('HOST', '0.0.0.0')
    PORT = int(os.getenv('PORT', 5000))

    # ========== 文件上传配置 ==========
    MAX_CONTENT_LENGTH = int(os.getenv('MAX_CONTENT_LENGTH', 50 * 1024 * 1024))  # 50MB
    ALLOWED_EXTENSIONS = set(os.getenv('ALLOWED_EXTENSIONS', 'wav,mp3,ogg,flac,m4a').split(','))

    # ========== 音频配置 ==========
    DEFAULT_SAMPLE_RATE = int(os.getenv('DEFAULT_SAMPLE_RATE', 22050))
    MAX_AUDIO_DURATION = int(os.getenv('MAX_AUDIO_DURATION', 30))  # 秒

    # ========== 文件存储路径 ==========
    PATHS = {
        'data': BASE_DIR / 'data',
        'uploads': BASE_DIR / 'audio_files' / 'uploads',
        'generated': BASE_DIR / 'audio_files' / 'generated',
        'temp': BASE_DIR / 'audio_files' / 'temp',
        'static': BASE_DIR / 'static',
        'templates': BASE_DIR / 'templates'
    }

    # ========== 数据文件路径 ==========
    DATA_FILES = {
        'keywords': BASE_DIR / 'data' / 'keywords.json',
        'voices': BASE_DIR / 'data' / 'voices.json',
        'conversations': BASE_DIR / 'data' / 'conversations.json'
    }

    # ========== 系统默认配置 ==========
    DEFAULT_KEYWORDS = {
        "你好": ["你好！", "欢迎使用语音对话系统！", "哈喽，有什么可以帮助您的？"],
        "天气": ["今天天气不错，适合出门", "阳光明媚，气温适中"],
        "时间": ["现在是系统时间，您可以查看设备上的时钟"],
        "帮助": ["我可以帮您回答关于天气、时间等问题", "请告诉我您需要什么帮助"],
        "谢谢": ["不客气！", "很高兴能帮助您", "随时为您服务"],
        "再见": ["再见，祝您有美好的一天！", "期待下次为您服务", "再会！"]
    }

    DEFAULT_VOICES = {
        'default': {
            'id': 'default',
            'name': '默认系统声音',
            'description': '系统默认的合成声音',
            'is_default': True,
            'created_at': datetime.now().isoformat(),
            'base_freq': 220,
            'harmonics': [0.3, 0.1, 0.05],
            'vibrato_depth': 0.01,
            'vibrato_rate': 5,
            'adsr': [0.05, 0.2, 0.7, 0.3]
        }
    }

    @classmethod
    def init_directories(cls):
        """
        初始化所有必要目录
        确保系统运行所需的所有目录都存在
        """
        print("=" * 60)
        print("初始化系统目录结构")
        print("=" * 60)

        # 创建所有目录
        for name, path in cls.PATHS.items():
            path.mkdir(parents=True, exist_ok=True)
            print(f"✓ 确保目录存在: {path}")

        # 初始化数据文件
        for name, file_path in cls.DATA_FILES.items():
            if not file_path.exists():
                cls._init_data_file(name)
            else:
                print(f"✓ 数据文件已存在: {file_path}")

        print("=" * 60)

    @classmethod
    def _init_data_file(cls, file_name):
        """
        初始化数据文件
        Args:
            file_name: 数据文件名称
        """
        if file_name == 'keywords':
            default_data = cls.DEFAULT_KEYWORDS
        elif file_name == 'voices':
            default_data = cls.DEFAULT_VOICES
        elif file_name == 'conversations':
            default_data = []
        else:
            return

        file_path = cls.DATA_FILES[file_name]
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                if file_name == 'conversations':
                    json.dump(default_data, f, ensure_ascii=False, indent=2)
                else:
                    json.dump(default_data, f, ensure_ascii=False, indent=2)
            print(f"✓ 初始化数据文件: {file_path}")
        except Exception as e:
            print(f"✗ 初始化数据文件失败 {file_path}: {e}")

    @classmethod
    def get_path(cls, path_name):
        """
        获取指定路径
        Args:
            path_name: 路径名称
        Returns:
            Path: 路径对象
        """
        return cls.PATHS.get(path_name)

    @classmethod
    def get_setting(cls, setting_name, default=None):
        """
        安全获取配置项
        Args:
            setting_name: 配置项名称
            default: 默认值
        Returns:
            配置值或默认值
        """
        return getattr(cls, setting_name, default)

    # ========== TTS API 配置 ==========
    TTS_PROVIDER = os.getenv('TTS_PROVIDER', 'google')  # google, azure, aws, baidu, edge

    # Google TTS 配置
    GOOGLE_TTS_LANGUAGE = os.getenv('GOOGLE_TTS_LANGUAGE', 'zh-CN')
    GOOGLE_TTS_TLD = os.getenv('GOOGLE_TTS_TLD', 'com')

    # Azure TTS 配置
    AZURE_SPEECH_KEY = os.getenv('AZURE_SPEECH_KEY', '')
    AZURE_SPEECH_REGION = os.getenv('AZURE_SPEECH_REGION', 'eastus')

    # AWS Polly 配置
    AWS_ACCESS_KEY = os.getenv('AWS_ACCESS_KEY', '')
    AWS_SECRET_KEY = os.getenv('AWS_SECRET_KEY', '')
    AWS_REGION = os.getenv('AWS_REGION', 'us-east-1')

    # 百度TTS配置
    BAIDU_APP_ID = os.getenv('BAIDU_APP_ID', '')
    BAIDU_API_KEY = os.getenv('BAIDU_API_KEY', '')
    BAIDU_SECRET_KEY = os.getenv('BAIDU_SECRET_KEY', '')

    # Edge TTS 配置
    EDGE_TTS_VOICE = os.getenv('EDGE_TTS_VOICE', 'zh-CN-XiaoxiaoNeural')

    # ========== 缓存配置 ==========
    TTS_CACHE_ENABLED = os.getenv('TTS_CACHE_ENABLED', 'True').lower() == 'true'
    TTS_CACHE_DIR = BASE_DIR / 'data' / 'tts_cache'
    TTS_CACHE_MAX_SIZE = int(os.getenv('TTS_CACHE_MAX_SIZE', '100'))  # MB
    TTS_CACHE_MAX_AGE = int(os.getenv('TTS_CACHE_MAX_AGE', '2592000'))  # 30天(秒)

    # 添加TTS缓存路径到PATHS
    PATHS['tts_cache'] = TTS_CACHE_DIR

# 创建全局配置实例
config = Config()
