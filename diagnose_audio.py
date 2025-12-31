#!/usr/bin/env python3
"""
音频生成诊断工具
找出音频生成问题的根本原因
"""

import sys
import os
import numpy as np
import wave
import struct
from pathlib import Path


def check_audio_file(filepath):
    """检查音频文件"""
    print(f"🔍 检查音频文件: {filepath}")

    if not os.path.exists(filepath):
        print("  ❌ 文件不存在")
        return False

    try:
        with wave.open(filepath, 'rb') as wav:
            # 读取文件头信息
            params = wav.getparams()
            print(f"  ✅ WAV文件头正常")
            print(f"     声道数: {params.nchannels}")
            print(f"     采样宽度: {params.sampwidth} 字节")
            print(f"     采样率: {params.framerate} Hz")
            print(f"     帧数: {params.nframes}")
            print(f"     时长: {params.nframes / params.framerate:.2f} 秒")

            # 读取音频数据
            frames = wav.readframes(params.nframes)

            if len(frames) == 0:
                print("  ❌ 音频数据为空")
                return False

            # 转换为numpy数组
            dtype = np.int16 if params.sampwidth == 2 else np.int8
            audio_data = np.frombuffer(frames, dtype=dtype)

            print(f"  ✅ 音频数据长度: {len(audio_data)} 样本")
            print(f"     最小值: {np.min(audio_data)}")
            print(f"     最大值: {np.max(audio_data)}")
            print(f"     平均值: {np.mean(audio_data):.2f}")
            print(f"     标准差: {np.std(audio_data):.2f}")

            # 检查是否为静音
            if np.all(audio_data == 0):
                print("  ⚠️ 警告: 音频数据全为零（静音）")
                return False

            # 检查幅度是否过小
            max_amplitude = np.max(np.abs(audio_data))
            if max_amplitude < 100:  # 对于16位音频，100很小
                print(f"  ⚠️ 警告: 音频幅度过小 ({max_amplitude})")

            # 检查是否为常数
            if np.std(audio_data) < 10:
                print("  ⚠️ 警告: 音频变化很小，可能是常数信号")

            return True

    except Exception as e:
        print(f"  ❌ 读取文件失败: {e}")
        return False


def test_simple_sine_wave():
    """测试生成简单的正弦波"""
    print("\n🎵 生成测试正弦波...")

    sample_rate = 22050
    duration = 2.0
    frequency = 440  # A4

    # 生成时间轴
    t = np.linspace(0, duration, int(sample_rate * duration), endpoint=False)

    # 生成正弦波
    audio = 0.7 * np.sin(2 * np.pi * frequency * t)

    # 淡入淡出
    fade_samples = int(0.05 * sample_rate)
    audio[:fade_samples] *= np.linspace(0, 1, fade_samples)
    audio[-fade_samples:] *= np.linspace(1, 0, fade_samples)

    # 转换为16位整数
    audio_int16 = (audio * 32767).astype(np.int16)

    # 保存文件
    test_file = "test_sine.wav"
    with wave.open(test_file, 'wb') as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(sample_rate)
        wav_file.writeframes(audio_int16.tobytes())

    print(f"✅ 测试正弦波已保存: {test_file}")

    # 验证文件
    return check_audio_file(test_file)


def test_audio_playback():
    """测试音频播放"""
    print("\n🔊 测试音频播放...")

    try:
        # 尝试使用simpleaudio播放
        import simpleaudio as sa

        # 生成测试音
        sample_rate = 22050
        duration = 1.0
        t = np.linspace(0, duration, int(sample_rate * duration), endpoint=False)
        audio = 0.5 * np.sin(2 * np.pi * 440 * t)
        audio_int16 = (audio * 32767).astype(np.int16)

        # 播放
        print("▶️  播放440Hz测试音...")
        play_obj = sa.play_buffer(audio_int16, 1, 2, sample_rate)
        play_obj.wait_done()

        print("✅ 音频播放测试通过")
        return True

    except ImportError:
        print("⚠️  simpleaudio未安装，无法测试播放")
        print("💡 安装: pip install simpleaudio")
        return False
    except Exception as e:
        print(f"❌ 播放测试失败: {e}")
        return False


def analyze_system_audio():
    """分析系统音频环境"""
    print("\n🖥️  系统音频环境分析...")

    # 检查操作系统
    import platform
    system = platform.system()
    print(f"  操作系统: {system}")

    # 检查Python版本
    print(f"  Python版本: {sys.version}")

    # 检查numpy版本
    print(f"  NumPy版本: {np.__version__}")

    # 检查音频库
    try:
        import wave
        print(f"  wave模块: ✓ 可用")
    except:
        print(f"  wave模块: ✗ 不可用")

    # 检查权限
    test_dir = "audio_files/test"
    os.makedirs(test_dir, exist_ok=True)
    test_file = os.path.join(test_dir, "test_permission.wav")

    try:
        with wave.open(test_file, 'wb') as f:
            f.setnchannels(1)
            f.setsampwidth(2)
            f.setframerate(22050)
            f.writeframes(b'\x00\x00')
        os.remove(test_file)
        print(f"  文件写入权限: ✓ 正常")
    except Exception as e:
        print(f"  文件写入权限: ✗ 异常 ({e})")

    return True


def main():
    print("=" * 60)
    print("🔊 音频生成诊断工具")
    print("=" * 60)

    # 检查系统环境
    analyze_system_audio()

    # 测试简单正弦波
    sine_test_ok = test_simple_sine_wave()

    # 测试音频播放
    playback_test_ok = test_audio_playback()

    # 检查现有音频文件
    print("\n📁 检查现有音频文件...")

    audio_dirs = ['audio_files/generated', 'audio_files/uploads']

    for audio_dir in audio_dirs:
        if os.path.exists(audio_dir):
            print(f"\n检查目录: {audio_dir}")
            wav_files = list(Path(audio_dir).glob("*.wav"))

            if wav_files:
                for wav_file in wav_files[:3]:  # 检查前3个文件
                    check_audio_file(str(wav_file))
            else:
                print("  未找到WAV文件")
        else:
            print(f"\n目录不存在: {audio_dir}")

    print("\n" + "=" * 60)
    print("📊 诊断结果:")

    if sine_test_ok:
        print("✅ 基本音频生成功能正常")
    else:
        print("❌ 基本音频生成功能异常")

    if playback_test_ok:
        print("✅ 音频播放功能正常")
    else:
        print("⚠️  音频播放功能未测试或异常")

    print("\n💡 建议操作:")

    if not sine_test_ok:
        print("1. 🔧 检查NumPy安装: pip install --upgrade numpy")
        print("2. 🔧 检查wave模块是否正常工作")
        print("3. 🔧 检查文件系统权限")
    else:
        print("1. ✅ 基本音频功能正常，问题可能在语音合成算法")
        print("2. 🔧 尝试使用新的语音合成器")
        print("3. 🔧 检查音频数据是否被正确处理")

    print("\n📝 如果需要进一步帮助，请提供:")
    print("   - 完整的错误信息")
    print("   - 生成的音频文件")
    print("   - 系统环境信息")

    return 0 if sine_test_ok else 1


if __name__ == '__main__':
    sys.exit(main())