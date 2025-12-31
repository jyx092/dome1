#!/usr/bin/env python3
"""
Python语音对话系统 - 一键安装脚本
自动创建项目结构和所有文件
"""

import os
import sys
import subprocess
import platform
from pathlib import Path


class Colors:
    """终端颜色常量"""
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'


def print_header(text):
    """打印标题"""
    print(f"\n{Colors.BLUE}{Colors.BOLD}{'=' * 60}{Colors.ENDC}")
    print(f"{Colors.BLUE}{Colors.BOLD} {text}{Colors.ENDC}")
    print(f"{Colors.BLUE}{Colors.BOLD}{'=' * 60}{Colors.ENDC}")


def print_success(text):
    """打印成功信息"""
    print(f"{Colors.GREEN}✅ {text}{Colors.ENDC}")


def print_error(text):
    """打印错误信息"""
    print(f"{Colors.RED}❌ {text}{Colors.ENDC}")


def print_info(text):
    """打印信息"""
    print(f"{Colors.BLUE}ℹ️  {text}{Colors.ENDC}")


def print_warning(text):
    """打印警告信息"""
    print(f"{Colors.YELLOW}⚠️  {text}{Colors.ENDC}")


def check_python_version():
    """检查Python版本"""
    print_header("检查Python环境")

    version = sys.version_info
    print_info(f"Python版本: {version.major}.{version.minor}.{version.micro}")

    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print_error("需要Python 3.8或更高版本")
        return False

    print_success("Python版本符合要求")
    return True


def create_project_structure():
    """创建项目目录结构"""
    print_header("创建项目目录结构")

    directories = [
        'data',
        'audio_files/uploads',
        'audio_files/generated',
        'audio_files/temp',
        'static/css',
        'static/js',
        'templates',
        'utils'
    ]

    for directory in directories:
        try:
            Path(directory).mkdir(parents=True, exist_ok=True)
            print_success(f"创建目录: {directory}")
        except Exception as e:
            print_error(f"创建目录失败 {directory}: {e}")
            return False

    return True


def create_requirements():
    """创建requirements.txt文件"""
    print_header("创建依赖配置文件")

    requirements_content = """Flask==2.3.0
flask-cors==4.0.0
numpy==1.24.3
pydub==0.25.1
simpleaudio==1.0.4
requests==2.31.0
Werkzeug==2.3.0
python-dotenv==1.0.0
"""

    try:
        with open('requirements.txt', 'w', encoding='utf-8') as f:
            f.write(requirements_content)
        print_success("创建文件: requirements.txt")
        return True
    except Exception as e:
        print_error(f"创建requirements.txt失败: {e}")
        return False


def create_env_example():
    """创建环境变量示例文件"""
    print_header("创建环境配置文件")

    env_content = """# 语音对话系统 - 环境配置
# 复制此文件为 .env 并修改配置

# Flask配置
FLASK_APP=app.py
FLASK_ENV=development
SECRET_KEY=your-secret-key-change-this-in-production

# 服务器配置
HOST=0.0.0.0
PORT=5000
DEBUG=True

# 音频配置
DEFAULT_SAMPLE_RATE=22050
MAX_AUDIO_DURATION=30
MAX_CONTENT_LENGTH=52428800  # 50MB

# 文件上传配置
ALLOWED_EXTENSIONS=wav,mp3,ogg,flac,m4a
"""

    try:
        with open('.env.example', 'w', encoding='utf-8') as f:
            f.write(env_content)
        print_success("创建文件: .env.example")
        print_info("请复制 .env.example 为 .env 并修改配置")
        return True
    except Exception as e:
        print_error(f"创建.env.example失败: {e}")
        return False


def create_config():
    """创建config.py配置文件"""
    print_header("创建配置文件")

    config_content = '''"""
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


# 创建全局配置实例
config = Config()
'''

    try:
        with open('config.py', 'w', encoding='utf-8') as f:
            f.write(config_content)
        print_success("创建文件: config.py")
        return True
    except Exception as e:
        print_error(f"创建config.py失败: {e}")
        return False


def create_file_manager():
    """创建文件管理器"""
    print_header("创建文件管理器")

    file_manager_content = '''"""
文件管理器
处理音频文件的上传、验证、存储和清理
"""

import os
import uuid
import time
import wave
import struct
from pathlib import Path
from werkzeug.utils import secure_filename
from config import config


class FileManager:
    """
    文件管理类
    提供音频文件相关的所有操作功能
    """

    @staticmethod
    def allowed_file(filename):
        """
        检查文件扩展名是否允许
        Args:
            filename: 文件名
        Returns:
            bool: 是否允许上传
        """
        if '.' not in filename:
            return False

        # 获取文件扩展名并转换为小写
        ext = filename.rsplit('.', 1)[1].lower()
        return ext in config.ALLOWED_EXTENSIONS

    @staticmethod
    def generate_unique_filename(original_filename):
        """
        生成唯一的文件名，避免文件名冲突
        Args:
            original_filename: 原始文件名
        Returns:
            str: 唯一的新文件名
        """
        # 使用secure_filename确保文件名安全
        base_name = secure_filename(original_filename)

        # 如果没有扩展名，添加.wav扩展名
        if '.' not in base_name:
            base_name += '.wav'

        # 生成唯一标识符和时间戳
        unique_id = str(uuid.uuid4())[:8]  # 使用UUID前8位
        timestamp = int(time.time())  # 当前时间戳

        # 构建新文件名：原始名_唯一ID_时间戳.扩展名
        name, ext = os.path.splitext(base_name)
        new_filename = f"{name}_{unique_id}_{timestamp}{ext}"

        return new_filename

    @staticmethod
    def save_uploaded_file(file, target_dir='uploads'):
        """
        保存上传的文件到指定目录
        Args:
            file: Flask文件对象
            target_dir: 目标目录 (uploads, generated, temp)
        Returns:
            tuple: (文件路径, 错误信息)
        """
        # 验证文件是否为空
        if not file or file.filename == '':
            return None, "没有选择文件"

        # 验证文件类型
        if not FileManager.allowed_file(file.filename):
            allowed = ', '.join(config.ALLOWED_EXTENSIONS)
            return None, f"不支持的文件类型。支持的类型: {allowed}"

        try:
            # 生成唯一文件名
            filename = FileManager.generate_unique_filename(file.filename)

            # 确定保存路径
            if target_dir == 'uploads':
                save_path = config.PATHS['uploads'] / filename
            elif target_dir == 'generated':
                save_path = config.PATHS['generated'] / filename
            else:
                save_path = config.PATHS['temp'] / filename

            # 确保目标目录存在
            save_path.parent.mkdir(parents=True, exist_ok=True)

            # 保存文件
            file.save(str(save_path))

            # 验证文件是否保存成功
            if save_path.exists() and save_path.stat().st_size > 0:
                print(f"✓ 文件保存成功: {save_path}")
                return str(save_path), None
            else:
                return None, "文件保存失败，文件大小异常"

        except Exception as e:
            print(f"✗ 文件保存错误: {e}")
            return None, f"文件保存错误: {str(e)}"

    @staticmethod
    def delete_file(file_path):
        """
        删除指定的文件
        Args:
            file_path: 文件路径
        Returns:
            tuple: (是否成功, 错误信息)
        """
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
                print(f"✓ 文件删除成功: {file_path}")
                return True, None
            return False, "文件不存在"
        except Exception as e:
            print(f"✗ 删除文件失败: {e}")
            return False, f"删除文件失败: {str(e)}"

    @staticmethod
    def get_file_info(file_path):
        """
        获取文件的基本信息
        Args:
            file_path: 文件路径
        Returns:
            dict: 文件信息字典
        """
        try:
            if not os.path.exists(file_path):
                return None

            stats = os.stat(file_path)
            return {
                'size': stats.st_size,           # 文件大小（字节）
                'created': stats.st_ctime,       # 创建时间
                'modified': stats.st_mtime,      # 修改时间
                'is_file': os.path.isfile(file_path)
            }
        except Exception as e:
            print(f"✗ 获取文件信息失败: {e}")
            return None

    @staticmethod
    def get_audio_duration(file_path):
        """
        获取音频文件的时长（秒）
        支持WAV、MP3、OGG、FLAC等格式
        Args:
            file_path: 音频文件路径
        Returns:
            float: 音频时长（秒）
        """
        try:
            if not os.path.exists(file_path):
                print(f"✗ 音频文件不存在: {file_path}")
                return 0.0

            # 获取文件扩展名
            _, ext = os.path.splitext(file_path)
            ext = ext.lower()

            # 1. 尝试使用wave模块读取WAV文件
            if ext == '.wav':
                try:
                    with wave.open(file_path, 'rb') as wav_file:
                        frames = wav_file.getnframes()
                        rate = wav_file.getframerate()
                        duration = frames / float(rate)
                        print(f"✓ WAV音频时长: {duration:.2f}秒")
                        return duration
                except Exception as e:
                    print(f"✗ 读取WAV文件失败: {e}")

            # 2. 尝试使用pydub（如果已安装）
            try:
                from pydub import AudioSegment
                audio = AudioSegment.from_file(file_path)
                duration = len(audio) / 1000.0  # 转换为秒
                print(f"✓ 使用pydub获取音频时长: {duration:.2f}秒")
                return duration
            except ImportError:
                print("⚠️ pydub未安装，无法准确获取非WAV格式的音频时长")
            except Exception as e:
                print(f"✗ 使用pydub读取音频失败: {e}")

            # 3. 简单估算：基于文件大小（对于16位单声道WAV文件）
            # 公式：文件大小（字节）= 采样率 × 声道数 × (位深度/8) × 时长
            try:
                file_size = os.path.getsize(file_path)
                # 假设是16位（2字节）、单声道、采样率22050
                estimated_duration = file_size / (22050 * 1 * 2)
                print(f"⚠️ 使用估算方法获取音频时长: {estimated_duration:.2f}秒")
                return estimated_duration
            except Exception as e:
                print(f"✗ 估算音频时长失败: {e}")

            return 0.0

        except Exception as e:
            print(f"✗ 获取音频时长失败: {e}")
            return 0.0

    @staticmethod
    def cleanup_temp_files(max_age_seconds=3600):
        """
        清理临时文件，避免磁盘空间被占用
        Args:
            max_age_seconds: 文件最大保留时间（秒），默认1小时
        """
        temp_dir = config.PATHS['temp']
        if not temp_dir.exists():
            return

        current_time = time.time()
        deleted_count = 0

        # 遍历临时目录中的所有文件
        for file in temp_dir.iterdir():
            if file.is_file():
                file_age = current_time - file.stat().st_mtime
                if file_age > max_age_seconds:
                    try:
                        file.unlink()
                        deleted_count += 1
                    except Exception as e:
                        print(f"✗ 清理文件失败 {file}: {e}")

        if deleted_count > 0:
            print(f"✓ 清理了 {deleted_count} 个临时文件")


# 创建全局文件管理器实例
file_manager = FileManager()
'''

    try:
        with open('utils/file_manager.py', 'w', encoding='utf-8') as f:
            f.write(file_manager_content)
        print_success("创建文件: utils/file_manager.py")
        return True
    except Exception as e:
        print_error(f"创建file_manager.py失败: {e}")
        return False


