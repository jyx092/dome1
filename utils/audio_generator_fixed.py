"""
安全的音频生成器
防止键错误，提供稳定的音频生成
"""

import os
import base64
import numpy as np
import wave
import json
from datetime import datetime
from pathlib import Path
from config import config


class AudioGenerator:
    """
    安全的音频生成器
    使用防御性编程防止键错误
    """

    def __init__(self):
        self.sample_rate = config.DEFAULT_SAMPLE_RATE
        self.voice_profiles = self._load_voice_profiles()

    def _load_voice_profiles(self):
        """安全加载声音配置"""
        try:
            voices_file = config.DATA_FILES['voices']
            if voices_file.exists():
                with open(voices_file, 'r', encoding='utf-8') as f:
                    voices = json.load(f)

                # 验证并修复每个配置
                for voice_id, profile in voices.items():
                    profile = self._validate_voice_profile(profile)
                    voices[voice_id] = profile

                return voices
        except Exception as e:
            print(f"✗ 加载声音配置失败: {e}")

        # 返回默认配置
        return self._get_default_voices()

    def _validate_voice_profile(self, profile):
        """验证和修复声音配置"""
        if not isinstance(profile, dict):
            profile = {}

        # 确保有所有必要键
        defaults = {
            'id': 'unknown',
            'name': '未命名',
            'description': '',
            'is_default': False,
            'created_at': datetime.now().isoformat(),
            'base_freq': 220,
            'pitch': 220,  # 确保有 pitch
            'harmonics': [0.3, 0.1, 0.05],
            'vibrato_depth': 0.01,
            'vibrato_rate': 5,
            'adsr': [0.05, 0.2, 0.7, 0.3]
        }

        for key, default in defaults.items():
            if key not in profile:
                profile[key] = default

        return profile

    def _get_default_voices(self):
        """获取默认声音配置"""
        return {
            'default': {
                'id': 'default',
                'name': '默认系统声音',
                'description': '系统默认的合成声音',
                'is_default': True,
                'created_at': datetime.now().isoformat(),
                'base_freq': 220,
                'pitch': 220,
                'harmonics': [0.3, 0.1, 0.05],
                'vibrato_depth': 0.01,
                'vibrato_rate': 5,
                'adsr': [0.05, 0.2, 0.7, 0.3]
            }
        }

    def generate_from_text(self, text, voice_id='default'):
        """
        安全生成音频
        使用防御性访问防止键错误
        """
        try:
            if not text or len(text.strip()) == 0:
                return None, "文本内容为空"

            # 验证声音ID
            if voice_id not in self.voice_profiles:
                print(f"⚠️  声音ID '{voice_id}' 不存在，使用默认声音")
                voice_id = 'default'

            voice_profile = self.voice_profiles[voice_id]

            # 安全获取参数
            pitch = voice_profile.get('pitch', voice_profile.get('base_freq', 220))
            harmonics = voice_profile.get('harmonics', [0.3, 0.1, 0.05])
            vibrato_depth = voice_profile.get('vibrato_depth', 0.01)
            vibrato_rate = voice_profile.get('vibrato_rate', 5)
            adsr = voice_profile.get('adsr', [0.05, 0.2, 0.7, 0.3])

            # 生成文件名
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"audio_{voice_id}_{timestamp}.wav"
            output_path = config.PATHS['generated'] / filename

            print(f"🎵 生成音频: '{text[:30]}...'")
            print(f"    声音: {voice_id}, 音高: {pitch}Hz")

            # 生成音频数据
            audio_data = self._create_safe_audio(text, pitch, harmonics, vibrato_depth, vibrato_rate, adsr)

            if audio_data is None or len(audio_data) == 0:
                return None, "音频生成失败"

            # 保存文件
            if self._save_wav_file(str(output_path), audio_data):
                return str(output_path), None
            else:
                return None, "保存文件失败"

        except Exception as e:
            print(f"❌ 生成音频错误: {e}")
            import traceback
            traceback.print_exc()
            return None, f"生成音频错误: {str(e)}"

    def _create_safe_audio(self, text, pitch, harmonics, vibrato_depth, vibrato_rate, adsr):
        """
        创建安全的音频数据
        """
        try:
            # 计算时长
            duration = self._calculate_duration(text)

            # 生成时间轴
            total_samples = int(self.sample_rate * duration)
            t = np.linspace(0, duration, total_samples, endpoint=False)

            # 生成基频（带颤音）
            vibrato = vibrato_depth * np.sin(2 * np.pi * vibrato_rate * t)
            frequency = pitch * (1 + vibrato)

            # 生成基础音频
            audio = np.sin(2 * np.pi * frequency * t)

            # 添加谐波
            for i, amp in enumerate(harmonics, start=2):
                if amp > 0:
                    harmonic_freq = frequency * i
                    audio += amp * np.sin(2 * np.pi * harmonic_freq * t)

            # 应用ADSR包络
            envelope = self._create_adsr_envelope(len(audio), adsr)
            audio = audio * envelope

            # 淡入淡出
            fade_samples = int(0.05 * self.sample_rate)
            if fade_samples > 0 and len(audio) > fade_samples * 2:
                fade_in = np.linspace(0, 1, fade_samples)
                fade_out = np.linspace(1, 0, fade_samples)
                audio[:fade_samples] *= fade_in
                audio[-fade_samples:] *= fade_out

            # 归一化
            max_val = np.max(np.abs(audio))
            if max_val > 0:
                audio = audio / max_val * 0.8

            return audio.astype(np.float32)

        except Exception as e:
            print(f"❌ 创建音频失败: {e}")
            return self._create_fallback_audio()

    def _calculate_duration(self, text):
        """计算音频时长"""
        char_count = len(text)
        duration = char_count * 0.2
        return max(0.8, min(duration, 5.0))

    def _create_adsr_envelope(self, num_samples, adsr):
        """创建ADSR包络"""
        attack, decay, sustain, release = adsr

        attack_samples = int(num_samples * attack)
        decay_samples = int(num_samples * decay)
        release_samples = int(num_samples * release)
        sustain_samples = num_samples - attack_samples - decay_samples - release_samples

        # 确保sustain_samples不为负
        if sustain_samples < 0:
            total = attack + decay + release
            attack_samples = int(num_samples * attack / total)
            decay_samples = int(num_samples * decay / total)
            release_samples = num_samples - attack_samples - decay_samples
            sustain_samples = 0

        envelope = np.ones(num_samples)

        # 攻击段
        if attack_samples > 0:
            envelope[:attack_samples] = np.linspace(0, 1, attack_samples)

        # 衰减段
        if decay_samples > 0:
            decay_start = attack_samples
            decay_end = decay_start + decay_samples
            decay_env = np.exp(-np.linspace(0, 3, decay_samples)) * (1 - sustain) + sustain
            envelope[decay_start:decay_end] = decay_env

        # 持续段
        if sustain_samples > 0:
            sustain_start = attack_samples + decay_samples
            sustain_end = sustain_start + sustain_samples
            envelope[sustain_start:sustain_end] = sustain

        # 释放段
        if release_samples > 0:
            release_start = num_samples - release_samples
            release_env = np.exp(-np.linspace(0, 3, release_samples)) * sustain
            envelope[release_start:] = release_env

        return envelope

    def _create_fallback_audio(self):
        """创建后备音频"""
        try:
            duration = 1.0
            t = np.linspace(0, duration, int(self.sample_rate * duration), False)

            # 简单的双音
            audio = 0.5 * np.sin(2 * np.pi * 220 * t)
            audio += 0.3 * np.sin(2 * np.pi * 440 * t)

            # 淡入淡出
            fade = int(0.05 * self.sample_rate)
            audio[:fade] *= np.linspace(0, 1, fade)
            audio[-fade:] *= np.linspace(1, 0, fade)

            # 归一化
            max_val = np.max(np.abs(audio))
            if max_val > 0:
                audio = audio / max_val * 0.7

            return audio.astype(np.float32)
        except:
            # 最后的备选
            return np.ones(22050, dtype=np.float32) * 0.1

    def _save_wav_file(self, filepath, audio_data):
        """保存WAV文件"""
        try:
            output_dir = Path(filepath).parent
            output_dir.mkdir(parents=True, exist_ok=True)

            # 转换为16位
            audio_int16 = (audio_data * 32767).astype(np.int16)

            with wave.open(filepath, 'wb') as wav_file:
                wav_file.setnchannels(1)
                wav_file.setsampwidth(2)
                wav_file.setframerate(self.sample_rate)
                wav_file.writeframes(audio_int16.tobytes())

            return True
        except Exception as e:
            print(f"❌ 保存WAV文件失败: {e}")
            return False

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
        """获取可用声音"""
        voices = []
        for voice_id, profile in self.voice_profiles.items():
            voices.append({
                'id': voice_id,
                'name': profile.get('name', voice_id),
                'pitch': profile.get('pitch', 220)
            })
        return voices


# 创建实例
audio_generator = AudioGenerator()
