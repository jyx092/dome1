#!/usr/bin/env python3
"""
TTS API测试脚本
测试各种在线TTS服务
"""

import sys
import os
from pathlib import Path


def test_all_tts_providers():
    """测试所有TTS提供商"""
    print("=" * 60)
    print("🔊 TTS API 测试工具")
    print("=" * 60)

    # 添加当前目录到路径
    sys.path.insert(0, str(Path(__file__).parent))

    try:
        from utils.tts_manager import TTSManager, TTSProvider

        # 创建TTS管理器
        tts_manager = TTSManager()

        # 测试文本
        test_text = "这是一个测试，用于验证TTS功能是否正常工作。"

        # 测试每个提供商
        providers = [
            ('Google TTS', TTSProvider.GOOGLE),
            ('Edge TTS', TTSProvider.EDGE),
            # 注释掉需要API密钥的提供商，除非已配置
            # ('Azure TTS', TTSProvider.AZURE),
            # ('AWS Polly', TTSProvider.AWS),
            # ('百度TTS', TTSProvider.BAIDU),
        ]

        results = []

        for provider_name, provider in providers:
            print(f"\n🔧 测试 {provider_name}...")

            # 临时设置该提供商为最高优先级
            original_priority = tts_manager.provider_priority
            tts_manager.provider_priority = [provider]

            try:
                audio_path, error = tts_manager.generate_speech(
                    test_text, 'default', 'zh-CN'
                )

                if error:
                    print(f"   ❌ 失败: {error}")
                    results.append((provider_name, False, error))
                else:
                    # 检查文件
                    if os.path.exists(audio_path):
                        file_size = os.path.getsize(audio_path)
                        print(f"   ✅ 成功: {audio_path}")
                        print(f"       大小: {file_size:,} 字节")
                        results.append((provider_name, True, f"{file_size}字节"))

                        # 尝试播放（可选）
                        try:
                            import platform
                            if platform.system() == 'Darwin':  # macOS
                                os.system(f"afplay '{audio_path}' 2>/dev/null &")
                            elif platform.system() == 'Linux':
                                os.system(f"aplay '{audio_path}' 2>/dev/null &")
                            elif platform.system() == 'Windows':
                                os.system(f'start "" "{audio_path}"')
                        except:
                            pass
                    else:
                        print(f"   ❌ 文件不存在")
                        results.append((provider_name, False, "文件未生成"))

            except Exception as e:
                print(f"   ❌ 异常: {e}")
                results.append((provider_name, False, str(e)))
            finally:
                # 恢复原优先级
                tts_manager.provider_priority = original_priority

        # 显示结果
        print("\n" + "=" * 60)
        print("📊 测试结果汇总:")
        print("=" * 60)

        success_count = 0
        for name, success, message in results:
            status = "✅ 成功" if success else "❌ 失败"
            print(f"{name}: {status} - {message}")
            if success:
                success_count += 1

        print(f"\n总计: {success_count}/{len(results)} 个提供商测试成功")

        if success_count == 0:
            print("\n💡 建议:")
            print("1. 检查网络连接")
            print("2. 运行: python install_tts_deps.py")
            print("3. 检查防火墙设置")

        return success_count > 0

    except ImportError as e:
        print(f"❌ 导入失败: {e}")
        print("💡 请先运行: python install_tts_deps.py")
        return False
    except Exception as e:
        print(f"❌ 测试过程异常: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_integration():
    """测试集成到主应用"""
    print("\n" + "=" * 60)
    print("🔗 测试TTS集成")
    print("=" * 60)

    try:
        from utils.audio_generator import audio_generator

        test_cases = [
            ("简短测试", "你好"),
            ("中等长度", "这是一个语音合成测试"),
            ("长文本", "欢迎使用智能语音对话系统。本系统集成了多种在线TTS服务，可以提供高质量的语音合成。"),
        ]

        for name, text in test_cases:
            print(f"\n🔊 {name}: '{text}'")

            audio_path, error = audio_generator.generate_from_text(text)

            if error:
                print(f"   ❌ 失败: {error}")
            else:
                if os.path.exists(audio_path):
                    file_size = os.path.getsize(audio_path)
                    print(f"   ✅ 成功: {audio_path}")
                    print(f"       大小: {file_size:,} 字节")
                else:
                    print(f"   ❌ 文件不存在")

        print("\n✅ 集成测试完成")
        return True

    except Exception as e:
        print(f"❌ 集成测试失败: {e}")
        return False


if __name__ == '__main__':
    # 测试所有TTS提供商
    tts_ok = test_all_tts_providers()

    if tts_ok:
        # 测试集成
        test_integration()

    print("\n" + "=" * 60)
    print("🎉 测试完成！")
    print("\n💡 下一步:")
    print("1. 配置 .env 文件中的TTS API密钥")
    print("2. 运行主应用: python run.py")
    print("3. 访问 http://localhost:5000 测试语音功能")