def create_audio_generator():
    """创建音频生成器"""
    print_header("创建音频生成器")

    audio_generator_content = '''"""
音频生成器
将文本转换为自然语音音频
"""

import os
import base64
import numpy as np
import wave
import json
import math
from datetime import datetime
from pathlib import Path
from config import config


class AudioGenerator:
    """
    音频生成器类
    使用算法合成自然语音，支持多种声音配置
    """

    def __init__(self):
        """
        初始化音频生成器
        """
        self.sample_rate = config.DEFAULT_SAMPLE_RATE
        self.voice_profiles = self._load_voice_profiles()

    def _load_voice_profiles(self):
        """
        从配置文件加载声音配置
        Returns:
            dict: 声音配置字典
        """
        try:
            voices_file = config.DATA_FILES['voices']
            if voices_file.exists():
                with open(voices_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except Exception as e:
            print(f"✗ 加载声音配置文件失败: {e}")

        # 返回默认配置
        return {
            'default': {
                'id': 'default',
                'name': '默认系统声音',
                'base_freq': 220,
                'harmonics': [0.3, 0.1, 0.05],
                'vibrato_depth': 0.01,
                'vibrato_rate': 5,
                'adsr': [0.05, 0.2, 0.7, 0.3]
            }
        }

    def generate_from_text(self, text, voice_id='default'):
        """
        从文本生成音频文件
        Args:
            text: 要转换为语音的文本
            voice_id: 声音配置ID
        Returns:
            tuple: (音频文件路径, 错误信息)
        """
        try:
            # 验证输入参数
            if not text or len(text.strip()) == 0:
                return None, "文本内容为空"

            # 验证声音ID是否存在
            if voice_id not in self.voice_profiles:
                print(f"⚠️ 声音ID '{voice_id}' 不存在，使用默认声音")
                voice_id = 'default'

            # 获取声音配置
            voice_profile = self.voice_profiles[voice_id]

            # 生成唯一文件名
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"generated_{voice_id}_{timestamp}.wav"
            output_path = config.PATHS['generated'] / filename

            print(f"🎵 开始生成音频: '{text[:50]}...' (声音: {voice_id})")

            # 生成音频数据
            audio_data = self._create_natural_audio(text, voice_profile)

            if audio_data is None or len(audio_data) == 0:
                return None, "无法生成音频数据"

            # 保存为WAV文件
            self._save_wav(str(output_path), audio_data)

            # 验证文件是否生成成功
            if output_path.exists() and output_path.stat().st_size > 1024:
                print(f"✓ 音频文件生成成功: {output_path}")
                return str(output_path), None
            else:
                return None, "音频文件生成失败，文件大小异常"

        except Exception as e:
            print(f"✗ 音频生成错误: {e}")
            return None, f"音频生成错误: {str(e)}"

    def _create_natural_audio(self, text, voice_profile):
        """
        使用算法创建自然的音频数据
        Args:
            text: 输入文本
            voice_profile: 声音配置参数
        Returns:
            np.array: 音频数据数组
        """
        try:
            # 1. 计算音频时长
            duration = self._calculate_duration(text)

            # 2. 生成时间序列
            t = np.linspace(0, duration, int(self.sample_rate * duration), False)

            # 3. 获取声音参数
            base_freq = voice_profile.get('base_freq', 220)
            harmonics = voice_profile.get('harmonics', [0.3, 0.1, 0.05])
            vibrato_depth = voice_profile.get('vibrato_depth', 0.01)
            vibrato_rate = voice_profile.get('vibrato_rate', 5)
            adsr = voice_profile.get('adsr', [0.05, 0.2, 0.7, 0.3])

            # 4. 初始化音频数据
            audio = np.zeros_like(t, dtype=np.float32)

            # 5. 添加颤音效果（模拟人声的轻微音高变化）
            vibrato = 1.0 + vibrato_depth * np.sin(2 * np.pi * vibrato_rate * t)
            freq_variation = base_freq * vibrato

            # 6. 主频率波（基波）
            audio += 0.7 * np.sin(2 * np.pi * freq_variation * t)

            # 7. 添加谐波（使声音更丰富自然）
            for i, amp in enumerate(harmonics, start=2):
                if amp > 0:
                    harmonic_freq = freq_variation * i
                    audio += amp * np.sin(2 * np.pi * harmonic_freq * t)

            # 8. 应用ADSR包络（模拟声音的起落）
            audio = self._apply_adsr_envelope(audio, adsr)

            # 9. 低通滤波（减少高频杂音）
            audio = self._simple_lowpass_filter(audio, cutoff_freq=4000)

            # 10. 归一化音频（确保音量适中）
            audio = self._normalize_audio(audio)

            return audio

        except Exception as e:
            print(f"✗ 创建音频数据失败: {e}")
            # 返回简单音频作为后备
            return self._create_backup_audio(text)

    def _calculate_duration(self, text):
        """
        根据文本长度计算合理的音频时长
        Args:
            text: 输入文本
        Returns:
            float: 音频时长（秒）
        """
        # 计算文本字符数（支持中英文）
        char_count = len(text.strip())

        # 基于阅读速度计算时长（中文约每秒4字，英文约每秒3词）
        # 这里简化处理，每个字符0.2秒
        base_duration = char_count * 0.2

        # 限制在合理范围内（0.8秒到5秒之间）
        return max(0.8, min(base_duration, 5.0))

    def _apply_adsr_envelope(self, audio, adsr):
        """
        应用ADSR包络（Attack-Decay-Sustain-Release）
        模拟真实声音的起落过程
        Args:
            audio: 原始音频数据
            adsr: [攻击时间比例, 衰减时间比例, 持续音量, 释放时间比例]
        Returns:
            np.array: 应用包络后的音频
        """
        attack, decay, sustain, release = adsr

        total_samples = len(audio)
        attack_samples = int(total_samples * attack)
        decay_samples = int(total_samples * decay)
        release_samples = int(total_samples * release)
        sustain_samples = total_samples - attack_samples - decay_samples - release_samples

        # 确保所有时间段都是非负的
        sustain_samples = max(0, sustain_samples)

        envelope = np.ones(total_samples, dtype=np.float32)

        # 攻击段：线性上升到1
        if attack_samples > 0:
            envelope[:attack_samples] = np.linspace(0, 1, attack_samples)

        # 衰减段：指数衰减到持续电平
        if decay_samples > 0:
            decay_start = attack_samples
            decay_end = decay_start + decay_samples
            decay_env = np.exp(-np.linspace(0, 3, decay_samples)) * (1 - sustain) + sustain
            envelope[decay_start:decay_end] = decay_env

        # 持续段：保持电平
        if sustain_samples > 0:
            sustain_start = attack_samples + decay_samples
            sustain_end = sustain_start + sustain_samples
            envelope[sustain_start:sustain_end] = sustain

        # 释放段：指数衰减到0
        if release_samples > 0:
            release_start = total_samples - release_samples
            release_env = np.exp(-np.linspace(0, 3, release_samples)) * sustain
            envelope[release_start:] = release_env

        return audio * envelope

    def _simple_lowpass_filter(self, audio, cutoff_freq):
        """
        应用简单的低通滤波器，减少高频杂音
        Args:
            audio: 原始音频
            cutoff_freq: 截止频率（Hz）
        Returns:
            np.array: 滤波后的音频
        """
        # 计算滤波器大小
        filter_size = int(self.sample_rate / cutoff_freq)
        if filter_size > 1:
            # 使用汉宁窗创建滤波器
            window = np.hanning(filter_size)
            window = window / np.sum(window)  # 归一化
            # 使用卷积应用滤波器
            return np.convolve(audio, window, mode='same')
        return audio

    def _normalize_audio(self, audio):
        """
        归一化音频到[-0.8, 0.8]范围，避免爆音
        Args:
            audio: 原始音频数据
        Returns:
            np.array: 归一化后的音频
        """
        max_val = np.max(np.abs(audio))
        if max_val > 0:
            # 归一化到80%音量避免爆音
            return audio / max_val * 0.8
        return audio

    def _create_backup_audio(self, text):
        """
        创建简单的后备音频（当主算法失败时使用）
        Args:
            text: 输入文本
        Returns:
            np.array: 简单音频数据
        """
        duration = self._calculate_duration(text)
        t = np.linspace(0, duration, int(self.sample_rate * duration), False)

        # 简单正弦波
        audio = 0.5 * np.sin(2 * np.pi * 220 * t)

        # 简单包络（淡入淡出）
        attack_samples = int(self.sample_rate * 0.05)
        release_samples = int(self.sample_rate * 0.1)

        if attack_samples > 0:
            audio[:attack_samples] *= np.linspace(0, 1, attack_samples)

        if release_samples > 0 and len(audio) > release_samples:
            audio[-release_samples:] *= np.linspace(1, 0, release_samples)

        return audio

    def _save_wav(self, filepath, audio_data):
        """
        将音频数据保存为WAV文件
        Args:
            filepath: 文件保存路径
            audio_data: 音频数据数组
        """
        try:
            # 确保目录存在
            output_dir = Path(filepath).parent
            output_dir.mkdir(parents=True, exist_ok=True)

            # 确保音频数据是float32类型
            if audio_data.dtype != np.float32:
                audio_data = audio_data.astype(np.float32)

            # 转换为16位整数（WAV标准格式）
            audio_int16 = (audio_data * 32767).astype(np.int16)

            # 写入WAV文件
            with wave.open(filepath, 'wb') as wav_file:
                wav_file.setnchannels(1)      # 单声道
                wav_file.setsampwidth(2)      # 16位 = 2字节
                wav_file.setframerate(self.sample_rate)  # 采样率
                wav_file.writeframes(audio_int16.tobytes())

            print(f"✓ 音频文件已保存: {filepath}")

        except Exception as e:
            print(f"✗ 保存WAV文件失败: {e}")
            raise

    def audio_to_base64(self, audio_path):
        """
        将音频文件转换为base64字符串，用于网络传输
        Args:
            audio_path: 音频文件路径
        Returns:
            str: base64编码的音频数据
        """
        try:
            if not os.path.exists(audio_path):
                print(f"✗ 音频文件不存在: {audio_path}")
                return None

            with open(audio_path, 'rb') as f:
                audio_bytes = f.read()

            # 验证文件大小
            if len(audio_bytes) < 1024:
                print(f"⚠️ 音频文件过小: {len(audio_bytes)}字节")
                return None

            return base64.b64encode(audio_bytes).decode('utf-8')
        except Exception as e:
            print(f"✗ 音频转base64失败: {e}")
            return None

    def get_available_voices(self):
        """
        获取所有可用的声音配置
        Returns:
            list: 声音配置列表
        """
        return [
            {
                'id': voice_id,
                'name': voice_data.get('name', '未命名'),
                'description': voice_data.get('description', ''),
                'is_default': voice_data.get('is_default', False),
                'base_freq': voice_data.get('base_freq', 220)
            }
            for voice_id, voice_data in self.voice_profiles.items()
        ]

    def set_default_voice(self, voice_id):
        """
        设置默认声音配置
        Args:
            voice_id: 声音ID
        Returns:
            bool: 是否成功
        """
        try:
            if voice_id not in self.voice_profiles:
                return False

            # 更新所有声音的is_default标志
            for v_id in self.voice_profiles:
                self.voice_profiles[v_id]['is_default'] = (v_id == voice_id)

            # 保存到配置文件
            voices_file = config.DATA_FILES['voices']
            with open(voices_file, 'w', encoding='utf-8') as f:
                json.dump(self.voice_profiles, f, ensure_ascii=False, indent=2)

            print(f"✓ 已将声音 '{voice_id}' 设为默认")
            return True

        except Exception as e:
            print(f"✗ 设置默认声音失败: {e}")
            return False


# 创建全局音频生成器实例
audio_generator = AudioGenerator()
'''

    try:
        with open('utils/audio_generator.py', 'w', encoding='utf-8') as f:
            f.write(audio_generator_content)
        print_success("创建文件: utils/audio_generator.py")
        return True
    except Exception as e:
        print_error(f"创建audio_generator.py失败: {e}")
        return False


