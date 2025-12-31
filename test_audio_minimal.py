#!/usr/bin/env python3
"""
最小音频测试
直接测试音频生成，不依赖其他模块
"""

import numpy as np
import wave
import os
from datetime import datetime

def create_test_audio():
    """创建测试音频"""
    try:
        # 创建输出目录
        os.makedirs("audio_files/generated", exist_ok=True)

        # 生成文件名
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"test_direct_{timestamp}.wav"
        output_path = f"audio_files/generated/{filename}"

        print(f"🔊 生成直接测试音频...")

        # 参数
        sample_rate = 22050
        duration = 2.0
        pitch = 220  # 直接使用数值，不依赖配置文件

        # 生成时间轴
        t = np.linspace(0, duration, int(sample_rate * duration), endpoint=False)

        # 生成音频
        audio = 0.7 * np.sin(2 * np.pi * pitch * t)

        # 添加谐波
        harmonics = [0.3, 0.1, 0.05]
        for i, amp in enumerate(harmonics, start=2):
            if amp > 0:
                harmonic_freq = pitch * i
                audio += amp * np.sin(2 * np.pi * harmonic_freq * t)

        # 淡入淡出
        fade_samples = int(0.05 * sample_rate)
        if fade_samples > 0 and len(audio) > fade_samples * 2:
            fade_in = np.linspace(0, 1, fade_samples)
            fade_out = np.linspace(1, 0, fade_samples)
            audio[:fade_samples] *= fade_in
            audio[-fade_samples:] *= fade_out

        # 归一化
        max_val = np.max(np.abs(audio))
        if max_val > 0:
            audio = audio / max_val * 0.8

        # 保存
        audio_int16 = (audio * 32767).astype(np.int16)

        with wave.open(output_path, 'wb') as wav_file:
            wav_file.setnchannels(1)
            wav_file.setsampwidth(2)
            wav_file.setframerate(sample_rate)
            wav_file.writeframes(audio_int16.tobytes())

        print(f"✅ 直接测试音频已保存: {output_path}")

        # 验证
        if os.path.exists(output_path):
            file_size = os.path.getsize(output_path)
            print(f"   文件大小: {file_size} 字节")

            # 尝试播放
            try:
                import simpleaudio as sa
                play_obj = sa.play_buffer(audio_int16, 1, 2, sample_rate)
                print("   尝试播放音频... (2秒)")
                play_obj.wait_done()
            except ImportError:
                print("   ⚠️  simpleaudio未安装，无法自动播放")
            except Exception as e:
                print(f"   ⚠️  播放失败: {e}")

        return True

    except Exception as e:
        print(f"❌ 创建测试音频失败: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("=" * 60)
    print("🔊 最小音频测试")
    print("=" * 60)

    # 检查NumPy
    try:
        import numpy as np
        print(f"✅ NumPy版本: {np.__version__}")
    except ImportError:
        print("❌ NumPy未安装")
        print("💡 安装: pip install numpy")
        exit(1)

    # 运行测试
    success = create_test_audio()

    if success:
        print("
✅ 测试成功！")
        print("💡 如果这个音频可以播放，说明基础音频功能正常")
        print("💡 问题可能在声音配置文件或音频生成器代码")
    else:
        print("
❌ 测试失败")
        print("💡 检查NumPy安装和文件权限")

    print("=" * 60)
