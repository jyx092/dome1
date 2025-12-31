#!/usr/bin/env python3
"""
API测试工具
测试语音对话系统的各个功能是否正常
"""

import requests
import json
import time
import sys


def print_test_result(name, success, message=""):
    """
    格式化打印测试结果
    Args:
        name: 测试名称
        success: 是否成功
        message: 附加信息
    Returns:
        bool: 测试结果
    """
    if success:
        print(f"✅ {name}: {message}")
    else:
        print(f"❌ {name}: {message}")
    return success


def test_health_check():
    """
    测试健康检查接口
    Returns:
        bool: 测试结果
    """
    try:
        response = requests.get('http://localhost:5000/api/health', timeout=5)
        if response.status_code == 200:
            data = response.json()
            return print_test_result("健康检查", data.get('success', False), 
                                   f"状态: {data.get('status', 'unknown')}")
        else:
            return print_test_result("健康检查", False, f"状态码: {response.status_code}")
    except requests.ConnectionError:
        return print_test_result("健康检查", False, "无法连接到服务器")
    except Exception as e:
        return print_test_result("健康检查", False, f"错误: {e}")


def test_keyword_matching():
    """
    测试关键词匹配功能
    Returns:
        bool: 测试结果
    """
    test_cases = [
        ("你好", True, "应该匹配问候语"),
        ("今天天气怎么样", True, "应该匹配天气关键词"),
        ("随机文本测试", False, "不应该匹配任何关键词")
    ]

    all_passed = True

    for text, should_match, description in test_cases:
        try:
            response = requests.post(
                'http://localhost:5000/api/process',
                json={'text': text},
                timeout=10
            )

            if response.status_code == 200:
                data = response.json()
                matched = data.get('matched', False)
                success = (matched == should_match)

                all_passed = all_passed and success

                status = "匹配" if matched else "不匹配"
                print_test_result(f"关键词测试: '{text[:10]}...'", success, 
                                f"{status} - {description}")
            else:
                all_passed = False
                print_test_result(f"关键词测试: '{text[:10]}...'", False, 
                                f"状态码: {response.status_code}")

        except Exception as e:
            all_passed = False
            print_test_result(f"关键词测试: '{text[:10]}...'", False, f"错误: {e}")

    return all_passed


def test_audio_generation():
    """
    测试音频生成功能
    Returns:
        bool: 测试结果
    """
    try:
        response = requests.post(
            'http://localhost:5000/api/process',
            json={'text': '测试音频生成功能'},
            timeout=10
        )

        if response.status_code == 200:
            data = response.json()
            has_audio = data.get('has_audio', False)
            success = has_audio or ('audio' in data and data['audio'])

            return print_test_result("音频生成", success, 
                                   "有音频数据" if success else "无音频数据")
        else:
            return print_test_result("音频生成", False, f"状态码: {response.status_code}")
    except Exception as e:
        return print_test_result("音频生成", False, f"错误: {e}")


def test_keyword_management():
    """
    测试关键词管理功能
    Returns:
        bool: 测试结果
    """
    # 使用时间戳确保关键词唯一
    test_keyword = "测试关键词_" + str(int(time.time()))
    test_responses = ["测试回复1", "测试回复2"]

    try:
        # 1. 测试添加关键词
        add_response = requests.post(
            'http://localhost:5000/api/add_keyword',
            json={
                'keyword': test_keyword,
                'responses': test_responses
            },
            timeout=10
        )

        if add_response.status_code == 200:
            add_data = add_response.json()
            if add_data.get('success'):
                # 2. 测试获取关键词
                get_response = requests.get('http://localhost:5000/api/keywords', timeout=10)

                if get_response.status_code == 200:
                    keywords = get_response.json()

                    # 查找我们添加的关键词
                    found = any(k['keyword'] == test_keyword for k in keywords)

                    if found:
                        # 3. 测试删除关键词
                        delete_response = requests.delete(
                            f'http://localhost:5000/api/delete_keyword/{test_keyword}',
                            timeout=10
                        )

                        if delete_response.status_code == 200:
                            delete_data = delete_response.json()
                            return print_test_result("关键词管理", delete_data.get('success', False),
                                                   "添加、查询、删除完整流程")
                        else:
                            return print_test_result("关键词管理", False, "删除失败")
                    else:
                        return print_test_result("关键词管理", False, "添加的关键词未找到")
                else:
                    return print_test_result("关键词管理", False, "获取关键词失败")
            else:
                return print_test_result("关键词管理", False, "添加关键词失败")
        else:
            return print_test_result("关键词管理", False, f"添加请求失败: {add_response.status_code}")

    except Exception as e:
        return print_test_result("关键词管理", False, f"错误: {e}")


def test_system_stats():
    """
    测试系统统计功能
    Returns:
        bool: 测试结果
    """
    try:
        response = requests.get('http://localhost:5000/api/stats', timeout=5)

        if response.status_code == 200:
            data = response.json()
            if data.get('success'):
                stats = data.get('stats', {})
                return print_test_result("系统统计", True, 
                                       f"关键词: {stats.get('keyword_count', 0)}, "
                                       f"音频: {stats.get('audio_count', 0)}")
            else:
                return print_test_result("系统统计", False, "API返回失败")
        else:
            return print_test_result("系统统计", False, f"状态码: {response.status_code}")
    except Exception as e:
        return print_test_result("系统统计", False, f"错误: {e}")


def main():
    """
    主测试函数
    Returns:
        int: 退出码（0表示全部通过，1表示有测试失败）
    """
    print("=" * 60)
    print("🧪 语音对话系统 - API测试工具")
    print("=" * 60)

    # 1. 检查服务器是否正在运行
    print("🔍 检查服务器连接...")
    try:
        requests.get('http://localhost:5000/', timeout=2)
        print("✅ 服务器正在运行")
    except:
        print("❌ 服务器未运行")
        print("💡 请先运行: python run.py")
        return 1

    print("
🚀 开始测试...
")

    # 2. 运行所有测试用例
    tests = [
        ("健康检查", test_health_check),
        ("关键词匹配", test_keyword_matching),
        ("音频生成", test_audio_generation),
        ("关键词管理", test_keyword_management),
        ("系统统计", test_system_stats)
    ]

    results = []

    for test_name, test_func in tests:
        print(f"🔬 测试: {test_name}")
        result = test_func()
        results.append(result)
        print()

    # 3. 汇总测试结果
    passed = sum(1 for r in results if r)
    total = len(results)

    print("=" * 60)
    print(f"📊 测试完成: {passed}/{total} 通过")

    if passed == total:
        print("🎉 所有测试通过！系统运行正常。")
        return 0
    else:
        print("⚠️ 部分测试失败，请检查系统配置。")
        return 1


if __name__ == '__main__':
    sys.exit(main())