def create_keyword_matcher():
    """创建关键词匹配器"""
    print_header("创建关键词匹配器")

    keyword_matcher_content = '''"""
关键词匹配器
管理和匹配关键词与回复
"""

import json
import random
import re
from pathlib import Path
from config import config


class KeywordMatcher:
    """
    关键词匹配器类
    管理关键词库和智能回复匹配
    """

    def __init__(self):
        """
        初始化关键词匹配器
        """
        self.keywords = {}
        self.load_keywords()

    def load_keywords(self):
        """
        从JSON文件加载关键词库
        """
        try:
            keywords_file = config.DATA_FILES['keywords']

            if keywords_file.exists():
                with open(keywords_file, 'r', encoding='utf-8') as f:
                    self.keywords = json.load(f)
                print(f"✓ 加载了 {len(self.keywords)} 个关键词")
            else:
                # 使用默认关键词
                self.keywords = config.DEFAULT_KEYWORDS
                self.save_keywords()
                print("✓ 使用默认关键词库")

        except Exception as e:
            print(f"✗ 加载关键词失败: {e}")
            self.keywords = {}

    def save_keywords(self):
        """
        保存关键词库到JSON文件
        Returns:
            bool: 是否保存成功
        """
        try:
            keywords_file = config.DATA_FILES['keywords']
            with open(keywords_file, 'w', encoding='utf-8') as f:
                json.dump(self.keywords, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"✗ 保存关键词失败: {e}")
            return False

    def add_keyword(self, keyword, responses):
        """
        添加新的关键词
        Args:
            keyword: 关键词
            responses: 回复列表
        Returns:
            bool: 是否添加成功
        """
        # 验证输入参数
        if not keyword or not responses:
            print("✗ 关键词和回复都不能为空")
            return False

        # 标准化关键词（小写，去除空格）
        normalized_keyword = keyword.lower().strip()

        # 检查关键词是否已存在
        if normalized_keyword in self.keywords:
            print(f"⚠️ 关键词已存在: {normalized_keyword}")
            return False

        # 确保responses是列表格式
        if isinstance(responses, str):
            responses = [responses]

        # 添加关键词到内存
        self.keywords[normalized_keyword] = responses

        # 保存到文件
        success = self.save_keywords()
        if success:
            print(f"✓ 关键词添加成功: {normalized_keyword}")

        return success

    def update_keyword(self, keyword, responses):
        """
        更新已有关键词的回复
        Args:
            keyword: 关键词
            responses: 新的回复列表
        Returns:
            bool: 是否更新成功
        """
        normalized_keyword = keyword.lower().strip()

        if normalized_keyword in self.keywords:
            self.keywords[normalized_keyword] = responses
            return self.save_keywords()

        return False

    def delete_keyword(self, keyword):
        """
        删除关键词
        Args:
            keyword: 要删除的关键词
        Returns:
            bool: 是否删除成功
        """
        normalized_keyword = keyword.lower().strip()

        if normalized_keyword in self.keywords:
            del self.keywords[normalized_keyword]
            success = self.save_keywords()
            if success:
                print(f"✓ 关键词删除成功: {normalized_keyword}")
            return success

        return False

    def find_best_match(self, text):
        """
        在文本中查找最佳匹配的关键词
        Args:
            text: 输入文本
        Returns:
            dict: 匹配结果，包含关键词、回复和匹配分数
        """
        if not text or not isinstance(text, str):
            return None

        text_lower = text.lower().strip()
        best_match = None
        best_score = 0

        # 遍历所有关键词，寻找最佳匹配
        for keyword, responses in self.keywords.items():
            # 检查关键词是否在文本中
            if keyword in text_lower:
                # 计算匹配分数（综合考虑多个因素）
                score = self._calculate_match_score(text_lower, keyword)

                # 选择分数最高的匹配
                if score > best_score:
                    best_score = score
                    best_match = {
                        'keyword': keyword,
                        'responses': responses,
                        'score': score
                    }

        return best_match

    def _calculate_match_score(self, text, keyword):
        """
        计算关键词匹配分数
        分数越高，匹配度越好
        Args:
            text: 输入文本
            keyword: 关键词
        Returns:
            int: 匹配分数
        """
        score = 0

        # 1. 关键词长度权重（长关键词更重要）
        score += len(keyword) * 10

        # 2. 精确匹配加分
        if text == keyword:
            score += 50  # 完全匹配
        elif text.startswith(keyword):
            score += 20  # 开头匹配
        elif text.endswith(keyword):
            score += 10  # 结尾匹配

        # 3. 位置权重（开头的关键词更重要）
        position = text.find(keyword)
        if position == 0:
            score += 30  # 在文本开头
        elif position < len(text) * 0.3:  # 前30%
            score += 15  # 在文本前部

        return score

    def get_response(self, text):
        """
        获取对输入文本的回复
        Args:
            text: 输入文本
        Returns:
            dict: 回复信息
        """
        # 查找最佳匹配
        match = self.find_best_match(text)

        if match:
            # 随机选择一个回复（增加多样性）
            response_text = random.choice(match['responses'])

            return {
                'success': True,
                'keyword': match['keyword'],
                'response': response_text,
                'matched': True,
                'score': match['score']
            }
        else:
            # 没有匹配的默认回复
            return {
                'success': True,
                'keyword': None,
                'response': f"我听到您说：{text}。我会继续学习更多回答！",
                'matched': False,
                'score': 0
            }

    def get_all_keywords(self):
        """
        获取所有关键词的详细信息
        Returns:
            list: 关键词列表
        """
        return [
            {
                'keyword': keyword,
                'responses': responses,
                'count': len(responses)
            }
            for keyword, responses in self.keywords.items()
        ]

    def get_keyword_count(self):
        """
        获取关键词数量
        Returns:
            int: 关键词数量
        """
        return len(self.keywords)

    def search_keywords(self, search_term):
        """
        搜索关键词
        Args:
            search_term: 搜索词
        Returns:
            list: 搜索结果
        """
        search_term = search_term.lower().strip()
        results = []

        for keyword, responses in self.keywords.items():
            if search_term in keyword.lower():
                results.append({
                    'keyword': keyword,
                    'responses': responses,
                    'count': len(responses)
                })

        return results


# 创建全局关键词匹配器实例
keyword_matcher = KeywordMatcher()
'''

    try:
        with open('utils/keyword_matcher.py', 'w', encoding='utf-8') as f:
            f.write(keyword_matcher_content)
        print_success("创建文件: utils/keyword_matcher.py")
        return True
    except Exception as e:
        print_error(f"创建keyword_matcher.py失败: {e}")
        return False


def create_utils_init():
    """创建utils包初始化文件"""
    print_header("创建工具模块包")

    init_content = '''"""
工具模块包
语音对话系统的核心工具模块
"""

from .file_manager import FileManager, file_manager
from .audio_generator import AudioGenerator, audio_generator
from .keyword_matcher import KeywordMatcher, keyword_matcher

__all__ = [
    'FileManager',
    'file_manager',
    'AudioGenerator',
    'audio_generator',
    'KeywordMatcher',
    'keyword_matcher'
]
'''

    try:
        with open('utils/__init__.py', 'w', encoding='utf-8') as f:
            f.write(init_content)
        print_success("创建文件: utils/__init__.py")
        return True
    except Exception as e:
        print_error(f"创建utils/__init__.py失败: {e}")
        return False


