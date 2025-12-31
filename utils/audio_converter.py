"""
音频格式转换工具
处理不同格式的音频文件
"""

import os
from pathlib import Path
import tempfile

try:
    from pydub import AudioSegment

    PYDUB_AVAILABLE = True
except ImportError:
    PYDUB_AVAILABLE = False
    print("⚠️  pydub未安装，音频格式转换功能受限")


class AudioConverter:
    """
    音频格式转换器
    支持MP3、WAV、OGG等格式转换
    """

    @staticmethod
    def convert_to_wav(input_path: str, output_path: str = None) -> str:
        """
        转换为WAV格式
        Args:
            input_path: 输入文件路径
            output_path: 输出文件路径 (可选)
        Returns:
            输出文件路径
        """
        if not PYDUB_AVAILABLE:
            return input_path  # 无法转换，返回原文件

        try:
            # 读取音频文件
            audio = AudioSegment.from_file(input_path)

            # 确定输出路径
            if output_path is None:
                input_file = Path(input_path)
                output_path = str(input_file.with_suffix('.wav'))

            # 导出为WAV格式
            audio.export(output_path, format='wav')

            print(f"✅ 音频转换完成: {input_path} -> {output_path}")
            return output_path

        except Exception as e:
            print(f"❌ 音频转换失败: {e}")
            return input_path

    @staticmethod
    def mp3_to_wav_bytes(mp3_data: bytes) -> bytes:
        """
        MP3数据转换为WAV数据
        Args:
            mp3_data: MP3格式的音频数据
        Returns:
            WAV格式的音频数据
        """
        if not PYDUB_AVAILABLE:
            return mp3_data

        try:
            # 创建临时文件
            with tempfile.NamedTemporaryFile(suffix='.mp3', delete=False) as tmp_mp3:
                tmp_mp3.write(mp3_data)
                tmp_mp3_path = tmp_mp3.name

            # 转换为WAV
            wav_path = AudioConverter.convert_to_wav(tmp_mp3_path)

            # 读取WAV数据
            with open(wav_path, 'rb') as f:
                wav_data = f.read()

            # 清理临时文件
            os.unlink(tmp_mp3_path)
            if wav_path != tmp_mp3_path:
                os.unlink(wav_path)

            return wav_data

        except Exception as e:
            print(f"❌ MP3转WAV失败: {e}")
            return mp3_data

    @staticmethod
    def get_audio_info(filepath: str) -> dict:
        """
        获取音频文件信息
        Args:
            filepath: 音频文件路径
        Returns:
            音频信息字典
        """
        if not PYDUB_AVAILABLE:
            return {}

        try:
            audio = AudioSegment.from_file(filepath)
            return {
                'duration': len(audio) / 1000.0,  # 秒
                'channels': audio.channels,
                'sample_width': audio.sample_width,
                'frame_rate': audio.frame_rate,
                'frame_count': audio.frame_count(),
                'format': 'wav'  # 假设为WAV格式
            }
        except Exception as e:
            print(f"❌ 获取音频信息失败: {e}")
            return {}
