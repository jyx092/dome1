#!/usr/bin/env python3
"""
语音对话系统 - 运行脚本
简化系统启动过程，提供更好的用户体验
"""

import sys
import os
from pathlib import Path


def check_environment():
    """
    检查运行环境是否满足要求
    Returns:
        bool: 环境是否正常
    """
    print("🔍 检查运行环境...")

    # 1. 检查必要文件是否存在
    required_files = ['app.py', 'config.py', 'requirements.txt']
    missing_files = []

    for file in required_files:
        if not Path(file).exists():
            missing_files.append(file)

    if missing_files:
        print(f"❌ 缺少必要的文件: {', '.join(missing_files)}")
        print("💡 请确保在项目根目录下运行")
        return False

    # 2. 检查Python版本
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print(f"❌ Python版本过低: {version.major}.{version.minor}")
        print("💡 需要Python 3.8或更高版本")
        return False

    print(f"✅ Python版本: {version.major}.{version.minor}.{version.micro}")

    # 3. 检查Python依赖
    try:
        import flask
        import numpy
        import pydub
        print("✅ 检查Python依赖...通过")
    except ImportError as e:
        print(f"❌ 缺少Python依赖: {e}")
        print("💡 请运行: pip install -r requirements.txt")
        return False

    return True


def main():
    """
    主函数
    Returns:
        int: 退出码（0表示成功，非0表示失败）
    """
    print("=" * 60)
    print("🎤 Python语音对话系统")
    print("=" * 60)

    # 1. 检查环境
    if not check_environment():
        return 1

    # 2. 导入并启动应用
    try:
        # 添加当前目录到Python路径
        sys.path.insert(0, str(Path(__file__).parent))

        # 导入应用模块
        from app import init_application, app

        # 手动调用初始化函数
        init_application()

        # 3. 显示启动信息
        print("" + "="*60)
        print("✅ 系统启动成功！")
        print("="*60)
        print("🌐 访问地址:")
        print("  📱 主界面: http://localhost:5000")
        print("  ⚙️  管理后台: http://localhost:5000/admin")
        print("  🩺 健康检查: http://localhost:5000/api/health")
        print("🛑 按 Ctrl+C 停止服务器")

        # 4. 从config模块导入配置
        from config import config

        # 5. 启动Flask服务器
        app.run(
            host=config.HOST,
            port=config.PORT,
            debug=config.DEBUG,
            use_reloader=False  # 禁用自动重载，避免重复初始化
        )

    except KeyboardInterrupt:
        # 用户按Ctrl+C停止服务器
        print("👋 服务器已停止")
        return 0
    except Exception as e:
        # 处理其他异常
        print(f"❌ 启动失败: {e}")
        import traceback
        traceback.print_exc()
        return 1

    return 0


if __name__ == '__main__':
    sys.exit(main())