def create_app():
    """创建主应用文件"""
    print_header("创建主应用")

    app_content = '''"""
语音对话系统 - 主应用
Python语音对话系统的Flask应用入口
"""

import os
import json
import base64
from datetime import datetime
from pathlib import Path

from flask import Flask, render_template, request, jsonify, send_file
from flask_cors import CORS

# 导入配置和工具模块
from config import config
from utils.file_manager import FileManager
from utils.audio_generator import AudioGenerator
from utils.keyword_matcher import KeywordMatcher

# ========== Flask应用初始化 ==========
app = Flask(__name__)

# 应用配置
app.config['SECRET_KEY'] = config.SECRET_KEY
app.config['MAX_CONTENT_LENGTH'] = config.MAX_CONTENT_LENGTH

# 启用CORS（跨域资源共享）
CORS(app)

# 初始化工具类实例
file_manager = FileManager()
audio_generator = AudioGenerator()
keyword_matcher = KeywordMatcher()


# ========== 数据管理函数 ==========

def load_voices():
    """
    从文件加载声音配置数据
    Returns:
        dict: 声音配置字典
    """
    try:
        voices_file = config.DATA_FILES['voices']
        if voices_file.exists():
            with open(voices_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {}
    except Exception as e:
        print(f"✗ 加载声音配置失败: {e}")
        return {}


def save_voices(voices_data):
    """
    保存声音配置数据到文件
    Args:
        voices_data: 声音数据字典
    Returns:
        bool: 是否保存成功
    """
    try:
        voices_file = config.DATA_FILES['voices']
        with open(voices_file, 'w', encoding='utf-8') as f:
            json.dump(voices_data, f, ensure_ascii=False, indent=2)
        return True
    except Exception as e:
        print(f"✗ 保存声音配置失败: {e}")
        return False


def load_conversations():
    """
    加载对话记录
    Returns:
        list: 对话记录列表
    """
    try:
        conversations_file = config.DATA_FILES['conversations']
        if conversations_file.exists():
            with open(conversations_file, 'r', encoding='utf-8') as f:
                conversations = json.load(f)
                # 向后兼容：确保每个对话都有voice_id字段
                for conv in conversations:
                    if 'voice_id' not in conv:
                        conv['voice_id'] = 'default'
                return conversations
        return []
    except Exception as e:
        print(f"✗ 加载对话记录失败: {e}")
        return []


def save_conversation(input_text, response_text, keyword=None, 
                      audio_path=None, voice_id='default'):
    """
    保存对话记录到文件
    Args:
        input_text: 用户输入的文本
        response_text: 系统回复的文本
        keyword: 匹配到的关键词
        audio_path: 音频文件路径
        voice_id: 使用的声音ID
    Returns:
        bool: 是否保存成功
    """
    try:
        conversations = load_conversations()

        # 创建新的对话记录
        conversation = {
            'id': len(conversations) + 1,
            'timestamp': datetime.now().isoformat(),
            'input': input_text,
            'response': response_text,
            'keyword': keyword,
            'voice_id': voice_id,
            'has_audio': audio_path is not None
        }

        # 添加到对话列表
        conversations.append(conversation)

        # 只保留最近100条记录（避免文件过大）
        if len(conversations) > 100:
            conversations = conversations[-100:]

        # 保存到文件
        conversations_file = config.DATA_FILES['conversations']
        with open(conversations_file, 'w', encoding='utf-8') as f:
            json.dump(conversations, f, ensure_ascii=False, indent=2)

        return True
    except Exception as e:
        print(f"✗ 保存对话记录失败: {e}")
        return False


# ========== 页面路由 ==========

@app.route('/')
def index():
    """
    主页面路由
    返回用户交互界面
    Returns:
        HTML: 用户界面
    """
    return render_template('index.html')


@app.route('/admin')
def admin():
    """
    管理后台路由
    返回系统管理界面
    Returns:
        HTML: 管理后台界面
    """
    return render_template('admin.html')


# ========== API接口 ==========

@app.route('/api/health', methods=['GET'])
def api_health():
    """
    健康检查接口
    用于监控系统运行状态
    Returns:
        JSON: 系统状态信息
    """
    return jsonify({
        'success': True,
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'version': '2.0.0',
        'system': 'Python语音对话系统'
    })


@app.route('/api/process', methods=['POST'])
def api_process():
    """
    处理文本并生成语音回复
    请求格式: JSON
    {
        "text": "用户输入的文本",
        "voice_id": "声音ID（可选，默认为default）"
    }

    返回格式: JSON
    {
        "success": true/false,
        "keyword": "匹配的关键词",
        "response": "回复文本",
        "audio": "base64编码的音频数据",
        "voice_id": "使用的声音ID"
    }
    """
    try:
        # 1. 获取并验证请求数据
        data = request.json
        if not data:
            return jsonify({
                'success': False,
                'error': '无效的请求数据',
                'message': '请提供JSON格式的数据'
            })

        text = data.get('text', '').strip()
        voice_id = data.get('voice_id', 'default').strip()

        if not text:
            return jsonify({
                'success': False,
                'error': '输入文本为空',
                'message': '请输入内容'
            })

        print(f"📝 处理请求: '{text}', 声音: '{voice_id}'")

        # 2. 获取关键词匹配结果
        match_result = keyword_matcher.get_response(text)
        print(f"🔤 匹配结果: {match_result.get('keyword', '无匹配')}")
        print(f"💬 回复内容: {match_result['response']}")

        # 3. 验证声音ID是否存在
        available_voices = audio_generator.get_available_voices()
        voice_exists = any(voice['id'] == voice_id for voice in available_voices)

        if not voice_exists:
            print(f"⚠️ 请求的声音 '{voice_id}' 不存在，使用默认声音")
            voice_id = 'default'

        # 4. 生成音频文件
        audio_path, audio_error = audio_generator.generate_from_text(
            match_result['response'], 
            voice_id
        )

        if audio_error:
            print(f"⚠️ 音频生成错误: {audio_error}")
        elif audio_path:
            print(f"🔊 音频生成成功: {audio_path}")

            # 检查文件是否成功生成
            if os.path.exists(audio_path):
                file_size = os.path.getsize(audio_path)
                print(f"📊 音频文件大小: {file_size}字节")

        # 5. 保存对话记录
        save_conversation(
            input_text=text,
            response_text=match_result['response'],
            keyword=match_result.get('keyword'),
            audio_path=audio_path,
            voice_id=voice_id
        )

        # 6. 准备响应数据
        response_data = {
            'success': True,
            'keyword': match_result.get('keyword'),
            'response': match_result['response'],
            'matched': match_result.get('matched', False),
            'voice_id': voice_id,
            'message': '处理成功'
        }

        # 7. 如果有音频，添加到响应
        if audio_path and not audio_error:
            audio_base64 = audio_generator.audio_to_base64(audio_path)
            if audio_base64:
                response_data['audio'] = audio_base64
                response_data['has_audio'] = True
                response_data['audio_size'] = len(audio_base64)
                print(f"✅ 音频base64长度: {len(audio_base64)}字符")
            else:
                response_data['has_audio'] = False
                response_data['message'] = '语音生成成功，但编码失败'
                print("❌ 音频base64编码失败")
        else:
            response_data['has_audio'] = False
            if audio_error:
                response_data['message'] = f'文本回复已生成，但语音生成失败: {audio_error}'
            else:
                response_data['message'] = '文本回复已生成'

        return jsonify(response_data)

    except Exception as e:
        print(f"❌ 处理请求时发生错误: {e}")
        return jsonify({
            'success': False,
            'error': '服务器内部错误',
            'message': str(e)
        })


@app.route('/api/keywords', methods=['GET'])
def api_get_keywords():
    """
    获取所有关键词
    Returns:
        JSON: 关键词列表
    """
    try:
        keywords = keyword_matcher.get_all_keywords()
        return jsonify(keywords)
    except Exception as e:
        print(f"✗ 获取关键词失败: {e}")
        return jsonify({
            'success': False,
            'error': '获取关键词失败',
            'message': str(e)
        })


@app.route('/api/add_keyword', methods=['POST'])
def api_add_keyword():
    """
    添加新的关键词
    请求格式: JSON
    {
        "keyword": "关键词",
        "responses": ["回复1", "回复2"]
    }
    Returns:
        JSON: 操作结果
    """
    try:
        data = request.json
        keyword = data.get('keyword', '').strip()
        responses = data.get('responses', [])

        if not keyword or not responses:
            return jsonify({
                'success': False,
                'error': '参数不完整',
                'message': '关键词和回复都不能为空'
            })

        # 添加关键词
        success = keyword_matcher.add_keyword(keyword, responses)

        if success:
            return jsonify({
                'success': True,
                'message': '关键词添加成功'
            })
        else:
            return jsonify({
                'success': False,
                'error': '添加失败',
                'message': '关键词可能已存在'
            })

    except Exception as e:
        print(f"✗ 添加关键词失败: {e}")
        return jsonify({
            'success': False,
            'error': '服务器内部错误',
            'message': str(e)
        })


@app.route('/api/delete_keyword/<keyword>', methods=['DELETE'])
def api_delete_keyword(keyword):
    """
    删除关键词
    Args:
        keyword: 要删除的关键词
    Returns:
        JSON: 操作结果
    """
    try:
        # URL解码（处理中文关键词）
        import urllib.parse
        keyword_decoded = urllib.parse.unquote(keyword)

        success = keyword_matcher.delete_keyword(keyword_decoded)

        if success:
            return jsonify({
                'success': True,
                'message': '关键词删除成功'
            })
        else:
            return jsonify({
                'success': False,
                'error': '删除失败',
                'message': '关键词不存在'
            })

    except Exception as e:
        print(f"✗ 删除关键词失败: {e}")
        return jsonify({
            'success': False,
            'error': '服务器内部错误',
            'message': str(e)
        })


@app.route('/api/voices', methods=['GET'])
def api_get_voices():
    """
    获取所有声音配置
    Returns:
        JSON: 声音配置列表
    """
    try:
        voices = load_voices()
        voices_list = list(voices.values())

        return jsonify({
            'success': True,
            'voices': voices_list,
            'count': len(voices_list)
        })
    except Exception as e:
        print(f"✗ 获取声音配置失败: {e}")
        return jsonify({
            'success': False,
            'error': '获取声音配置失败',
            'message': str(e)
        })


@app.route('/api/available_voices', methods=['GET'])
def api_get_available_voices():
    """
    获取可用的声音列表
    Returns:
        JSON: 可用声音列表
    """
    try:
        voices = audio_generator.get_available_voices()
        return jsonify({
            'success': True,
            'voices': voices,
            'count': len(voices)
        })
    except Exception as e:
        print(f"✗ 获取可用声音列表失败: {e}")
        return jsonify({
            'success': False,
            'error': '获取声音列表失败',
            'message': str(e)
        })


@app.route('/api/upload_voice', methods=['POST'])
def api_upload_voice():
    """
    上传声音样本文件
    请求格式: multipart/form-data
    字段:
    - audio: 音频文件
    - name: 声音名称
    - description: 描述（可选）

    Returns:
        JSON: 上传结果
    """
    try:
        # 1. 检查是否有文件上传
        if 'audio' not in request.files:
            return jsonify({
                'success': False,
                'error': '没有上传文件',
                'message': '请选择音频文件'
            })

        audio_file = request.files['audio']
        name = request.form.get('name', '未命名声音').strip()
        description = request.form.get('description', '').strip()

        if not name:
            name = '未命名声音'

        # 2. 保存上传的文件
        file_path, error_message = file_manager.save_uploaded_file(audio_file, 'uploads')

        if error_message:
            return jsonify({
                'success': False,
                'error': '文件保存失败',
                'message': error_message
            })

        # 3. 加载现有声音配置
        voices = load_voices()

        # 4. 生成新的声音ID
        voice_id = f"voice_{len(voices) + 1}"

        # 5. 计算声音特征参数
        base_freq = 200 + (len(voices) * 20)  # 每个新声音频率递增
        base_freq = min(base_freq, 400)  # 不超过400Hz

        # 6. 获取音频时长
        duration = file_manager.get_audio_duration(file_path)

        # 7. 创建声音配置
        voices[voice_id] = {
            'id': voice_id,
            'name': name,
            'description': description,
            'filename': os.path.basename(file_path),
            'filepath': file_path,
            'is_default': len(voices) == 0,  # 第一个声音设为默认
            'created_at': datetime.now().isoformat(),
            'duration': duration,
            # 声音合成参数
            'base_freq': base_freq,
            'harmonics': [0.3, 0.1, 0.05],
            'vibrato_depth': 0.01,
            'vibrato_rate': 5,
            'adsr': [0.05, 0.2, 0.7, 0.3]
        }

        # 8. 保存声音配置
        if save_voices(voices):
            return jsonify({
                'success': True,
                'voice_id': voice_id,
                'message': '声音样本上传成功',
                'voice': voices[voice_id]
            })
        else:
            return jsonify({
                'success': False,
                'error': '配置保存失败',
                'message': '文件上传成功，但配置保存失败'
            })

    except Exception as e:
        print(f"✗ 上传声音时发生错误: {e}")
        return jsonify({
            'success': False,
            'error': '服务器内部错误',
            'message': str(e)
        })


@app.route('/api/delete_voice/<voice_id>', methods=['DELETE'])
def api_delete_voice(voice_id):
    """
    删除声音配置
    Args:
        voice_id: 声音ID
    Returns:
        JSON: 操作结果
    """
    try:
        voices = load_voices()

        if voice_id in voices:
            # 获取文件路径
            filepath = voices[voice_id].get('filepath')

            # 删除音频文件
            if filepath and os.path.exists(filepath):
                file_manager.delete_file(filepath)

            # 删除配置
            del voices[voice_id]

            # 保存更新后的配置
            if save_voices(voices):
                return jsonify({
                    'success': True,
                    'message': '声音配置删除成功'
                })
            else:
                return jsonify({
                    'success': False,
                    'error': '配置保存失败',
                    'message': '文件删除成功，但配置保存失败'
                })
        else:
            return jsonify({
                'success': False,
                'error': '声音配置不存在',
                'message': f'ID为 {voice_id} 的声音配置不存在'
            })

    except Exception as e:
        print(f"✗ 删除声音配置失败: {e}")
        return jsonify({
            'success': False,
            'error': '服务器内部错误',
            'message': str(e)
        })


@app.route('/api/stats', methods=['GET'])
def api_get_stats():
    """
    获取系统统计信息
    Returns:
        JSON: 系统统计数据
    """
    try:
        # 统计音频文件数量
        uploads_dir = config.PATHS['uploads']
        generated_dir = config.PATHS['generated']

        upload_count = len(list(uploads_dir.glob('*'))) if uploads_dir.exists() else 0
        generated_count = len(list(generated_dir.glob('*'))) if generated_dir.exists() else 0

        # 获取关键词数量
        keywords = keyword_matcher.get_all_keywords()

        # 获取声音数量
        voices = load_voices()

        # 获取对话记录数量
        conversations = load_conversations()

        return jsonify({
            'success': True,
            'stats': {
                'keyword_count': len(keywords),
                'voice_count': len(voices),
                'upload_count': upload_count,
                'generated_count': generated_count,
                'audio_count': upload_count + generated_count,
                'conversation_count': len(conversations)
            }
        })
    except Exception as e:
        print(f"✗ 获取统计信息失败: {e}")
        return jsonify({
            'success': False,
            'error': '获取统计信息失败',
            'message': str(e)
        })


@app.route('/api/reload_keywords', methods=['POST'])
def api_reload_keywords():
    """
    重新加载关键词库
    Returns:
        JSON: 操作结果
    """
    try:
        keyword_matcher.load_keywords()
        return jsonify({
            'success': True,
            'message': '关键词重新加载成功'
        })
    except Exception as e:
        print(f"✗ 重新加载关键词失败: {e}")
        return jsonify({
            'success': False,
            'error': '重新加载失败',
            'message': str(e)
        })


@app.route('/api/set_default_voice', methods=['POST'])
def api_set_default_voice():
    """
    设置默认声音
    请求格式: JSON
    {
        "voice_id": "声音ID"
    }
    Returns:
        JSON: 操作结果
    """
    try:
        data = request.json
        voice_id = data.get('voice_id', '').strip()

        if not voice_id:
            return jsonify({
                'success': False,
                'error': '参数错误',
                'message': '请提供声音ID'
            })

        success = audio_generator.set_default_voice(voice_id)

        if success:
            return jsonify({
                'success': True,
                'message': f'已设置 {voice_id} 为默认声音'
            })
        else:
            return jsonify({
                'success': False,
                'error': '设置失败',
                'message': f'声音ID {voice_id} 不存在'
            })

    except Exception as e:
        print(f"✗ 设置默认声音失败: {e}")
        return jsonify({
            'success': False,
            'error': '服务器内部错误',
            'message': str(e)
        })


@app.route('/api/reset', methods=['POST'])
def api_reset_system():
    """
    重置系统（恢复默认设置）
    注意：这将清除所有自定义数据
    Returns:
        JSON: 操作结果
    """
    try:
        # 1. 重新初始化目录结构
        config.init_directories()

        # 2. 重新加载关键词库
        keyword_matcher.load_keywords()

        # 3. 重新加载声音配置
        audio_generator._load_voice_profiles()

        # 4. 清理生成的音频文件（保留上传的文件）
        generated_dir = config.PATHS['generated']
        if generated_dir.exists():
            for file in generated_dir.glob('*'):
                try:
                    file.unlink()
                except:
                    pass

        return jsonify({
            'success': True,
            'message': '系统重置成功'
        })
    except Exception as e:
        print(f"✗ 重置系统失败: {e}")
        return jsonify({
            'success': False,
            'error': '重置失败',
            'message': str(e)
        })


# ========== 静态文件服务 ==========

@app.route('/audio/<path:filename>')
def serve_audio(filename):
    """
    提供音频文件访问
    Args:
        filename: 音频文件名
    Returns:
        音频文件或错误响应
    """
    try:
        # 安全检查：防止目录遍历攻击
        if '..' in filename or filename.startswith('/'):
            return jsonify({
                'success': False,
                'error': '非法文件名'
            }), 400

        audio_path = config.PATHS['generated'] / filename
        if audio_path.exists() and audio_path.is_file():
            return send_file(str(audio_path))
        else:
            return jsonify({
                'success': False,
                'error': '文件不存在'
            }), 404
    except Exception as e:
        return jsonify({
            'success': False,
            'error': '文件访问错误',
            'message': str(e)
        }), 500


# ========== 错误处理 ==========

@app.errorhandler(404)
def not_found(error):
    """
    处理404错误（页面未找到）
    Args:
        error: 错误对象
    Returns:
        JSON: 错误响应
    """
    return jsonify({
        'success': False,
        'error': '页面未找到',
        'message': '请求的资源不存在'
    }), 404


@app.errorhandler(500)
def internal_error(error):
    """
    处理500错误（服务器内部错误）
    Args:
        error: 错误对象
    Returns:
        JSON: 错误响应
    """
    return jsonify({
        'success': False,
        'error': '服务器内部错误',
        'message': '服务器处理请求时发生错误'
    }), 500


# ========== 应用初始化 ==========

def init_application():
    """
    初始化应用程序
    在启动服务器前执行必要的初始化操作
    """
    print("=" * 60)
    print("Python语音对话系统 v2.0.0")
    print("=" * 60)

    # 1. 初始化目录结构
    config.init_directories()

    # 2. 加载关键词库
    keyword_matcher.load_keywords()

    # 3. 打印系统信息
    print("✓ 应用初始化完成")
    print(f"✓ 监听地址: {config.HOST}:{config.PORT}")
    print(f"✓ 调试模式: {config.DEBUG}")
    print("=" * 60)


# ========== 主程序入口 ==========

if __name__ == '__main__':
    # 初始化应用
    init_application()

    # 启动Flask开发服务器
    print(f"🚀 启动服务器: http://{config.HOST}:{config.PORT}")
    print("📱 主界面: http://localhost:5000")
    print("⚙️  管理后台: http://localhost:5000/admin")
    print("🩺 健康检查: http://localhost:5000/api/health")
    print("=" * 60)
    print("按 Ctrl+C 停止服务器")

    # 运行Flask应用
    app.run(
        host=config.HOST,
        port=config.PORT,
        debug=config.DEBUG
    )
'''

    try:
        with open('app.py', 'w', encoding='utf-8') as f:
            f.write(app_content)
        print_success("创建文件: app.py")
        return True
    except Exception as e:
        print_error(f"创建app.py失败: {e}")
        return False


