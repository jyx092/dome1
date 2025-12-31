# 创建测试脚本 test_simple_audio.py
import numpy as np
import wave

# 生成1秒的440Hz正弦波
sample_rate = 22050
duration = 1.0
t = np.linspace(0, duration, int(sample_rate * duration), False)
audio = 0.5 * np.sin(2 * np.pi * 440 * t)

# 保存为WAV
with wave.open('test.wav', 'wb') as wav_file:
    wav_file.setnchannels(1)
    wav_file.setsampwidth(2)
    wav_file.setframerate(sample_rate)
    wav_file.writeframes((audio * 32767).astype(np.int16).tobytes())

print("✅ 测试音频已生成: test.wav")