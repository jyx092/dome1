"""
主音频生成器 - 集成TTS API
"""

import os
import base64
from pathlib import Path

from config import config
from utils.tts_manager import TTSManager, tts_manager
from utils.audio_converter import AudioConverter


class AudioGenerator:
    """
    音频生成器 - 集成在线TTS API
    """

    def __init__(self):
        self.sample_rate = config.DEFAULT_SAMPLE_RATE
        self.tts_manager = tts_manager

        # 保留本地合成器作为备份
        try:
            from .local_synthesizer import LocalSynthesizer
            self.local_synth = LocalSynthesizer()
            self.local_synth_available = True
        except:
            self.local_synth_available = False
            print("⚠️  本地合成器不可用，将仅使用在线TTS")

    def generate_from_text(self, text, voice_id='default', use_tts=True):
        """
        生成音频（优先使用在线TTS）
        Args:
            text: 要合成的文本
            voice_id: 声音ID
            use_tts: 是否使用在线TTS
        Returns:
            tuple: (音频文件路径, 错误信息)
        """
        try:
            if not text or len(text.strip()) == 0:
                return None, "文本内容为空"

            print(f"🎤 合成语音: '{text[:50]}...'")

            # 优先使用在线TTS
            if use_tts:
                audio_path, error = self.tts_manager.generate_speech(
                    text, voice_id, language='zh-CN'
                )

                if not error:
                    # 转换为WAV格式（如果需要的話）
                    if audio_path.endswith('.mp3'):
                        wav_path = AudioConverter.convert_to_wav(audio_path)
                        if wav_path != audio_path:
                            # 可以选择删除原MP3文件
                            pass
                        return wav_path, None
                    return audio_path, None

                print(f"⚠️  TTS失败，使用本地合成: {error}")

            # 降级到本地合成
            if self.local_synth_available:
                return self.local_synth.generate(text, voice_id)
            else:
                return None, "没有可用的语音合成方法"

        except Exception as e:
            print(f"❌ 音频生成错误: {e}")
            import traceback
            traceback.print_exc()
            return None, f"音频生成错误: {str(e)}"

    def generate_with_provider(self, text, provider='google', voice_id='default'):
        """
        使用指定提供商生成音频
        Args:
            text: 要合成的文本
            provider: TTS提供商 (google, azure, edge, aws, baidu)
            voice_id: 声音ID
        Returns:
            tuple: (音频文件路径, 错误信息)
        """
        from utils.tts_manager import TTSProvider

        provider_map = {
            'google': TTSProvider.GOOGLE,
            'azure': TTSProvider.AZURE,
            'edge': TTSProvider.EDGE,
            'aws': TTSProvider.AWS,
            'baidu': TTSProvider.BAIDU,
        }

        if provider not in provider_map:
            return None, f"不支持的TTS提供商: {provider}"

        # 临时修改提供商优先级
        original_priority = self.tts_manager.provider_priority
        self.tts_manager.provider_priority = [provider_map[provider]]

        try:
            return self.generate_from_text(text, voice_id, use_tts=True)
        finally:
            # 恢复原优先级
            self.tts_manager.provider_priority = original_priority

    def audio_to_base64(self, audio_path):
        """音频转base64"""
        try:
            if not os.path.exists(audio_path):
                return None

            with open(audio_path, 'rb') as f:
                audio_bytes = f.read()

            return base64.b64encode(audio_bytes).decode('utf-8')
        except Exception as e:
            print(f"❌ 音频转base64失败: {e}")
            return None

    def get_available_voices(self):
        """获取可用声音列表"""
        # 优先返回TTS管理器的声音列表
        tts_voices = self.tts_manager.get_available_voices()

        if tts_voices:
            return tts_voices

        # 如果没有TTS声音，返回本地声音
        if self.local_synth_available:
            return self.local_synth.get_available_voices()

        # 默认声音
        return [{'id': 'default', 'name': '默认声音'}]


# 保留的本地合成器（作为备份）
class LocalSynthesizer:
    """本地语音合成器（备份用）"""

    def __init__(self):
        import numpy as np
        self.sample_rate = config.DEFAULT_SAMPLE_RATE

    def generate(self, text, voice_id='default'):
        """生成简单音频"""
        try:
            from datetime import datetime

            # 生成文件名
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"local_{voice_id}_{timestamp}.wav"
            output_path = config.PATHS['generated'] / filename

            print(f"🔧 使用本地合成器: '{text[:30]}...'")

            # 生成简单音频（纯音）
            import wave
            duration = min(max(len(text) * 0.2, 0.8), 3.0)
            t = np.linspace(0, duration, int(self.sample_rate * duration), False)

            # 简单的混合频率
            audio = 0.5 * np.sin(2 * np.pi * 220 * t)
            audio += 0.3 * np.sin(2 * np.pi * 440 * t)
            audio += 0.2 * np.sin(2 * np.pi * 660 * t)

            # 淡入淡出
            fade = int(0.05 * self.sample_rate)
            audio[:fade] *= np.linspace(0, 1, fade)
            audio[-fade:] *= np.linspace(1, 0, fade)

            # 保存
            audio_int16 = (audio * 32767).astype(np.int16)

            output_path.parent.mkdir(parents=True, exist_ok=True)
            with wave.open(str(output_path), 'wb') as wav:
                wav.setnchannels(1)
                wav.setsampwidth(2)
                wav.setframerate(self.sample_rate)
                wav.writeframes(audio_int16.tobytes())

            return str(output_path), None

        except Exception as e:
            return None, str(e)

    def get_available_voices(self):
        """获取本地声音列表"""
        return [
            {'id': 'default', 'name': '本地合成声音', 'description': '基本音频合成'}
        ]


# 创建全局实例
audio_generator = AudioGenerator()