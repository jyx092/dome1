#!/usr/bin/env python3
"""
安装TTS依赖脚本
"""

import subprocess
import sys


def install_packages():
    """安装必要的包"""
    packages = [
        'gtts',  # Google Text-to-Speech
        'requests',  # HTTP请求
        'pydub',  # 音频格式转换
        'edge-tts',  # Microsoft Edge TTS (备用)
        'azure-cognitiveservices-speech',  # Azure TTS (可选)
        'boto3',  # AWS Polly (可选)
        'soundfile',  # 音频文件处理
    ]

    print("🚀 开始安装TTS依赖包...")
    print("=" * 60)

    for package in packages:
        print(f"📦 安装 {package}...")
        try:
            subprocess.check_call([sys.executable, '-m', 'pip', 'install', package])
            print(f"✅ {package} 安装成功")
        except subprocess.CalledProcessError as e:
            print(f"⚠️  {package} 安装失败: {e}")
            print("   可以稍后手动安装: pip install {}".format(package))

    print("=" * 60)
    print("🎉 依赖安装完成！")
    print("\n💡 可选安装:")
    print("   1. 百度TTS: pip install baidu-aip")
    print("   2. 讯飞TTS: pip install xf-tts")
    print("   3. 阿里云TTS: pip install aliyun-python-sdk-core aliyun-python-sdk-nls-cloud-meta")


if __name__ == '__main__':
    print("🤖 TTS API 依赖安装工具")
    print("=" * 60)

    confirm = input("是否安装TTS依赖包？(y/n): ").strip().lower()
    if confirm in ['y', 'yes', '是']:
        install_packages()
    else:
        print("已取消安装")