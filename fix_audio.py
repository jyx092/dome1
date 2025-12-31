#!/usr/bin/env python3
"""
语音对话系统 - 音频生成修复脚本
修复音频生成异常问题
"""

import os
import sys
import subprocess
import numpy as np


def check_dependencies():
    """检查必要的依赖"""
    print("🔍 检查系统依赖...")

    dependencies = ['numpy', 'wave', 'json', 'math']

    for dep in dependencies:
        try:
            if dep == 'wave':
                import wave
            elif dep == 'json':
                import json
            elif dep == 'math':
                import math
            else:
                __import__(dep)
            print(f"✅ {dep}")
        except ImportError as e:
            print(f"❌ {dep}: {e}")
            return False

    # 检查numpy版本
    try:
        import numpy as np
        print(f"✅ numpy版本: {np.__version__}")

        # 测试numpy功能
        test_array = np.array([1.0, 2.0, 3.0], dtype=np.float32)
        if len(test_array) == 3:
            print("✅ numpy基本功能正常")
        else:
            print("⚠️ numpy可能有兼容性问题")

    except Exception as e:
        print(f"❌ numpy测试失败: {e}")
        return False

    return True


def check_audio_modules():
    """检查音频相关模块"""
    print("\n🔊 检查音频模块...")

    audio_modules = ['wave']

    for module in audio_modules:
        try:
            __import__(module)
            print(f"✅ {module}")
        except ImportError as e:
            print(f"❌ {module}: {e}")
            return False

    # 测试wave模块
    try:
        import wave
        import tempfile

        # 创建测试WAV文件
        with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as tmp:
            tmp_path = tmp.name

        # 写入测试数据
        sample_rate = 22050
        duration = 0.1
        t = np.linspace(0, duration, int(sample_rate * duration), False)
        audio_data = 0.5 * np.sin(2 * np.pi * 440 * t)  # 440Hz正弦波
        audio_int16 = (audio_data * 32767).astype(np.int16)

        with wave.open(tmp_path, 'wb') as wav_file:
            wav_file.setnchannels(1)
            wav_file.setsampwidth(2)
            wav_file.setframerate(sample_rate)
            wav_file.writeframes(audio_int16.tobytes())

        # 读取验证
        with wave.open(tmp_path, 'rb') as wav_file:
            frames = wav_file.getnframes()
            rate = wav_file.getframerate()

        print(f"✅ wave模块测试: 写入/读取 {frames} 帧, 采样率 {rate}Hz")

        # 清理
        os.unlink(tmp_path)

    except Exception as e:
        print(f"❌ wave模块测试失败: {e}")
        return False

    return True


def test_audio_generation():
    """测试音频生成"""
    print("\n🎵 测试音频生成...")

    try:
        # 导入修复后的音频生成器
        sys.path.insert(0, os.getcwd())

        from utils.audio_generator import AudioGenerator

        # 创建实例
        generator = AudioGenerator()

        # 运行测试
        success = generator.test_audio_generation()

        if success:
            print("✅ 音频生成测试通过")
            return True
        else:
            print("❌ 音频生成测试失败")
            return False

    except Exception as e:
        print(f"❌ 导入音频生成器失败: {e}")
        return False


def fix_permissions():
    """修复文件和目录权限"""
    print("\n🔧 修复文件权限...")

    directories = [
        'audio_files/uploads',
        'audio_files/generated',
        'audio_files/temp',
        'data'
    ]

    for directory in directories:
        if os.path.exists(directory):
            try:
                # 确保目录可写
                os.chmod(directory, 0o755)
                print(f"✅ 设置权限: {directory}")
            except Exception as e:
                print(f"⚠️ 无法设置权限 {directory}: {e}")


def check_system_audio():
    """检查系统音频设置"""
    print("\n🎧 检查系统音频设置...")

    try:
        # 尝试导入简单音频播放模块
        try:
            import simpleaudio as sa
            print("✅ simpleaudio 可用")

            # 测试播放
            sample_rate = 22050
            duration = 0.5
            t = np.linspace(0, duration, int(sample_rate * duration), False)
            audio = 0.5 * np.sin(2 * np.pi * 440 * t)
            audio_int16 = (audio * 32767).astype(np.int16)

            play_obj = sa.play_buffer(audio_int16, 1, 2, sample_rate)
            print("✅ 音频播放测试通过")

        except ImportError:
            print("⚠️ simpleaudio 不可用，将使用备选方案")

    except Exception as e:
        print(f"⚠️ 音频播放测试异常: {e}")


def main():
    """主修复函数"""
    print("=" * 60)
    print("🎤 语音对话系统 - 音频生成修复工具")
    print("=" * 60)

    # 检查当前目录
    required_files = ['app.py', 'config.py', 'utils/audio_generator.py']
    missing_files = []

    for file in required_files:
        if not os.path.exists(file):
            missing_files.append(file)

    if missing_files:
        print(f"❌ 缺少必要文件: {missing_files}")
        print("💡 请确保在项目根目录运行此脚本")
        return 1

    # 执行检查
    checks = [
        ("依赖检查", check_dependencies),
        ("音频模块检查", check_audio_modules),
        ("音频生成测试", test_audio_generation),
        ("权限修复", fix_permissions),
        ("系统音频检查", check_system_audio)
    ]

    results = []

    for check_name, check_func in checks:
        print(f"\n🔬 {check_name}:")
        try:
            result = check_func()
            results.append((check_name, result))
        except Exception as e:
            print(f"❌ 检查过程异常: {e}")
            results.append((check_name, False))

    # 汇总结果
    print("\n" + "=" * 60)
    print("📊 修复结果汇总:")
    print("=" * 60)

    passed = sum(1 for name, result in results if result)
    total = len(results)

    for name, result in results:
        status = "✅ 通过" if result else "❌ 失败"
        print(f"{name}: {status}")

    print(f"\n总计: {passed}/{total} 项通过")

    if passed == total:
        print("\n🎉 所有检查通过！音频生成功能应该正常工作。")
        print("\n🚀 现在可以运行系统:")
        print("   python run.py")
    else:
        print("\n⚠️ 部分检查未通过，可能需要手动修复。")
        print("\n💡 建议操作:")
        print("1. 确保已安装所有依赖: pip install -r requirements.txt")
        print("2. 检查系统音频设备是否正常")
        print("3. 查看控制台输出的详细错误信息")
        print("4. 尝试重启系统")

    print("\n" + "=" * 60)

    return 0 if passed == total else 1


if __name__ == '__main__':
    sys.exit(main())