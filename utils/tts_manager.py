"""
TTS管理器
集成多个在线TTS API，提供高质量语音合成
"""

import os
import base64
import hashlib
import json
import tempfile
import time
from pathlib import Path
from typing import Optional, Tuple
from dataclasses import dataclass
from enum import Enum

from config import config
from utils.file_manager import file_manager


class TTSProvider(Enum):
    """TTS提供商枚举"""
    GOOGLE = "google"
    AZURE = "azure"
    AWS = "aws"
    BAIDU = "baidu"
    EDGE = "edge"
    LOCAL = "local"


@dataclass
class TTSConfig:
    """TTS配置"""
    provider: TTSProvider
    language: str = "zh-CN"
    voice: str = ""
    rate: int = 0  # 语速 (-100 到 100)
    pitch: int = 0  # 音高 (-100 到 100)
    volume: float = 1.0  # 音量 (0.0 到 1.0)


class TTSManager:
    """
    TTS管理器
    支持多个TTS提供商，自动降级，缓存管理
    """

    def __init__(self):
        self.provider_priority = self._get_provider_priority()
        self.cache_enabled = config.TTS_CACHE_ENABLED
        self.cache_dir = config.PATHS['tts_cache']
        self._init_cache_dir()

    def _get_provider_priority(self):
        """获取提供商优先级"""
        # 根据配置确定优先级
        configured = config.TTS_PROVIDER.lower()

        if configured == 'google':
            return [TTSProvider.GOOGLE, TTSProvider.EDGE, TTSProvider.AZURE, TTSProvider.LOCAL]
        elif configured == 'azure':
            return [TTSProvider.AZURE, TTSProvider.GOOGLE, TTSProvider.EDGE, TTSProvider.LOCAL]
        elif configured == 'aws':
            return [TTSProvider.AWS, TTSProvider.AZURE, TTSProvider.GOOGLE, TTSProvider.LOCAL]
        elif configured == 'baidu':
            return [TTSProvider.BAIDU, TTSProvider.GOOGLE, TTSProvider.EDGE, TTSProvider.LOCAL]
        elif configured == 'edge':
            return [TTSProvider.EDGE, TTSProvider.GOOGLE, TTSProvider.AZURE, TTSProvider.LOCAL]
        else:
            return [TTSProvider.GOOGLE, TTSProvider.EDGE, TTSProvider.LOCAL]

    def _init_cache_dir(self):
        """初始化缓存目录"""
        if self.cache_enabled:
            self.cache_dir.mkdir(parents=True, exist_ok=True)

    def generate_speech(self, text: str, voice_id: str = 'default',
                        language: str = 'zh-CN') -> Tuple[Optional[str], Optional[str]]:
        """
        生成语音
        Args:
            text: 要合成的文本
            voice_id: 声音ID
            language: 语言代码
        Returns:
            tuple: (音频文件路径, 错误信息)
        """
        try:
            if not text or len(text.strip()) == 0:
                return None, "文本内容为空"

            # 检查缓存
            cache_key = self._get_cache_key(text, voice_id, language)
            if self.cache_enabled:
                cached_file = self._get_cached_file(cache_key)
                if cached_file:
                    print(f"✅ 使用缓存语音: {text[:30]}...")
                    return cached_file, None

            # 生成文件名
            timestamp = int(time.time())
            filename = f"tts_{voice_id}_{timestamp}.mp3"
            output_path = config.PATHS['generated'] / filename

            # 尝试各个TTS提供商
            audio_data = None
            used_provider = None

            for provider in self.provider_priority:
                try:
                    print(f"🔊 尝试使用 {provider.value} TTS: '{text[:50]}...'")

                    if provider == TTSProvider.GOOGLE:
                        audio_data = self._google_tts(text, language)
                    elif provider == TTSProvider.EDGE:
                        audio_data = self._edge_tts(text, language, voice_id)
                    elif provider == TTSProvider.AZURE:
                        audio_data = self._azure_tts(text, language, voice_id)
                    elif provider == TTSProvider.AWS:
                        audio_data = self._aws_tts(text, language, voice_id)
                    elif provider == TTSProvider.BAIDU:
                        audio_data = self._baidu_tts(text, language)
                    elif provider == TTSProvider.LOCAL:
                        # 降级到本地合成
                        from .audio_generator import audio_generator
                        temp_path, error = audio_generator.generate_from_text(text, voice_id)
                        if not error:
                            # 读取生成的WAV文件
                            with open(temp_path, 'rb') as f:
                                audio_data = f.read()

                    if audio_data:
                        used_provider = provider
                        break

                except Exception as e:
                    print(f"❌ {provider.value} TTS 失败: {e}")
                    continue

            if not audio_data:
                return None, "所有TTS提供商都失败了"

            # 保存音频文件
            output_path.parent.mkdir(parents=True, exist_ok=True)
            with open(output_path, 'wb') as f:
                f.write(audio_data)

            print(f"✅ {used_provider.value} TTS 成功: {output_path}")

            # 保存到缓存
            if self.cache_enabled and used_provider != TTSProvider.LOCAL:
                self._save_to_cache(cache_key, audio_data)

            return str(output_path), None

        except Exception as e:
            print(f"❌ TTS生成失败: {e}")
            import traceback
            traceback.print_exc()
            return None, f"TTS生成失败: {str(e)}"

    def _get_cache_key(self, text: str, voice_id: str, language: str) -> str:
        """生成缓存键"""
        content = f"{text}|{voice_id}|{language}"
        return hashlib.md5(content.encode('utf-8')).hexdigest()

    def _get_cached_file(self, cache_key: str) -> Optional[str]:
        """获取缓存文件"""
        cache_file = self.cache_dir / f"{cache_key}.mp3"
        if cache_file.exists():
            # 检查缓存是否过期
            cache_age = time.time() - cache_file.stat().st_mtime
            if cache_age < config.TTS_CACHE_MAX_AGE:
                return str(cache_file)
            else:
                # 删除过期缓存
                cache_file.unlink()
        return None

    def _save_to_cache(self, cache_key: str, audio_data: bytes):
        """保存到缓存"""
        try:
            cache_file = self.cache_dir / f"{cache_key}.mp3"
            with open(cache_file, 'wb') as f:
                f.write(audio_data)
        except Exception as e:
            print(f"⚠️ 缓存保存失败: {e}")

    def _google_tts(self, text: str, language: str) -> Optional[bytes]:
        """使用Google TTS"""
        try:
            from gtts import gTTS
            from io import BytesIO

            # 创建临时文件对象
            mp3_fp = BytesIO()

            # 生成语音
            tts = gTTS(text=text, lang=language,
                       tld=config.GOOGLE_TTS_TLD, slow=False)
            tts.write_to_fp(mp3_fp)

            mp3_fp.seek(0)
            return mp3_fp.read()

        except ImportError:
            print("⚠️  gTTS未安装，跳过Google TTS")
            return None
        except Exception as e:
            print(f"❌ Google TTS错误: {e}")
            return None

    def _edge_tts(self, text: str, language: str, voice_id: str) -> Optional[bytes]:
        """使用Microsoft Edge TTS"""
        try:
            import edge_tts
            import asyncio
            from io import BytesIO

            # 选择语音
            voice = voice_id if voice_id != 'default' else config.EDGE_TTS_VOICE

            async def generate():
                tts = edge_tts.Communicate(text=text, voice=voice)
                mp3_data = b''
                async for chunk in tts.stream():
                    if chunk["type"] == "audio":
                        mp3_data += chunk["data"]
                return mp3_data

            # 运行异步函数
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            try:
                audio_data = loop.run_until_complete(generate())
            finally:
                loop.close()

            return audio_data

        except ImportError:
            print("⚠️  edge-tts未安装，跳过Edge TTS")
            return None
        except Exception as e:
            print(f"❌ Edge TTS错误: {e}")
            return None

    def _azure_tts(self, text: str, language: str, voice_id: str) -> Optional[bytes]:
        """使用Azure Cognitive Services TTS"""
        try:
            import azure.cognitiveservices.speech as speechsdk

            if not config.AZURE_SPEECH_KEY:
                print("⚠️  Azure语音密钥未配置")
                return None

            # 配置语音
            speech_config = speechsdk.SpeechConfig(
                subscription=config.AZURE_SPEECH_KEY,
                region=config.AZURE_SPEECH_REGION
            )

            # 设置语言和语音
            if voice_id != 'default':
                speech_config.speech_synthesis_voice_name = voice_id
            else:
                # 根据语言选择默认语音
                if language.startswith('zh'):
                    speech_config.speech_synthesis_voice_name = "zh-CN-XiaoxiaoNeural"
                else:
                    speech_config.speech_synthesis_voice_name = "en-US-JennyNeural"

            # 创建音频流
            stream = speechsdk.audio.AudioOutputStream(stream=speechsdk.audio.PushAudioOutputStream())

            # 配置音频输出
            audio_config = speechsdk.audio.AudioConfig(stream=stream)

            # 创建语音合成器
            synthesizer = speechsdk.SpeechSynthesizer(
                speech_config=speech_config,
                audio_config=audio_config
            )

            # 合成语音
            result = synthesizer.speak_text_async(text).get()

            if result.reason == speechsdk.ResultReason.SynthesizingAudioCompleted:
                return result.audio_data
            else:
                print(f"❌ Azure TTS失败: {result.reason}")
                return None

        except ImportError:
            print("⚠️  azure-cognitiveservices-speech未安装，跳过Azure TTS")
            return None
        except Exception as e:
            print(f"❌ Azure TTS错误: {e}")
            return None

    def _aws_tts(self, text: str, language: str, voice_id: str) -> Optional[bytes]:
        """使用AWS Polly TTS"""
        try:
            import boto3
            from io import BytesIO

            if not config.AWS_ACCESS_KEY or not config.AWS_SECRET_KEY:
                print("⚠️  AWS凭证未配置")
                return None

            # 创建Polly客户端
            polly = boto3.client(
                'polly',
                aws_access_key_id=config.AWS_ACCESS_KEY,
                aws_secret_access_key=config.AWS_SECRET_KEY,
                region_name=config.AWS_REGION
            )

            # 选择语音
            if voice_id != 'default':
                voice = voice_id
            else:
                # 根据语言选择默认语音
                if language.startswith('zh'):
                    voice = "Zhiyu"  # 中文普通话
                else:
                    voice = "Joanna"  # 英文女声

            # 合成语音
            response = polly.synthesize_speech(
                Text=text,
                OutputFormat='mp3',
                VoiceId=voice,
                Engine='neural'  # 使用神经引擎
            )

            # 读取音频流
            if "AudioStream" in response:
                audio_stream = response["AudioStream"]
                audio_data = audio_stream.read()
                return audio_data
            else:
                print("❌ AWS Polly未返回音频流")
                return None

        except ImportError:
            print("⚠️  boto3未安装，跳过AWS TTS")
            return None
        except Exception as e:
            print(f"❌ AWS TTS错误: {e}")
            return None

    def _baidu_tts(self, text: str, language: str) -> Optional[bytes]:
        """使用百度TTS"""
        try:
            from aip import AipSpeech

            if not config.BAIDU_APP_ID:
                print("⚠️  百度TTS配置未设置")
                return None

            # 创建客户端
            client = AipSpeech(
                config.BAIDU_APP_ID,
                config.BAIDU_API_KEY,
                config.BAIDU_SECRET_KEY
            )

            # 合成参数
            if language.startswith('zh'):
                lang = 'zh'
                voice = 0  # 0为女声，1为男声
            else:
                lang = 'en'
                voice = 3  # 英文女声

            # 合成语音
            result = client.synthesis(
                text,
                lang=lang,
                ctp=1,
                spd=5,  # 语速 (0-15)
                pit=5,  # 音调 (0-15)
                vol=5,  # 音量 (0-15)
                per=voice  # 发音人
            )

            # 检查错误
            if isinstance(result, dict):
                print(f"❌ 百度TTS错误: {result}")
                return None

            return result

        except ImportError:
            print("⚠️  百度AIP未安装，跳过百度TTS")
            return None
        except Exception as e:
            print(f"❌ 百度TTS错误: {e}")
            return None

    def get_available_voices(self):
        """获取可用声音列表"""
        voices = [
            {'id': 'default', 'name': '默认语音', 'language': 'zh-CN', 'provider': 'google'},
            {'id': 'google-zh', 'name': 'Google中文', 'language': 'zh-CN', 'provider': 'google'},
            {'id': 'google-en', 'name': 'Google英文', 'language': 'en-US', 'provider': 'google'},
            {'id': 'zh-CN-XiaoxiaoNeural', 'name': '微软晓晓(中文)', 'language': 'zh-CN', 'provider': 'azure'},
            {'id': 'zh-CN-YunxiNeural', 'name': '微软云希(中文男声)', 'language': 'zh-CN', 'provider': 'azure'},
            {'id': 'en-US-JennyNeural', 'name': '微软Jenny(英文)', 'language': 'en-US', 'provider': 'azure'},
            {'id': 'zh-CN-XiaoxiaoNeural', 'name': 'Edge晓晓', 'language': 'zh-CN', 'provider': 'edge'},
            {'id': 'zh-CN-YunxiNeural', 'name': 'Edge云希', 'language': 'zh-CN', 'provider': 'edge'},
        ]

        # 根据启用的提供商过滤
        enabled_providers = [p.value for p in self.provider_priority]
        filtered_voices = [v for v in voices if v['provider'] in enabled_providers]

        return filtered_voices


# 创建全局TTS管理器实例
tts_manager = TTSManager()