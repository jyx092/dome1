#!/usr/bin/env python3
"""
TTS系统一键安装脚本
"""

import os
import sys
import subprocess
from pathlib import Path


def setup_tts_system():
    """安装和配置TTS系统"""
    print("=" * 60)
    print("🤖 TTS系统一键安装")
    print("=" * 60)

    # 检查当前目录
    if not Path("app.py").exists():
        print("❌ 请确保在项目根目录运行此脚本")
        return 1

    # 1. 安装依赖
    print("\n1️⃣ 安装TTS依赖包...")
    try:
        subprocess.run([sys.executable, "install_tts_deps.py"], check=True)
    except:
        print("⚠️  依赖安装失败，尝试手动安装...")
        packages = ['gtts', 'requests', 'pydub', 'edge-tts']
        for package in packages:
            try:
                subprocess.run([sys.executable, '-m', 'pip', 'install', package])
            except:
                print(f"   跳过 {package}")

    # 2. 更新配置文件
    print("\n2️⃣ 更新配置文件...")

    # 更新config.py
    config_file = Path("config.py")
    with open(config_file, 'r', encoding='utf-8') as f:
        content = f.read()

    # 检查是否已添加TTS配置
    if 'TTS_PROVIDER' not in content:
        print("   ⚠️  请手动将TTS配置添加到config.py")
        print("   💡 参考提供的config.py更新部分")
    else:
        print("   ✅ config.py已包含TTS配置")

    # 3. 创建必要目录
    print("\n3️⃣ 创建目录结构...")
    directories = [
        'data/tts_cache',
        'audio_files/generated',
        'audio_files/uploads',
        'audio_files/temp'
    ]

    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"   ✅ 创建目录: {directory}")

    # 4. 复制新文件
    print("\n4️⃣ 复制TTS模块文件...")
    new_files = [
        ('utils/tts_manager.py', 'TTS管理器'),
        ('utils/audio_converter.py', '音频转换器'),
        ('test_tts.py', '测试脚本'),
        ('install_tts_deps.py', '依赖安装脚本'),
    ]

    # 假设这些文件已经在当前目录
    for filename, description in new_files:
        if Path(filename).exists():
            print(f"   ✅ {description}: {filename}")
        else:
            print(f"   ⚠️  {description}不存在: {filename}")

    # 5. 更新audio_generator.py
    print("\n5️⃣ 更新主音频生成器...")
    audio_gen_file = Path("utils/audio_generator.py")
    if audio_gen_file.exists():
        # 备份原文件
        backup_file = Path("utils/audio_generator.py.backup")
        if not backup_file.exists():
            import shutil
            shutil.copy(audio_gen_file, backup_file)
            print(f"   ✅ 已备份原文件: {backup_file}")

        print("   ⚠️  请手动替换utils/audio_generator.py为TTS集成版本")
    else:
        print("   ❌ audio_generator.py不存在")

    # 6. 创建.env文件
    print("\n6️⃣ 创建环境配置文件...")
    env_example = Path(".env.example")
    env_file = Path(".env")

    if env_example.exists() and not env_file.exists():
        import shutil
        shutil.copy(env_example, env_file)
        print("   ✅ 已创建.env文件")
        print("   💡 请编辑.env文件配置TTS API密钥")
    elif env_file.exists():
        print("   ✅ .env文件已存在")
    else:
        print("   ⚠️  .env.example不存在")

    print("\n" + "=" * 60)
    print("🎉 TTS系统安装完成！")
    print("\n📝 下一步操作:")
    print("1. 配置TTS API密钥（编辑.env文件）")
    print("2. 运行测试: python test_tts.py")
    print("3. 启动系统: python run.py")
    print("\n💡 如果没有API密钥，系统将使用免费的Google TTS和Edge TTS")
    print("=" * 60)

    return 0


if __name__ == '__main__':
    sys.exit(setup_tts_system())