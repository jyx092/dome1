"""
语音对话系统 - 主应用
Python语音对话系统的Flask应用入口
"""

import os
import json
import base64
from datetime import datetime
from pathlib import Path

from flask import Flask, render_template, request, jsonify, send_file
from flask_cors import CORS

# 导入配置和工具模块
from config import config
from utils.file_manager import FileManager
from utils.audio_generator import AudioGenerator
from utils.keyword_matcher import KeywordMatcher

# ========== Flask应用初始化 ==========
app = Flask(__name__)

# 应用配置
app.config['SECRET_KEY'] = config.SECRET_KEY
app.config['MAX_CONTENT_LENGTH'] = config.MAX_CONTENT_LENGTH

# 启用CORS（跨域资源共享）
CORS(app)

# 初始化工具类实例
file_manager = FileManager()
audio_generator = AudioGenerator()
keyword_matcher = KeywordMatcher()


# ========== 数据管理函数 ==========

def load_voices():
    """
    从文件加载声音配置数据
    Returns:
        dict: 声音配置字典
    """
    try:
        voices_file = config.DATA_FILES['voices']
        if voices_file.exists():
            with open(voices_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {}
    except Exception as e:
        print(f"✗ 加载声音配置失败: {e}")
        return {}


def save_voices(voices_data):
    """
    保存声音配置数据到文件
    Args:
        voices_data: 声音数据字典
    Returns:
        bool: 是否保存成功
    """
    try:
        voices_file = config.DATA_FILES['voices']
        with open(voices_file, 'w', encoding='utf-8') as f:
            json.dump(voices_data, f, ensure_ascii=False, indent=2)
        return True
    except Exception as e:
        print(f"✗ 保存声音配置失败: {e}")
        return False


def load_conversations():
    """
    加载对话记录
    Returns:
        list: 对话记录列表
    """
    try:
        conversations_file = config.DATA_FILES['conversations']
        if conversations_file.exists():
            with open(conversations_file, 'r', encoding='utf-8') as f:
                conversations = json.load(f)
                # 向后兼容：确保每个对话都有voice_id字段
                for conv in conversations:
                    if 'voice_id' not in conv:
                        conv['voice_id'] = 'default'
                return conversations
        return []
    except Exception as e:
        print(f"✗ 加载对话记录失败: {e}")
        return []


def save_conversation(input_text, response_text, keyword=None, 
                      audio_path=None, voice_id='default'):
    """
    保存对话记录到文件
    Args:
        input_text: 用户输入的文本
        response_text: 系统回复的文本
        keyword: 匹配到的关键词
        audio_path: 音频文件路径
        voice_id: 使用的声音ID
    Returns:
        bool: 是否保存成功
    """
    try:
        conversations = load_conversations()

        # 创建新的对话记录
        conversation = {
            'id': len(conversations) + 1,
            'timestamp': datetime.now().isoformat(),
            'input': input_text,
            'response': response_text,
            'keyword': keyword,
            'voice_id': voice_id,
            'has_audio': audio_path is not None
        }

        # 添加到对话列表
        conversations.append(conversation)

        # 只保留最近100条记录（避免文件过大）
        if len(conversations) > 100:
            conversations = conversations[-100:]

        # 保存到文件
        conversations_file = config.DATA_FILES['conversations']
        with open(conversations_file, 'w', encoding='utf-8') as f:
            json.dump(conversations, f, ensure_ascii=False, indent=2)

        return True
    except Exception as e:
        print(f"✗ 保存对话记录失败: {e}")
        return False


# ========== 页面路由 ==========

@app.route('/')
def index():
    """
    主页面路由
    返回用户交互界面
    Returns:
        HTML: 用户界面
    """
    return render_template('index.html')


@app.route('/admin')
def admin():
    """
    管理后台路由
    返回系统管理界面
    Returns:
        HTML: 管理后台界面
    """
    return render_template('admin.html')


# ========== API接口 ==========

@app.route('/api/health', methods=['GET'])
def api_health():
    """
    健康检查接口
    用于监控系统运行状态
    Returns:
        JSON: 系统状态信息
    """
    return jsonify({
        'success': True,
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'version': '2.0.0',
        'system': 'Python语音对话系统'
    })


@app.route('/api/process', methods=['POST'])
def api_process():
    """
    处理文本并生成语音回复
    请求格式: JSON
    {
        "text": "用户输入的文本",
        "voice_id": "声音ID（可选，默认为default）"
    }

    返回格式: JSON
    {
        "success": true/false,
        "keyword": "匹配的关键词",
        "response": "回复文本",
        "audio": "base64编码的音频数据",
        "voice_id": "使用的声音ID"
    }
    """
    try:
        # 1. 获取并验证请求数据
        data = request.json
        if not data:
            return jsonify({
                'success': False,
                'error': '无效的请求数据',
                'message': '请提供JSON格式的数据'
            })

        text = data.get('text', '').strip()
        voice_id = data.get('voice_id', 'default').strip()

        if not text:
            return jsonify({
                'success': False,
                'error': '输入文本为空',
                'message': '请输入内容'
            })

        print(f"📝 处理请求: '{text}', 声音: '{voice_id}'")

        # 2. 获取关键词匹配结果
        match_result = keyword_matcher.get_response(text)
        print(f"🔤 匹配结果: {match_result.get('keyword', '无匹配')}")
        print(f"💬 回复内容: {match_result['response']}")

        # 3. 验证声音ID是否存在
        available_voices = audio_generator.get_available_voices()
        voice_exists = any(voice['id'] == voice_id for voice in available_voices)

        if not voice_exists:
            print(f"⚠️ 请求的声音 '{voice_id}' 不存在，使用默认声音")
            voice_id = 'default'

        # 4. 生成音频文件
        audio_path, audio_error = audio_generator.generate_from_text(
            match_result['response'], 
            voice_id
        )

        if audio_error:
            print(f"⚠️ 音频生成错误: {audio_error}")
        elif audio_path:
            print(f"🔊 音频生成成功: {audio_path}")

            # 检查文件是否成功生成
            if os.path.exists(audio_path):
                file_size = os.path.getsize(audio_path)
                print(f"📊 音频文件大小: {file_size}字节")

        # 5. 保存对话记录
        save_conversation(
            input_text=text,
            response_text=match_result['response'],
            keyword=match_result.get('keyword'),
            audio_path=audio_path,
            voice_id=voice_id
        )

        # 6. 准备响应数据
        response_data = {
            'success': True,
            'keyword': match_result.get('keyword'),
            'response': match_result['response'],
            'matched': match_result.get('matched', False),
            'voice_id': voice_id,
            'message': '处理成功'
        }

        # 7. 如果有音频，添加到响应
        if audio_path and not audio_error:
            audio_base64 = audio_generator.audio_to_base64(audio_path)
            if audio_base64:
                response_data['audio'] = audio_base64
                response_data['has_audio'] = True
                response_data['audio_size'] = len(audio_base64)
                print(f"✅ 音频base64长度: {len(audio_base64)}字符")
            else:
                response_data['has_audio'] = False
                response_data['message'] = '语音生成成功，但编码失败'
                print("❌ 音频base64编码失败")
        else:
            response_data['has_audio'] = False
            if audio_error:
                response_data['message'] = f'文本回复已生成，但语音生成失败: {audio_error}'
            else:
                response_data['message'] = '文本回复已生成'

        return jsonify(response_data)

    except Exception as e:
        print(f"❌ 处理请求时发生错误: {e}")
        return jsonify({
            'success': False,
            'error': '服务器内部错误',
            'message': str(e)
        })


@app.route('/api/keywords', methods=['GET'])
def api_get_keywords():
    """
    获取所有关键词
    Returns:
        JSON: 关键词列表
    """
    try:
        keywords = keyword_matcher.get_all_keywords()
        return jsonify(keywords)
    except Exception as e:
        print(f"✗ 获取关键词失败: {e}")
        return jsonify({
            'success': False,
            'error': '获取关键词失败',
            'message': str(e)
        })


@app.route('/api/add_keyword', methods=['POST'])
def api_add_keyword():
    """
    添加新的关键词
    请求格式: JSON
    {
        "keyword": "关键词",
        "responses": ["回复1", "回复2"]
    }
    Returns:
        JSON: 操作结果
    """
    try:
        data = request.json
        keyword = data.get('keyword', '').strip()
        responses = data.get('responses', [])

        if not keyword or not responses:
            return jsonify({
                'success': False,
                'error': '参数不完整',
                'message': '关键词和回复都不能为空'
            })

        # 添加关键词
        success = keyword_matcher.add_keyword(keyword, responses)

        if success:
            return jsonify({
                'success': True,
                'message': '关键词添加成功'
            })
        else:
            return jsonify({
                'success': False,
                'error': '添加失败',
                'message': '关键词可能已存在'
            })

    except Exception as e:
        print(f"✗ 添加关键词失败: {e}")
        return jsonify({
            'success': False,
            'error': '服务器内部错误',
            'message': str(e)
        })


@app.route('/api/delete_keyword/<keyword>', methods=['DELETE'])
def api_delete_keyword(keyword):
    """
    删除关键词
    Args:
        keyword: 要删除的关键词
    Returns:
        JSON: 操作结果
    """
    try:
        # URL解码（处理中文关键词）
        import urllib.parse
        keyword_decoded = urllib.parse.unquote(keyword)

        success = keyword_matcher.delete_keyword(keyword_decoded)

        if success:
            return jsonify({
                'success': True,
                'message': '关键词删除成功'
            })
        else:
            return jsonify({
                'success': False,
                'error': '删除失败',
                'message': '关键词不存在'
            })

    except Exception as e:
        print(f"✗ 删除关键词失败: {e}")
        return jsonify({
            'success': False,
            'error': '服务器内部错误',
            'message': str(e)
        })


@app.route('/api/voices', methods=['GET'])
def api_get_voices():
    """
    获取所有声音配置
    Returns:
        JSON: 声音配置列表
    """
    try:
        voices = load_voices()
        voices_list = list(voices.values())

        return jsonify({
            'success': True,
            'voices': voices_list,
            'count': len(voices_list)
        })
    except Exception as e:
        print(f"✗ 获取声音配置失败: {e}")
        return jsonify({
            'success': False,
            'error': '获取声音配置失败',
            'message': str(e)
        })


@app.route('/api/available_voices', methods=['GET'])
def api_get_available_voices():
    """
    获取可用的声音列表
    Returns:
        JSON: 可用声音列表
    """
    try:
        voices = audio_generator.get_available_voices()
        return jsonify({
            'success': True,
            'voices': voices,
            'count': len(voices)
        })
    except Exception as e:
        print(f"✗ 获取可用声音列表失败: {e}")
        return jsonify({
            'success': False,
            'error': '获取声音列表失败',
            'message': str(e)
        })


@app.route('/api/upload_voice', methods=['POST'])
def api_upload_voice():
    """
    上传声音样本文件
    请求格式: multipart/form-data
    字段:
    - audio: 音频文件
    - name: 声音名称
    - description: 描述（可选）

    Returns:
        JSON: 上传结果
    """
    try:
        # 1. 检查是否有文件上传
        if 'audio' not in request.files:
            return jsonify({
                'success': False,
                'error': '没有上传文件',
                'message': '请选择音频文件'
            })

        audio_file = request.files['audio']
        name = request.form.get('name', '未命名声音').strip()
        description = request.form.get('description', '').strip()

        if not name:
            name = '未命名声音'

        # 2. 保存上传的文件
        file_path, error_message = file_manager.save_uploaded_file(audio_file, 'uploads')

        if error_message:
            return jsonify({
                'success': False,
                'error': '文件保存失败',
                'message': error_message
            })

        # 3. 加载现有声音配置
        voices = load_voices()

        # 4. 生成新的声音ID
        voice_id = f"voice_{len(voices) + 1}"

        # 5. 计算声音特征参数
        base_freq = 200 + (len(voices) * 20)  # 每个新声音频率递增
        base_freq = min(base_freq, 400)  # 不超过400Hz

        # 6. 获取音频时长
        duration = file_manager.get_audio_duration(file_path)

        # 7. 创建声音配置
        voices[voice_id] = {
            'id': voice_id,
            'name': name,
            'description': description,
            'filename': os.path.basename(file_path),
            'filepath': file_path,
            'is_default': len(voices) == 0,  # 第一个声音设为默认
            'created_at': datetime.now().isoformat(),
            'duration': duration,
            # 声音合成参数
            'base_freq': base_freq,
            'harmonics': [0.3, 0.1, 0.05],
            'vibrato_depth': 0.01,
            'vibrato_rate': 5,
            'adsr': [0.05, 0.2, 0.7, 0.3]
        }

        # 8. 保存声音配置
        if save_voices(voices):
            return jsonify({
                'success': True,
                'voice_id': voice_id,
                'message': '声音样本上传成功',
                'voice': voices[voice_id]
            })
        else:
            return jsonify({
                'success': False,
                'error': '配置保存失败',
                'message': '文件上传成功，但配置保存失败'
            })

    except Exception as e:
        print(f"✗ 上传声音时发生错误: {e}")
        return jsonify({
            'success': False,
            'error': '服务器内部错误',
            'message': str(e)
        })


@app.route('/api/delete_voice/<voice_id>', methods=['DELETE'])
def api_delete_voice(voice_id):
    """
    删除声音配置
    Args:
        voice_id: 声音ID
    Returns:
        JSON: 操作结果
    """
    try:
        voices = load_voices()

        if voice_id in voices:
            # 获取文件路径
            filepath = voices[voice_id].get('filepath')

            # 删除音频文件
            if filepath and os.path.exists(filepath):
                file_manager.delete_file(filepath)

            # 删除配置
            del voices[voice_id]

            # 保存更新后的配置
            if save_voices(voices):
                return jsonify({
                    'success': True,
                    'message': '声音配置删除成功'
                })
            else:
                return jsonify({
                    'success': False,
                    'error': '配置保存失败',
                    'message': '文件删除成功，但配置保存失败'
                })
        else:
            return jsonify({
                'success': False,
                'error': '声音配置不存在',
                'message': f'ID为 {voice_id} 的声音配置不存在'
            })

    except Exception as e:
        print(f"✗ 删除声音配置失败: {e}")
        return jsonify({
            'success': False,
            'error': '服务器内部错误',
            'message': str(e)
        })


@app.route('/api/stats', methods=['GET'])
def api_get_stats():
    """
    获取系统统计信息
    Returns:
        JSON: 系统统计数据
    """
    try:
        # 统计音频文件数量
        uploads_dir = config.PATHS['uploads']
        generated_dir = config.PATHS['generated']

        upload_count = len(list(uploads_dir.glob('*'))) if uploads_dir.exists() else 0
        generated_count = len(list(generated_dir.glob('*'))) if generated_dir.exists() else 0

        # 获取关键词数量
        keywords = keyword_matcher.get_all_keywords()

        # 获取声音数量
        voices = load_voices()

        # 获取对话记录数量
        conversations = load_conversations()

        return jsonify({
            'success': True,
            'stats': {
                'keyword_count': len(keywords),
                'voice_count': len(voices),
                'upload_count': upload_count,
                'generated_count': generated_count,
                'audio_count': upload_count + generated_count,
                'conversation_count': len(conversations)
            }
        })
    except Exception as e:
        print(f"✗ 获取统计信息失败: {e}")
        return jsonify({
            'success': False,
            'error': '获取统计信息失败',
            'message': str(e)
        })


@app.route('/api/reload_keywords', methods=['POST'])
def api_reload_keywords():
    """
    重新加载关键词库
    Returns:
        JSON: 操作结果
    """
    try:
        keyword_matcher.load_keywords()
        return jsonify({
            'success': True,
            'message': '关键词重新加载成功'
        })
    except Exception as e:
        print(f"✗ 重新加载关键词失败: {e}")
        return jsonify({
            'success': False,
            'error': '重新加载失败',
            'message': str(e)
        })


@app.route('/api/set_default_voice', methods=['POST'])
def api_set_default_voice():
    """
    设置默认声音
    请求格式: JSON
    {
        "voice_id": "声音ID"
    }
    Returns:
        JSON: 操作结果
    """
    try:
        data = request.json
        voice_id = data.get('voice_id', '').strip()

        if not voice_id:
            return jsonify({
                'success': False,
                'error': '参数错误',
                'message': '请提供声音ID'
            })

        success = audio_generator.set_default_voice(voice_id)

        if success:
            return jsonify({
                'success': True,
                'message': f'已设置 {voice_id} 为默认声音'
            })
        else:
            return jsonify({
                'success': False,
                'error': '设置失败',
                'message': f'声音ID {voice_id} 不存在'
            })

    except Exception as e:
        print(f"✗ 设置默认声音失败: {e}")
        return jsonify({
            'success': False,
            'error': '服务器内部错误',
            'message': str(e)
        })


@app.route('/api/reset', methods=['POST'])
def api_reset_system():
    """
    重置系统（恢复默认设置）
    注意：这将清除所有自定义数据
    Returns:
        JSON: 操作结果
    """
    try:
        # 1. 重新初始化目录结构
        config.init_directories()

        # 2. 重新加载关键词库
        keyword_matcher.load_keywords()

        # 3. 重新加载声音配置
        audio_generator._load_voice_profiles()

        # 4. 清理生成的音频文件（保留上传的文件）
        generated_dir = config.PATHS['generated']
        if generated_dir.exists():
            for file in generated_dir.glob('*'):
                try:
                    file.unlink()
                except:
                    pass

        return jsonify({
            'success': True,
            'message': '系统重置成功'
        })
    except Exception as e:
        print(f"✗ 重置系统失败: {e}")
        return jsonify({
            'success': False,
            'error': '重置失败',
            'message': str(e)
        })


# ========== 静态文件服务 ==========

@app.route('/audio/<path:filename>')
def serve_audio(filename):
    """
    提供音频文件访问
    Args:
        filename: 音频文件名
    Returns:
        音频文件或错误响应
    """
    try:
        # 安全检查：防止目录遍历攻击
        if '..' in filename or filename.startswith('/'):
            return jsonify({
                'success': False,
                'error': '非法文件名'
            }), 400

        audio_path = config.PATHS['generated'] / filename
        if audio_path.exists() and audio_path.is_file():
            return send_file(str(audio_path))
        else:
            return jsonify({
                'success': False,
                'error': '文件不存在'
            }), 404
    except Exception as e:
        return jsonify({
            'success': False,
            'error': '文件访问错误',
            'message': str(e)
        }), 500


# ========== 错误处理 ==========

@app.errorhandler(404)
def not_found(error):
    """
    处理404错误（页面未找到）
    Args:
        error: 错误对象
    Returns:
        JSON: 错误响应
    """
    return jsonify({
        'success': False,
        'error': '页面未找到',
        'message': '请求的资源不存在'
    }), 404


@app.errorhandler(500)
def internal_error(error):
    """
    处理500错误（服务器内部错误）
    Args:
        error: 错误对象
    Returns:
        JSON: 错误响应
    """
    return jsonify({
        'success': False,
        'error': '服务器内部错误',
        'message': '服务器处理请求时发生错误'
    }), 500


# ========== 应用初始化 ==========

def init_application():
    """
    初始化应用程序
    在启动服务器前执行必要的初始化操作
    """
    print("=" * 60)
    print("Python语音对话系统 v2.0.0")
    print("=" * 60)

    # 1. 初始化目录结构
    config.init_directories()

    # 2. 加载关键词库
    keyword_matcher.load_keywords()

    # 3. 打印系统信息
    print("✓ 应用初始化完成")
    print(f"✓ 监听地址: {config.HOST}:{config.PORT}")
    print(f"✓ 调试模式: {config.DEBUG}")
    print("=" * 60)


# ========== 主程序入口 ==========

if __name__ == '__main__':
    # 初始化应用
    init_application()

    # 启动Flask开发服务器
    print(f"🚀 启动服务器: http://{config.HOST}:{config.PORT}")
    print("📱 主界面: http://localhost:5000")
    print("⚙️  管理后台: http://localhost:5000/admin")
    print("🩺 健康检查: http://localhost:5000/api/health")
    print("=" * 60)
    print("按 Ctrl+C 停止服务器")

    # 运行Flask应用
    app.run(
        host=config.HOST,
        port=config.PORT,
        debug=config.DEBUG
    )