def create_run_script():
    """创建运行脚本"""
    print_header("创建运行脚本")

    run_content = '''#!/usr/bin/env python3
"""
语音对话系统 - 运行脚本
简化系统启动过程，提供更好的用户体验
"""

import sys
import os
from pathlib import Path


def check_environment():
    """
    检查运行环境是否满足要求
    Returns:
        bool: 环境是否正常
    """
    print("🔍 检查运行环境...")

    # 1. 检查必要文件是否存在
    required_files = ['app.py', 'config.py', 'requirements.txt']
    missing_files = []

    for file in required_files:
        if not Path(file).exists():
            missing_files.append(file)

    if missing_files:
        print(f"❌ 缺少必要的文件: {', '.join(missing_files)}")
        print("💡 请确保在项目根目录下运行")
        return False

    # 2. 检查Python版本
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print(f"❌ Python版本过低: {version.major}.{version.minor}")
        print("💡 需要Python 3.8或更高版本")
        return False

    print(f"✅ Python版本: {version.major}.{version.minor}.{version.micro}")

    # 3. 检查Python依赖
    try:
        import flask
        import numpy
        import pydub
        print("✅ 检查Python依赖...通过")
    except ImportError as e:
        print(f"❌ 缺少Python依赖: {e}")
        print("💡 请运行: pip install -r requirements.txt")
        return False

    return True


def main():
    """
    主函数
    Returns:
        int: 退出码（0表示成功，非0表示失败）
    """
    print("=" * 60)
    print("🎤 Python语音对话系统")
    print("=" * 60)

    # 1. 检查环境
    if not check_environment():
        return 1

    # 2. 导入并启动应用
    try:
        # 添加当前目录到Python路径
        sys.path.insert(0, str(Path(__file__).parent))

        # 导入应用模块
        from app import init_application, app

        # 手动调用初始化函数
        init_application()

        # 3. 显示启动信息
        print("\n" + "="*60)
        print("✅ 系统启动成功！")
        print("="*60)
        print("🌐 访问地址:")
        print("  📱 主界面: http://localhost:5000")
        print("  ⚙️  管理后台: http://localhost:5000/admin")
        print("  🩺 健康检查: http://localhost:5000/api/health")
        print("="*60)
        print("🛑 按 Ctrl+C 停止服务器\n")

        # 4. 从config模块导入配置
        from config import config

        # 5. 启动Flask服务器
        app.run(
            host=config.HOST,
            port=config.PORT,
            debug=config.DEBUG,
            use_reloader=False  # 禁用自动重载，避免重复初始化
        )

    except KeyboardInterrupt:
        # 用户按Ctrl+C停止服务器
        print("\n👋 服务器已停止")
        return 0
    except Exception as e:
        # 处理其他异常
        print(f"❌ 启动失败: {e}")
        import traceback
        traceback.print_exc()
        return 1

    return 0


if __name__ == '__main__':
    sys.exit(main())
'''

    try:
        with open('run.py', 'w', encoding='utf-8') as f:
            f.write(run_content)
        print_success("创建文件: run.py")
        return True
    except Exception as e:
        print_error(f"创建run.py失败: {e}")
        return False


def create_test_script():
    """创建测试脚本"""
    print_header("创建测试脚本")

    test_content = '''#!/usr/bin/env python3
"""
API测试工具
测试语音对话系统的各个功能是否正常
"""

import requests
import json
import time
import sys


def print_test_result(name, success, message=""):
    """
    格式化打印测试结果
    Args:
        name: 测试名称
        success: 是否成功
        message: 附加信息
    Returns:
        bool: 测试结果
    """
    if success:
        print(f"✅ {name}: {message}")
    else:
        print(f"❌ {name}: {message}")
    return success


def test_health_check():
    """
    测试健康检查接口
    Returns:
        bool: 测试结果
    """
    try:
        response = requests.get('http://localhost:5000/api/health', timeout=5)
        if response.status_code == 200:
            data = response.json()
            return print_test_result("健康检查", data.get('success', False), 
                                   f"状态: {data.get('status', 'unknown')}")
        else:
            return print_test_result("健康检查", False, f"状态码: {response.status_code}")
    except requests.ConnectionError:
        return print_test_result("健康检查", False, "无法连接到服务器")
    except Exception as e:
        return print_test_result("健康检查", False, f"错误: {e}")


def test_keyword_matching():
    """
    测试关键词匹配功能
    Returns:
        bool: 测试结果
    """
    test_cases = [
        ("你好", True, "应该匹配问候语"),
        ("今天天气怎么样", True, "应该匹配天气关键词"),
        ("随机文本测试", False, "不应该匹配任何关键词")
    ]

    all_passed = True

    for text, should_match, description in test_cases:
        try:
            response = requests.post(
                'http://localhost:5000/api/process',
                json={'text': text},
                timeout=10
            )

            if response.status_code == 200:
                data = response.json()
                matched = data.get('matched', False)
                success = (matched == should_match)

                all_passed = all_passed and success

                status = "匹配" if matched else "不匹配"
                print_test_result(f"关键词测试: '{text[:10]}...'", success, 
                                f"{status} - {description}")
            else:
                all_passed = False
                print_test_result(f"关键词测试: '{text[:10]}...'", False, 
                                f"状态码: {response.status_code}")

        except Exception as e:
            all_passed = False
            print_test_result(f"关键词测试: '{text[:10]}...'", False, f"错误: {e}")

    return all_passed


def test_audio_generation():
    """
    测试音频生成功能
    Returns:
        bool: 测试结果
    """
    try:
        response = requests.post(
            'http://localhost:5000/api/process',
            json={'text': '测试音频生成功能'},
            timeout=10
        )

        if response.status_code == 200:
            data = response.json()
            has_audio = data.get('has_audio', False)
            success = has_audio or ('audio' in data and data['audio'])

            return print_test_result("音频生成", success, 
                                   "有音频数据" if success else "无音频数据")
        else:
            return print_test_result("音频生成", False, f"状态码: {response.status_code}")
    except Exception as e:
        return print_test_result("音频生成", False, f"错误: {e}")


def test_keyword_management():
    """
    测试关键词管理功能
    Returns:
        bool: 测试结果
    """
    # 使用时间戳确保关键词唯一
    test_keyword = "测试关键词_" + str(int(time.time()))
    test_responses = ["测试回复1", "测试回复2"]

    try:
        # 1. 测试添加关键词
        add_response = requests.post(
            'http://localhost:5000/api/add_keyword',
            json={
                'keyword': test_keyword,
                'responses': test_responses
            },
            timeout=10
        )

        if add_response.status_code == 200:
            add_data = add_response.json()
            if add_data.get('success'):
                # 2. 测试获取关键词
                get_response = requests.get('http://localhost:5000/api/keywords', timeout=10)

                if get_response.status_code == 200:
                    keywords = get_response.json()

                    # 查找我们添加的关键词
                    found = any(k['keyword'] == test_keyword for k in keywords)

                    if found:
                        # 3. 测试删除关键词
                        delete_response = requests.delete(
                            f'http://localhost:5000/api/delete_keyword/{test_keyword}',
                            timeout=10
                        )

                        if delete_response.status_code == 200:
                            delete_data = delete_response.json()
                            return print_test_result("关键词管理", delete_data.get('success', False),
                                                   "添加、查询、删除完整流程")
                        else:
                            return print_test_result("关键词管理", False, "删除失败")
                    else:
                        return print_test_result("关键词管理", False, "添加的关键词未找到")
                else:
                    return print_test_result("关键词管理", False, "获取关键词失败")
            else:
                return print_test_result("关键词管理", False, "添加关键词失败")
        else:
            return print_test_result("关键词管理", False, f"添加请求失败: {add_response.status_code}")

    except Exception as e:
        return print_test_result("关键词管理", False, f"错误: {e}")


def test_system_stats():
    """
    测试系统统计功能
    Returns:
        bool: 测试结果
    """
    try:
        response = requests.get('http://localhost:5000/api/stats', timeout=5)

        if response.status_code == 200:
            data = response.json()
            if data.get('success'):
                stats = data.get('stats', {})
                return print_test_result("系统统计", True, 
                                       f"关键词: {stats.get('keyword_count', 0)}, "
                                       f"音频: {stats.get('audio_count', 0)}")
            else:
                return print_test_result("系统统计", False, "API返回失败")
        else:
            return print_test_result("系统统计", False, f"状态码: {response.status_code}")
    except Exception as e:
        return print_test_result("系统统计", False, f"错误: {e}")


def main():
    """
    主测试函数
    Returns:
        int: 退出码（0表示全部通过，1表示有测试失败）
    """
    print("=" * 60)
    print("🧪 语音对话系统 - API测试工具")
    print("=" * 60)

    # 1. 检查服务器是否正在运行
    print("🔍 检查服务器连接...")
    try:
        requests.get('http://localhost:5000/', timeout=2)
        print("✅ 服务器正在运行")
    except:
        print("❌ 服务器未运行")
        print("💡 请先运行: python run.py")
        return 1

    print("\n🚀 开始测试...\n")

    # 2. 运行所有测试用例
    tests = [
        ("健康检查", test_health_check),
        ("关键词匹配", test_keyword_matching),
        ("音频生成", test_audio_generation),
        ("关键词管理", test_keyword_management),
        ("系统统计", test_system_stats)
    ]

    results = []

    for test_name, test_func in tests:
        print(f"🔬 测试: {test_name}")
        result = test_func()
        results.append(result)
        print()

    # 3. 汇总测试结果
    passed = sum(1 for r in results if r)
    total = len(results)

    print("=" * 60)
    print(f"📊 测试完成: {passed}/{total} 通过")

    if passed == total:
        print("🎉 所有测试通过！系统运行正常。")
        return 0
    else:
        print("⚠️ 部分测试失败，请检查系统配置。")
        return 1


if __name__ == '__main__':
    sys.exit(main())
'''

    try:
        with open('test_api.py', 'w', encoding='utf-8') as f:
            f.write(test_content)
        print_success("创建文件: test_api.py")
        return True
    except Exception as e:
        print_error(f"创建test_api.py失败: {e}")
        return False


