#!/usr/bin/env python3
"""
语音合成测试
测试新的共振峰合成技术
"""

import sys
import os
from pathlib import Path


def main():
    print("=" * 60)
    print("🗣️  语音合成测试 - 共振峰合成技术")
    print("=" * 60)

    # 添加当前目录到路径
    sys.path.insert(0, str(Path(__file__).parent))

    try:
        # 导入新版本音频生成器
        from utils.audio_generator import AudioGenerator

        # 创建实例
        synthesizer = AudioGenerator()

        print("✅ 音频生成器加载成功")

        # 测试不同声音
        test_cases = [
            ("默认语音", "default", "欢迎使用语音合成系统"),
            ("男声", "male", "这是一个测试语音合成的示例"),
            ("女声", "female", "您好，有什么可以帮助您的吗"),
        ]

        for voice_name, voice_id, test_text in test_cases:
            print(f"\n🔊 测试 {voice_name}: '{test_text}'")

            # 生成音频
            audio_path, error = synthesizer.generate_from_text(test_text, voice_id)

            if error:
                print(f"   ❌ 失败: {error}")
            else:
                # 检查文件
                if os.path.exists(audio_path):
                    file_size = os.path.getsize(audio_path)
                    print(f"   ✅ 成功: {audio_path}")
                    print(f"       大小: {file_size:,} 字节")

                    # 验证文件
                    import wave
                    try:
                        with wave.open(audio_path, 'rb') as wav:
                            frames = wav.getnframes()
                            rate = wav.getframerate()
                            duration = frames / float(rate)
                            print(f"       时长: {duration:.2f} 秒")
                            print(f"       采样率: {rate} Hz")

                            # 读取音频数据
                            audio_data = wav.readframes(frames)
                            audio_length = len(audio_data)

                            if audio_length > 44:  # WAV文件头44字节
                                print(f"       音频数据: {audio_length:,} 字节")

                                # 转换为numpy数组分析
                                import numpy as np
                                dtype = np.int16 if wav.getsampwidth() == 2 else np.int8
                                samples = np.frombuffer(audio_data, dtype=dtype)

                                print(f"       样本数: {len(samples):,}")
                                print(f"       最小值: {np.min(samples)}")
                                print(f"       最大值: {np.max(samples)}")
                                print(f"       平均值: {np.mean(np.abs(samples)):.1f}")

                                # 检查是否为静音
                                if np.all(samples == 0):
                                    print("       ⚠️ 警告: 音频数据全为零")
                                elif np.std(samples) < 100:
                                    print("       ⚠️ 警告: 音频变化较小")
                                else:
                                    print("       ✅ 音频数据正常")
                            else:
                                print("       ⚠️ 音频数据长度异常")

                    except Exception as e:
                        print(f"       ❌ 音频分析失败: {e}")
                else:
                    print(f"   ❌ 文件不存在: {audio_path}")

        print("\n" + "=" * 60)
        print("📊 测试完成")
        print("\n💡 请手动播放生成的音频文件，检查是否听起来像语音")
        print("💡 如果不是，请尝试调整共振峰参数")

        return 0

    except ImportError as e:
        print(f"❌ 导入失败: {e}")
        return 1
    except Exception as e:
        print(f"❌ 测试过程异常: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == '__main__':
    sys.exit(main())