"""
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