def create_html_templates():
    """创建HTML模板文件"""
    print_header("创建HTML模板")

    # 创建index.html
    index_html = '''<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>智能语音对话系统</title>
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
    <style>
        /* ========== 全局样式 ========== */
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: 'Segoe UI', 'Microsoft YaHei', sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            display: flex;
            justify-content: center;
            align-items: center;
            padding: 20px;
            color: #333;
        }

        .container {
            width: 100%;
            max-width: 900px;
            background: white;
            border-radius: 20px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
            overflow: hidden;
        }

        /* ========== 头部样式 ========== */
        .header {
            background: linear-gradient(135deg, #4a6ee0 0%, #6a45a2 100%);
            color: white;
            padding: 30px;
            text-align: center;
        }

        .header h1 {
            font-size: 2.5rem;
            margin-bottom: 10px;
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 15px;
        }

        .header p {
            opacity: 0.9;
            font-size: 1.1rem;
        }

        /* ========== 主要内容区域 ========== */
        .content {
            padding: 30px;
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 30px;
        }

        @media (max-width: 768px) {
            .content {
                grid-template-columns: 1fr;
            }
        }

        /* ========== 面板样式 ========== */
        .panel {
            background: #f8f9fa;
            border-radius: 15px;
            padding: 25px;
            border: 1px solid #e9ecef;
        }

        .panel h2 {
            color: #2c3e50;
            margin-bottom: 20px;
            display: flex;
            align-items: center;
            gap: 10px;
            border-bottom: 2px solid #e9ecef;
            padding-bottom: 10px;
        }

        /* ========== 输入区域 ========== */
        .input-section {
            display: flex;
            flex-direction: column;
            gap: 20px;
        }

        textarea {
            width: 100%;
            padding: 15px;
            border: 2px solid #dee2e6;
            border-radius: 10px;
            font-size: 16px;
            resize: vertical;
            min-height: 120px;
            font-family: inherit;
            transition: border-color 0.3s;
        }

        textarea:focus {
            outline: none;
            border-color: #4a6ee0;
        }

        /* ========== 声音选择区域 ========== */
        .voice-select {
            padding: 15px;
            background: white;
            border-radius: 10px;
            border: 1px solid #e9ecef;
        }

        .form-select {
            width: 100%;
            padding: 10px 15px;
            border: 2px solid #dee2e6;
            border-radius: 8px;
            font-size: 16px;
            margin-top: 10px;
            background: white;
            cursor: pointer;
        }

        .form-select:focus {
            outline: none;
            border-color: #4a6ee0;
        }

        .form-text {
            font-size: 14px;
            color: #6c757d;
            margin-top: 5px;
        }

        /* ========== 按钮组 ========== */
        .button-group {
            display: flex;
            gap: 10px;
            flex-wrap: wrap;
        }

        .btn {
            padding: 12px 24px;
            border: none;
            border-radius: 8px;
            font-size: 16px;
            font-weight: 500;
            cursor: pointer;
            display: inline-flex;
            align-items: center;
            gap: 8px;
            transition: all 0.3s;
            flex: 1;
            min-width: 120px;
            justify-content: center;
        }

        .btn-primary {
            background: linear-gradient(135deg, #4a6ee0 0%, #6a45a2 100%);
            color: white;
        }

        .btn-primary:hover {
            transform: translateY(-2px);
            box-shadow: 0 5px 15px rgba(74, 110, 224, 0.4);
        }

        .btn-secondary {
            background: #e9ecef;
            color: #495057;
        }

        .btn-secondary:hover {
            background: #dee2e6;
        }

        /* ========== 响应区域 ========== */
        .response-section {
            display: flex;
            flex-direction: column;
            gap: 20px;
        }

        .response-box {
            background: white;
            border-radius: 10px;
            padding: 20px;
            border: 1px solid #e9ecef;
            min-height: 150px;
        }

        .response-box h3 {
            color: #495057;
            margin-bottom: 10px;
            font-size: 14px;
            text-transform: uppercase;
            letter-spacing: 1px;
        }

        .response-text {
            font-size: 16px;
            line-height: 1.6;
            color: #2c3e50;
        }

        /* ========== 关键词标签 ========== */
        .keyword-tag {
            display: inline-block;
            background: #e3f2fd;
            color: #1565c0;
            padding: 6px 15px;
            border-radius: 20px;
            font-size: 14px;
            margin-top: 15px;
            font-weight: 500;
        }

        /* ========== 音频播放器 ========== */
        .audio-player {
            margin-top: 20px;
        }

        audio {
            width: 100%;
            border-radius: 8px;
        }

        .audio-controls {
            display: flex;
            gap: 10px;
            margin-top: 15px;
        }

        .btn-small {
            padding: 8px 16px;
            font-size: 14px;
            flex: 1;
        }

        /* ========== 状态提示 ========== */
        .status {
            padding: 12px;
            border-radius: 8px;
            margin-top: 15px;
            font-weight: 500;
            display: none;
        }

        .status.visible {
            display: block;
        }

        .status-success {
            background: #d4edda;
            color: #155724;
            border: 1px solid #c3e6cb;
        }

        .status-error {
            background: #f8d7da;
            color: #721c24;
            border: 1px solid #f5c6cb;
        }

        .status-processing {
            background: #fff3cd;
            color: #856404;
            border: 1px solid #ffeaa7;
        }

        /* ========== 声音上传区域 ========== */
        .voice-upload {
            margin-top: 20px;
            padding: 20px;
            background: white;
            border-radius: 10px;
            border: 2px dashed #dee2e6;
            text-align: center;
        }

        .upload-btn {
            display: inline-block;
            padding: 10px 20px;
            background: #4a6ee0;
            color: white;
            border-radius: 6px;
            cursor: pointer;
            transition: background 0.3s;
            margin-top: 10px;
        }

        .upload-btn:hover {
            background: #3a5ec0;
        }

        /* ========== 底部 ========== */
        .footer {
            padding: 20px;
            text-align: center;
            border-top: 1px solid #e9ecef;
            background: #f8f9fa;
        }

        .footer a {
            color: #4a6ee0;
            text-decoration: none;
            font-weight: 500;
            display: inline-flex;
            align-items: center;
            gap: 5px;
        }

        .footer a:hover {
            text-decoration: underline;
        }
    </style>
</head>
<body>
    <div class="container">
        <!-- 头部 -->
        <div class="header">
            <h1>
                <i class="fas fa-microphone-alt"></i>
                智能语音对话系统
            </h1>
            <p>输入文字，获取智能语音回复</p>
        </div>

        <!-- 主要内容 -->
        <div class="content">
            <!-- 左侧：输入区域 -->
            <div class="panel">
                <h2><i class="fas fa-keyboard"></i> 输入对话</h2>
                <div class="input-section">
                    <textarea id="inputText" placeholder="请输入您的问题或语句...例如：你好，今天天气怎么样？"></textarea>

                    <!-- 声音选择区域 -->
                    <div class="voice-select">
                        <h3><i class="fas fa-user-circle"></i> 选择声音</h3>
                        <select id="voiceSelect" class="form-select">
                            <option value="default">默认系统声音</option>
                        </select>
                        <div class="form-text">选择用于回复的声音</div>
                    </div>

                    <div class="button-group">
                        <button class="btn btn-primary" onclick="sendMessage()">
                            <i class="fas fa-paper-plane"></i> 发送
                        </button>
                        <button class="btn btn-secondary" onclick="clearInput()">
                            <i class="fas fa-trash"></i> 清空
                        </button>
                    </div>

                    <div id="status" class="status"></div>

                    <!-- 声音上传区域 -->
                    <div class="voice-upload">
                        <h3><i class="fas fa-upload"></i> 上传您的声音</h3>
                        <p>上传WAV/MP3文件，系统将学习您的声音特征</p>
                        <input type="file" id="voiceFile" accept=".wav,.mp3,.ogg,.flac" style="display: none;" onchange="uploadVoice()">
                        <div class="upload-btn" onclick="document.getElementById('voiceFile').click()">
                            <i class="fas fa-cloud-upload-alt"></i> 选择文件
                        </div>
                    </div>
                </div>
            </div>

            <!-- 右侧：响应区域 -->
            <div class="panel">
                <h2><i class="fas fa-comment-dots"></i> 系统回复</h2>
                <div class="response-section">
                    <div class="response-box">
                        <h3>文本回复</h3>
                        <div id="responseText" class="response-text">等待您的输入...</div>
                        <div id="keywordDisplay"></div>
                    </div>

                    <div class="response-box">
                        <h3>语音回复</h3>
                        <div class="audio-player">
                            <audio id="audioPlayer" controls></audio>
                            <div class="audio-controls">
                                <button class="btn btn-primary btn-small" onclick="playAudio()">
                                    <i class="fas fa-play"></i> 播放
                                </button>
                                <button class="btn btn-secondary btn-small" onclick="pauseAudio()">
                                    <i class="fas fa-pause"></i> 暂停
                                </button>
                                <button class="btn btn-secondary btn-small" onclick="stopAudio()">
                                    <i class="fas fa-stop"></i> 停止
                                </button>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>

        <!-- 底部 -->
        <div class="footer">
            <a href="/admin">
                <i class="fas fa-cog"></i> 管理后台
            </a>
            <span style="margin: 0 10px; color: #6c757d;">|</span>
            <span style="color: #6c757d;">版本 2.0.0</span>
        </div>
    </div>

    <!-- JavaScript -->
    <script>
        // ========== 全局函数 ==========

        /**
         * 显示状态消息
         * @param {string} message - 消息内容
         * @param {string} type - 消息类型 (success, error, processing, info)
         */
        function showStatus(message, type = 'info') {
            const statusDiv = document.getElementById('status');
            statusDiv.textContent = message;
            statusDiv.className = `status status-${type} visible`;

            // 自动隐藏成功消息（3秒后）
            if (type === 'success') {
                setTimeout(() => {
                    statusDiv.className = 'status';
                }, 3000);
            }
        }

        /**
         * 加载可用声音列表
         */
        async function loadAvailableVoices() {
            try {
                const response = await fetch('/api/available_voices');
                if (!response.ok) throw new Error('网络响应异常');

                const data = await response.json();

                if (data.success) {
                    const voiceSelect = document.getElementById('voiceSelect');

                    // 清空现有选项（保留默认选项）
                    voiceSelect.innerHTML = '<option value="default">默认系统声音</option>';

                    // 添加其他声音选项
                    data.voices.forEach(voice => {
                        if (voice.id !== 'default') {
                            const option = document.createElement('option');
                            option.value = voice.id;
                            option.textContent = voice.name + (voice.is_default ? ' (默认)' : '');
                            voiceSelect.appendChild(option);
                        }
                    });

                    console.log(`✅ 加载了 ${data.voices.length} 个声音`);
                }
            } catch (error) {
                console.error('❌ 加载声音列表失败:', error);
                showStatus('加载声音列表失败', 'error');
            }
        }

        /**
         * 发送消息到服务器进行处理
         */
        async function sendMessage() {
            const inputText = document.getElementById('inputText').value.trim();
            const voiceSelect = document.getElementById('voiceSelect');
            const selectedVoice = voiceSelect.value;

            // 验证输入
            if (!inputText) {
                showStatus('请输入内容', 'error');
                return;
            }

            // 显示处理状态
            showStatus('正在处理您的请求...', 'processing');

            // 清空之前的显示
            document.getElementById('responseText').textContent = '处理中...';
            document.getElementById('keywordDisplay').innerHTML = '';

            // 清除之前的音频
            const audioPlayer = document.getElementById('audioPlayer');
            audioPlayer.src = '';

            try {
                // 发送POST请求到API
                const response = await fetch('/api/process', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({ 
                        text: inputText,
                        voice_id: selectedVoice 
                    })
                });

                // 解析响应
                const data = await response.json();

                // 处理响应
                if (data.success) {
                    // 显示回复文本
                    document.getElementById('responseText').textContent = data.response;

                    // 显示关键词（如果匹配到）
                    if (data.keyword) {
                        document.getElementById('keywordDisplay').innerHTML = 
                            `<div class="keyword-tag">匹配关键词: ${data.keyword}</div>`;
                    }

                    // 显示使用的声音
                    if (data.voice_id && data.voice_id !== 'default') {
                        const voiceInfo = document.createElement('div');
                        voiceInfo.className = 'keyword-tag';
                        voiceInfo.style.marginTop = '10px';
                        voiceInfo.style.background = '#e8f5e9';
                        voiceInfo.style.color = '#2e7d32';
                        voiceInfo.textContent = `使用声音: ${data.voice_id}`;
                        document.getElementById('keywordDisplay').appendChild(voiceInfo);
                    }

                    // 处理音频数据
                    if (data.audio) {
                        // 创建Blob URL
                        const byteCharacters = atob(data.audio);
                        const byteNumbers = new Array(byteCharacters.length);

                        for (let i = 0; i < byteCharacters.length; i++) {
                            byteNumbers[i] = byteCharacters.charCodeAt(i);
                        }

                        const byteArray = new Uint8Array(byteNumbers);
                        const blob = new Blob([byteArray], { type: 'audio/wav' });
                        const audioUrl = URL.createObjectURL(blob);

                        audioPlayer.src = audioUrl;

                        // 音频加载完成事件
                        audioPlayer.onloadeddata = function() {
                            console.log('✅ 音频加载完成，时长:', audioPlayer.duration, '秒');
                            showStatus('语音回复生成成功！点击播放按钮收听', 'success');
                        };

                        // 音频加载错误事件
                        audioPlayer.onerror = function(e) {
                            console.error('❌ 音频加载失败:', e);
                            showStatus('音频加载失败，请重试', 'error');
                        };

                        // 不自动播放，等待用户点击
                        showStatus('语音回复已生成，请点击播放按钮', 'success');
                    } else if (data.has_audio === false) {
                        showStatus(data.message || '文本回复已生成，但未生成语音', 'info');
                    } else {
                        showStatus('文本回复已生成', 'success');
                    }
                } else {
                    // 处理失败
                    showStatus(data.error || '处理失败', 'error');
                    document.getElementById('responseText').textContent = data.message || '处理失败';
                }

            } catch (error) {
                console.error('❌ 请求失败:', error);
                showStatus('请求失败: ' + error.message, 'error');
                document.getElementById('responseText').textContent = '请求失败: ' + error.message;
            }
        }

        /**
         * 上传声音文件
         */
        async function uploadVoice() {
            const fileInput = document.getElementById('voiceFile');
            const file = fileInput.files[0];

            if (!file) return;

            // 检查文件大小（限制50MB）
            if (file.size > 50 * 1024 * 1024) {
                showStatus('文件太大，请选择小于50MB的文件', 'error');
                fileInput.value = '';
                return;
            }

            showStatus('正在上传声音文件...', 'processing');

            const formData = new FormData();
            formData.append('audio', file);
            formData.append('name', '我的声音样本');

            try {
                const response = await fetch('/api/upload_voice', {
                    method: 'POST',
                    body: formData
                });

                const data = await response.json();

                if (data.success) {
                    showStatus('声音样本上传成功！', 'success');
                    // 重新加载声音列表
                    loadAvailableVoices();
                } else {
                    showStatus('上传失败: ' + data.error, 'error');
                }

                // 清空文件输入
                fileInput.value = '';

            } catch (error) {
                showStatus('上传失败: ' + error.message, 'error');
                fileInput.value = '';
            }
        }

        // ========== 音频控制函数 ==========

        function playAudio() {
            const audioPlayer = document.getElementById('audioPlayer');
            if (audioPlayer.src) {
                audioPlayer.play().then(() => {
                    console.log('✅ 音频开始播放');
                }).catch(e => {
                    console.error('❌ 播放失败:', e);
                    showStatus('播放失败: ' + e.message, 'error');
                });
            } else {
                showStatus('请先发送消息生成音频', 'error');
            }
        }

        function pauseAudio() {
            const audioPlayer = document.getElementById('audioPlayer');
            audioPlayer.pause();
        }

        function stopAudio() {
            const audioPlayer = document.getElementById('audioPlayer');
            audioPlayer.pause();
            audioPlayer.currentTime = 0;
        }

        // ========== 工具函数 ==========

        /**
         * 清空输入和显示
         */
        function clearInput() {
            document.getElementById('inputText').value = '';
            document.getElementById('responseText').textContent = '等待您的输入...';
            document.getElementById('keywordDisplay').innerHTML = '';
            document.getElementById('audioPlayer').src = '';
            document.getElementById('status').className = 'status';
        }

        // ========== 事件监听 ==========

        // 键盘快捷键：Enter发送，Ctrl+Enter换行
        document.getElementById('inputText').addEventListener('keydown', function(e) {
            if (e.key === 'Enter' && !e.ctrlKey) {
                e.preventDefault();
                sendMessage();
            }
        });

        // ========== 页面初始化 ==========

        /**
         * 页面加载完成时的初始化
         */
        window.onload = function() {
            showStatus('系统就绪，请输入内容开始对话', 'success');
            loadAvailableVoices();
        };
    </script>
</body>
</html>
'''

    try:
        with open('templates/index.html', 'w', encoding='utf-8') as f:
            f.write(index_html)
        print_success("创建文件: templates/index.html")
    except Exception as e:
        print_error(f"创建index.html失败: {e}")
        return False

    # 创建admin.html（简化版）
    admin_html = '''<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>系统管理后台</title>
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
    <style>
        /* 管理后台样式 */
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: 'Segoe UI', sans-serif;
            background: #f5f7fa;
            color: #333;
            line-height: 1.6;
        }

        .admin-container {
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
        }

        .admin-header {
            background: white;
            border-radius: 15px;
            padding: 30px;
            margin-bottom: 20px;
            box-shadow: 0 5px 15px rgba(0,0,0,0.08);
            display: flex;
            justify-content: space-between;
            align-items: center;
        }

        .admin-header h1 {
            color: #2c3e50;
            display: flex;
            align-items: center;
            gap: 15px;
        }

        .back-link {
            color: #4a6ee0;
            text-decoration: none;
            display: inline-flex;
            align-items: center;
            gap: 8px;
            padding: 10px 20px;
            border: 1px solid #4a6ee0;
            border-radius: 8px;
            transition: all 0.3s;
        }

        .back-link:hover {
            background: #4a6ee0;
            color: white;
        }

        .admin-tabs {
            display: flex;
            background: white;
            border-radius: 10px 10px 0 0;
            overflow: hidden;
            box-shadow: 0 2px 10px rgba(0,0,0,0.05);
        }

        .tab-btn {
            flex: 1;
            padding: 20px;
            background: none;
            border: none;
            font-size: 16px;
            font-weight: 500;
            cursor: pointer;
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 10px;
            transition: all 0.3s;
            color: #6c757d;
        }

        .tab-btn:hover {
            background: #f8f9fa;
        }

        .tab-btn.active {
            background: #4a6ee0;
            color: white;
        }

        .tab-content {
            display: none;
            background: white;
            border-radius: 0 0 10px 10px;
            padding: 30px;
            box-shadow: 0 5px 15px rgba(0,0,0,0.08);
            margin-bottom: 30px;
        }

        .tab-content.active {
            display: block;
        }

        .card {
            background: #f8f9fa;
            border-radius: 10px;
            padding: 25px;
            margin-bottom: 25px;
            border: 1px solid #e9ecef;
        }

        .card h3 {
            color: #2c3e50;
            margin-bottom: 20px;
            display: flex;
            align-items: center;
            gap: 10px;
        }

        .form-group {
            margin-bottom: 20px;
        }

        .form-label {
            display: block;
            margin-bottom: 8px;
            font-weight: 500;
            color: #495057;
        }

        .form-control {
            width: 100%;
            padding: 12px 15px;
            border: 2px solid #dee2e6;
            border-radius: 8px;
            font-size: 16px;
            transition: border-color 0.3s;
            font-family: inherit;
        }

        .form-control:focus {
            outline: none;
            border-color: #4a6ee0;
        }

        textarea.form-control {
            resize: vertical;
            min-height: 120px;
        }

        .form-text {
            font-size: 14px;
            color: #6c757d;
            margin-top: 5px;
        }

        .btn {
            padding: 12px 24px;
            border: none;
            border-radius: 8px;
            font-size: 16px;
            font-weight: 500;
            cursor: pointer;
            display: inline-flex;
            align-items: center;
            gap: 8px;
            transition: all 0.3s;
        }

        .btn-primary {
            background: #4a6ee0;
            color: white;
        }

        .btn-primary:hover {
            background: #3a5ec0;
            transform: translateY(-2px);
        }

        .btn-danger {
            background: #dc3545;
            color: white;
        }

        .btn-danger:hover {
            background: #c82333;
        }

        .btn-success {
            background: #28a745;
            color: white;
        }

        .btn-success:hover {
            background: #218838;
        }

        .keywords-list, .voices-list {
            display: grid;
            gap: 15px;
        }

        .keyword-item, .voice-item {
            background: white;
            border-radius: 8px;
            padding: 20px;
            border: 1px solid #e9ecef;
            transition: all 0.3s;
        }

        .keyword-item:hover, .voice-item:hover {
            box-shadow: 0 3px 10px rgba(0,0,0,0.1);
            transform: translateY(-2px);
        }

        .keyword-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 15px;
        }

        .keyword-text {
            font-size: 18px;
            font-weight: bold;
            color: #2c3e50;
            background: #e3f2fd;
            padding: 8px 16px;
            border-radius: 20px;
        }

        .keyword-responses {
            color: #495057;
            line-height: 1.6;
        }

        .response-item {
            padding: 8px 0;
            border-bottom: 1px solid #f0f0f0;
        }

        .response-item:last-child {
            border-bottom: none;
        }

        .action-buttons {
            display: flex;
            gap: 10px;
            margin-top: 15px;
        }

        .empty-state {
            text-align: center;
            padding: 50px 20px;
            color: #6c757d;
        }

        .empty-state i {
            font-size: 48px;
            margin-bottom: 15px;
            color: #ced4da;
        }

        .system-stats {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }

        .stat-card {
            background: white;
            border-radius: 10px;
            padding: 20px;
            text-align: center;
            box-shadow: 0 3px 10px rgba(0,0,0,0.08);
        }

        .stat-number {
            font-size: 32px;
            font-weight: bold;
            color: #4a6ee0;
            margin: 10px 0;
        }

        .stat-label {
            color: #6c757d;
            font-size: 14px;
        }

        @media (max-width: 768px) {
            .admin-tabs {
                flex-direction: column;
            }

            .tab-btn {
                width: 100%;
                justify-content: flex-start;
                padding: 15px 20px;
            }

            .system-stats {
                grid-template-columns: 1fr;
            }
        }
    </style>
</head>
<body>
    <div class="admin-container">
        <!-- 头部 -->
        <div class="admin-header">
            <h1>
                <i class="fas fa-cogs"></i>
                系统管理后台
            </h1>
            <a href="/" class="back-link">
                <i class="fas fa-arrow-left"></i>
                返回主界面
            </a>
        </div>

        <!-- 统计卡片 -->
        <div class="system-stats">
            <div class="stat-card">
                <i class="fas fa-key" style="font-size: 24px; color: #4a6ee0;"></i>
                <div class="stat-number" id="keywordCount">0</div>
                <div class="stat-label">关键词数量</div>
            </div>
            <div class="stat-card">
                <i class="fas fa-microphone-alt" style="font-size: 24px; color: #28a745;"></i>
                <div class="stat-number" id="voiceCount">0</div>
                <div class="stat-label">声音配置</div>
            </div>
            <div class="stat-card">
                <i class="fas fa-database" style="font-size: 24px; color: #6c757d;"></i>
                <div class="stat-number" id="audioCount">0</div>
                <div class="stat-label">音频文件</div>
            </div>
        </div>

        <!-- 标签页 -->
        <div class="admin-tabs">
            <button class="tab-btn active" onclick="showTab('keywords')">
                <i class="fas fa-key"></i>
                关键词管理
            </button>
            <button class="tab-btn" onclick="showTab('voices')">
                <i class="fas fa-microphone-alt"></i>
                声音管理
            </button>
            <button class="tab-btn" onclick="showTab('system')">
                <i class="fas fa-sliders-h"></i>
                系统设置
            </button>
        </div>

        <!-- 关键词管理 -->
        <div id="keywords-tab" class="tab-content active">
            <div class="card">
                <h3><i class="fas fa-plus-circle"></i> 添加关键词</h3>
                <div class="form-group">
                    <label class="form-label">关键词</label>
                    <input type="text" id="keywordInput" class="form-control" 
                           placeholder="例如：天气、时间、帮助..." required>
                </div>
                <div class="form-group">
                    <label class="form-label">回复话术（每行一个）</label>
                    <textarea id="responsesInput" class="form-control" 
                              placeholder="例如：&#10;今天天气很好&#10;建议出门走走&#10;阳光明媚" 
                              rows="5" required></textarea>
                    <div class="form-text">每行代表一个独立的回复话术，系统会随机选择</div>
                </div>
                <button class="btn btn-primary" onclick="addKeyword()">
                    <i class="fas fa-save"></i> 保存关键词
                </button>
            </div>

            <div class="card">
                <h3><i class="fas fa-list"></i> 关键词列表</h3>
                <div id="keywordsList" class="keywords-list">
                    <!-- 关键词列表通过JavaScript动态加载 -->
                </div>
            </div>
        </div>

        <!-- 声音管理 -->
        <div id="voices-tab" class="tab-content">
            <div class="card">
                <h3><i class="fas fa-upload"></i> 上传声音样本</h3>
                <div class="form-group">
                    <label class="form-label">声音名称</label>
                    <input type="text" id="voiceName" class="form-control" 
                           placeholder="例如：客服声音、我的声音..." required>
                </div>
                <div class="form-group">
                    <label class="form-label">描述</label>
                    <textarea id="voiceDescription" class="form-control" 
                              placeholder="声音样本的描述信息..." rows="3"></textarea>
                </div>
                <div class="form-group">
                    <label class="form-label">上传音频文件</label>
                    <input type="file" id="voiceFile" class="form-control" 
                           accept=".wav,.mp3,.ogg,.flac" required>
                    <div class="form-text">
                        支持 WAV、MP3、OGG、FLAC 格式，建议时长5-30秒，清晰无噪音
                    </div>
                </div>
                <button class="btn btn-primary" onclick="uploadVoiceAdmin()">
                    <i class="fas fa-upload"></i> 上传声音
                </button>
            </div>

            <div class="card">
                <h3><i class="fas fa-database"></i> 声音库</h3>
                <div id="voicesList" class="voices-list">
                    <!-- 声音列表通过JavaScript动态加载 -->
                </div>
            </div>
        </div>

        <!-- 系统设置 -->
        <div id="system-tab" class="tab-content">
            <div class="card">
                <h3><i class="fas fa-info-circle"></i> 系统信息</h3>
                <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 15px;">
                    <div>
                        <strong>系统版本:</strong> 2.0.0
                    </div>
                    <div>
                        <strong>数据存储:</strong> JSON文件
                    </div>
                    <div>
                        <strong>音频格式:</strong> WAV
                    </div>
                    <div>
                        <strong>关键词数量:</strong> <span id="infoKeywordCount">0</span>
                    </div>
                </div>
            </div>

            <div class="card">
                <h3><i class="fas fa-tools"></i> 系统工具</h3>
                <div class="action-buttons">
                    <button class="btn btn-primary" onclick="reloadKeywords()">
                        <i class="fas fa-sync-alt"></i> 重新加载关键词
                    </button>
                    <button class="btn btn-success" onclick="exportData()">
                        <i class="fas fa-download"></i> 导出数据
                    </button>
                    <button class="btn btn-danger" onclick="resetSystem()">
                        <i class="fas fa-redo-alt"></i> 重置系统
                    </button>
                </div>
                <div class="form-text" style="margin-top: 10px;">
                    注意：重置系统将清除所有自定义数据，恢复默认设置
                </div>
            </div>
        </div>
    </div>

    <script>
        // ========== 管理后台JavaScript ==========

        /**
         * 切换标签页
         * @param {string} tabName - 标签页名称
         */
        function showTab(tabName) {
            // 隐藏所有标签页
            document.querySelectorAll('.tab-content').forEach(tab => {
                tab.classList.remove('active');
            });

            // 移除所有标签按钮的激活状态
            document.querySelectorAll('.tab-btn').forEach(btn => {
                btn.classList.remove('active');
            });

            // 显示选中的标签页
            document.getElementById(`${tabName}-tab`).classList.add('active');

            // 激活对应的按钮
            event.target.classList.add('active');

            // 加载对应标签页的数据
            if (tabName === 'keywords') {
                loadKeywords();
            } else if (tabName === 'voices') {
                loadVoices();
            } else if (tabName === 'system') {
                loadSystemInfo();
            }
        }

        /**
         * 加载关键词列表
         */
        async function loadKeywords() {
            try {
                const response = await fetch('/api/keywords');
                if (response.ok) {
                    const keywords = await response.json();

                    // 更新统计信息
                    document.getElementById('keywordCount').textContent = keywords.length;
                    document.getElementById('infoKeywordCount').textContent = keywords.length;

                    const keywordsList = document.getElementById('keywordsList');

                    // 如果没有关键词，显示空状态
                    if (keywords.length === 0) {
                        keywordsList.innerHTML = `
                            <div class="empty-state">
                                <i class="fas fa-key"></i>
                                <h3>暂无关键词</h3>
                                <p>请先添加关键词</p>
                            </div>
                        `;
                        return;
                    }

                    // 清空列表
                    keywordsList.innerHTML = '';

                    // 添加每个关键词
                    keywords.forEach(keyword => {
                        const responsesHtml = keyword.responses.map(response => 
                            `<div class="response-item">${response}</div>`
                        ).join('');

                        const keywordDiv = document.createElement('div');
                        keywordDiv.className = 'keyword-item';
                        keywordDiv.innerHTML = `
                            <div class="keyword-header">
                                <span class="keyword-text">${keyword.keyword}</span>
                                <button class="btn btn-danger" onclick="deleteKeyword('${keyword.keyword}')">
                                    <i class="fas fa-trash"></i> 删除
                                </button>
                            </div>
                            <div class="keyword-responses">
                                ${responsesHtml}
                            </div>
                        `;

                        keywordsList.appendChild(keywordDiv);
                    });
                }
            } catch (error) {
                console.error('加载关键词失败:', error);
                document.getElementById('keywordsList').innerHTML = `
                    <div class="empty-state">
                        <i class="fas fa-exclamation-triangle"></i>
                        <h3>加载失败</h3>
                        <p>${error.message}</p>
                    </div>
                `;
            }
        }

        /**
         * 添加关键词
         */
        async function addKeyword() {
            const keyword = document.getElementById('keywordInput').value.trim();
            const responsesText = document.getElementById('responsesInput').value.trim();

            if (!keyword) {
                alert('请输入关键词');
                return;
            }

            if (!responsesText) {
                alert('请输入回复话术');
                return;
            }

            // 将文本分割为回复列表
            const responses = responsesText.split('\\n')
                .map(r => r.trim())
                .filter(r => r.length > 0);

            try {
                const response = await fetch('/api/add_keyword', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({
                        keyword: keyword,
                        responses: responses
                    })
                });

                const data = await response.json();

                if (data.success) {
                    alert('关键词添加成功！');

                    // 清空表单
                    document.getElementById('keywordInput').value = '';
                    document.getElementById('responsesInput').value = '';

                    // 重新加载关键词列表
                    loadKeywords();
                } else {
                    alert('添加失败: ' + data.error);
                }
            } catch (error) {
                alert('添加失败: ' + error.message);
            }
        }

        /**
         * 删除关键词
         * @param {string} keyword - 要删除的关键词
         */
        async function deleteKeyword(keyword) {
            if (!confirm(`确定要删除关键词 "${keyword}" 吗？`)) {
                return;
            }

            try {
                const response = await fetch(`/api/delete_keyword/${encodeURIComponent(keyword)}`, {
                    method: 'DELETE'
                });

                const data = await response.json();

                if (data.success) {
                    alert('删除成功！');
                    loadKeywords();
                } else {
                    alert('删除失败: ' + data.error);
                }
            } catch (error) {
                alert('删除失败: ' + error.message);
            }
        }

        /**
         * 加载声音配置列表
         */
        async function loadVoices() {
            try {
                const response = await fetch('/api/voices');
                if (response.ok) {
                    const data = await response.json();

                    if (data.success) {
                        // 更新统计信息
                        document.getElementById('voiceCount').textContent = data.voices.length;

                        const voicesList = document.getElementById('voicesList');

                        // 如果没有声音配置，显示空状态
                        if (data.voices.length === 0) {
                            voicesList.innerHTML = `
                                <div class="empty-state">
                                    <i class="fas fa-microphone-alt"></i>
                                    <h3>暂无声音配置</h3>
                                    <p>请先上传声音样本</p>
                                </div>
                            `;
                            return;
                        }

                        // 清空列表
                        voicesList.innerHTML = '';

                        // 添加每个声音配置
                        data.voices.forEach(voice => {
                            const voiceDiv = document.createElement('div');
                            voiceDiv.className = 'voice-item';
                            voiceDiv.innerHTML = `
                                <div style="display: flex; justify-content: space-between; align-items: center;">
                                    <div>
                                        <strong>${voice.name}</strong>
                                        ${voice.is_default ? '<span style="background: #28a745; color: white; padding: 3px 10px; border-radius: 10px; font-size: 12px; margin-left: 10px;">默认</span>' : ''}
                                    </div>
                                    <button class="btn btn-danger" onclick="deleteVoice('${voice.id}')">
                                        <i class="fas fa-trash"></i> 删除
                                    </button>
                                </div>
                                <div style="color: #6c757d; margin: 10px 0;">${voice.description || '无描述'}</div>
                                <div style="font-size: 12px; color: #6c757d;">
                                    创建时间: ${new Date(voice.created_at).toLocaleString()}
                                </div>
                            `;

                            voicesList.appendChild(voiceDiv);
                        });
                    }
                }
            } catch (error) {
                console.error('加载声音配置失败:', error);
                document.getElementById('voicesList').innerHTML = `
                    <div class="empty-state">
                        <i class="fas fa-exclamation-triangle"></i>
                        <h3>加载失败</h3>
                        <p>${error.message}</p>
                    </div>
                `;
            }
        }

        /**
         * 上传声音（管理后台）
         */
        async function uploadVoiceAdmin() {
            const name = document.getElementById('voiceName').value.trim();
            const description = document.getElementById('voiceDescription').value.trim();
            const fileInput = document.getElementById('voiceFile');
            const file = fileInput.files[0];

            if (!name) {
                alert('请输入声音名称');
                return;
            }

            if (!file) {
                alert('请选择音频文件');
                return;
            }

            const formData = new FormData();
            formData.append('audio', file);
            formData.append('name', name);
            formData.append('description', description);

            try {
                const response = await fetch('/api/upload_voice', {
                    method: 'POST',
                    body: formData
                });

                const data = await response.json();

                if (data.success) {
                    alert('声音样本上传成功！');

                    // 清空表单
                    document.getElementById('voiceName').value = '';
                    document.getElementById('voiceDescription').value = '';
                    document.getElementById('voiceFile').value = '';

                    // 重新加载声音配置
                    loadVoices();
                } else {
                    alert('上传失败: ' + data.error);
                }
            } catch (error) {
                alert('上传失败: ' + error.message);
            }
        }

        /**
         * 删除声音配置
         * @param {string} voiceId - 声音ID
         */
        async function deleteVoice(voiceId) {
            if (!confirm('确定要删除这个声音配置吗？')) {
                return;
            }

            try {
                const response = await fetch(`/api/delete_voice/${voiceId}`, {
                    method: 'DELETE'
                });

                const data = await response.json();

                if (data.success) {
                    alert('删除成功！');
                    loadVoices();
                } else {
                    alert('删除失败: ' + data.error);
                }
            } catch (error) {
                alert('删除失败: ' + error.message);
            }
        }

        /**
         * 加载系统信息
         */
        async function loadSystemInfo() {
            try {
                const response = await fetch('/api/stats');
                const data = await response.json();

                if (data.success) {
                    document.getElementById('audioCount').textContent = data.stats.audio_count;
                }
            } catch (error) {
                console.error('加载统计信息失败:', error);
            }
        }

        /**
         * 重新加载关键词
         */
        async function reloadKeywords() {
            try {
                const response = await fetch('/api/reload_keywords', {
                    method: 'POST'
                });

                const data = await response.json();

                if (data.success) {
                    alert('关键词重新加载成功！');
                    loadKeywords();
                } else {
                    alert('重新加载失败: ' + data.error);
                }
            } catch (error) {
                alert('重新加载失败: ' + error.message);
            }
        }

        /**
         * 导出数据（占位函数）
         */
        function exportData() {
            alert('数据导出功能开发中...');
            // TODO: 实现数据导出功能
        }

        /**
         * 重置系统
         */
        async function resetSystem() {
            if (!confirm('警告：这将重置所有系统数据，包括关键词和声音配置。确定要继续吗？')) {
                return;
            }

            if (!confirm('最后确认：这将不可恢复地清除所有自定义数据！')) {
                return;
            }

            try {
                const response = await fetch('/api/reset', {
                    method: 'POST'
                });

                const data = await response.json();

                if (data.success) {
                    alert('系统重置成功！页面将刷新...');
                    setTimeout(() => {
                        window.location.reload();
                    }, 1000);
                } else {
                    alert('重置失败: ' + data.error);
                }
            } catch (error) {
                alert('重置失败: ' + error.message);
            }
        }

        // ========== 页面初始化 ==========

        /**
         * 页面加载完成时的初始化
         */
        window.onload = function() {
            // 加载初始数据
            loadKeywords();
            loadVoices();
            loadSystemInfo();
        };
    </script>
</body>
</html>
'''

    try:
        with open('templates/admin.html', 'w', encoding='utf-8') as f:
            f.write(admin_html)
        print_success("创建文件: templates/admin.html")
        return True
    except Exception as e:
        print_error(f"创建admin.html失败: {e}")
        return False


def install_dependencies():
    """安装Python依赖"""
    print_header("安装Python依赖")

    try:
        # 检查pip是否可用
        import subprocess
        subprocess.check_call([sys.executable, '-m', 'pip', '--version'])

        # 安装requirements.txt中的依赖
        if os.path.exists('requirements.txt'):
            print_info("正在安装依赖包，这可能需要几分钟...")
            result = subprocess.run(
                [sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'],
                capture_output=True,
                text=True
            )

            if result.returncode == 0:
                print_success("依赖安装完成")
                return True
            else:
                print_error("依赖安装失败")
                print_error(result.stderr)
                return False
        else:
            print_error("requirements.txt文件不存在")
            return False
    except Exception as e:
        print_error(f"安装依赖时发生错误: {e}")
        return False

def main():
    """主函数"""
    print_header("Python语音对话系统 - 一键安装")
    print_info("开始创建项目...")

    # 检查Python版本
    if not check_python_version():
        return 1

    # 创建项目结构
    if not create_project_structure():
        return 1

    # 创建所有文件
    steps = [
        ("requirements.txt", create_requirements),
        (".env.example", create_env_example),
        ("config.py", create_config),
        ("utils/file_manager.py", create_file_manager),
        ("utils/audio_generator.py", create_audio_generator),
        ("utils/keyword_matcher.py", create_keyword_matcher),
        ("utils/__init__.py", create_utils_init),
        ("app.py", create_app),
        ("run.py", create_run_script),
        ("test_api.py", create_test_script),
        ("HTML模板", create_html_templates)
    ]

    all_success = True
    for file_name, create_func in steps:
        if not create_func():
            all_success = False
            print_error(f"创建 {file_name} 失败")

    if not all_success:
        print_error("项目创建过程中出现错误")
        return 1

    # 询问是否安装依赖
    print_header("依赖安装")
    response = input("是否现在安装Python依赖包？(y/n): ").strip().lower()

    if response in ['y', 'yes', '是']:
        if not install_dependencies():
            print_warning("依赖安装失败，请手动运行: pip install -r requirements.txt")
    else:
        print_info("跳过依赖安装，请稍后手动运行: pip install -r requirements.txt")

    # 显示完成信息
    print_header("🎉 项目创建完成！")
    print_success("语音对话系统项目已成功创建")
    print("\n📋 下一步操作：")
    print("1. 📦 安装依赖（如果尚未安装）:")
    print("   pip install -r requirements.txt")
    print("\n2. 🚀 启动系统:")
    print("   python run.py")
    print("\n3. 🌐 访问应用:")
    print("   主界面: http://localhost:5000")
    print("   管理后台: http://localhost:5000/admin")
    print("\n4. 🧪 运行测试:")
    print("   python test_api.py")
    print("\n5. ⚙️  配置环境（可选）:")
    print("   cp .env.example .env")
    print("   # 编辑 .env 文件修改配置")
    print("\n" + "=" * 60)
    print("💡 提示：详细使用说明请查看 README.md 文件")



if __name__ == '__main__':
    main()


