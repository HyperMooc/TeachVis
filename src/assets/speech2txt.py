import os
import json
import subprocess
import wave
import sys
from vosk import Model, KaldiRecognizer

def convert_audio(input_path, output_path):
    """转换音频为 Vosk 兼容格式"""
    command = [
        "ffmpeg",
        "-loglevel", "quiet",
        "-y",
        "-i", input_path,
        "-ar", "16000",
        "-ac", "1",
        "-c:a", "pcm_s16le",
        output_path
    ]
    try:
        subprocess.run(command, check=True)
        return True
    except subprocess.CalledProcessError as e:
        print(f"音频转换失败: {e}")
        return False
    except FileNotFoundError:
        print("错误: 未找到 ffmpeg。请确保已安装 ffmpeg 并添加到系统路径")
        return False

def transcribe_audio(wav_path, model_path):
    """使用 Vosk 进行中文语音识别"""
    if not os.path.exists(model_path):
        print(f"错误: 模型路径不存在 {model_path}")
        return None
    
    try:
        model = Model(model_path)
    except Exception as e:
        print(f"加载模型失败: {e}")
        return None
    
    results = []
    
    try:
        with wave.open(wav_path, "rb") as wf:
            # 验证音频格式
            if wf.getnchannels() != 1 or wf.getsampwidth() != 2 or wf.getcomptype() != "NONE":
                print("音频格式必须是 WAV 单声道 16-bit PCM")
                return None
            
            recognizer = KaldiRecognizer(model, wf.getframerate())
            recognizer.SetWords(True)  # 获取单词级时间戳
            
            print("开始语音识别... (可能需要几分钟，请耐心等待)")
            
            while True:
                data = wf.readframes(4000)
                if len(data) == 0:
                    break
                if recognizer.AcceptWaveform(data):
                    result = json.loads(recognizer.Result())
                    if 'result' in result:
                        results.extend(result['result'])
            
            # 获取最终结果
            final_result = json.loads(recognizer.FinalResult())
            if 'result' in final_result:
                results.extend(final_result['result'])
    except Exception as e:
        print(f"处理音频时出错: {e}")
        return None
    
    return results

def format_to_txt(transcript, output_path):
    """格式化结果为带时间戳的 TXT 文件"""
    if not transcript:
        print("无转录结果可保存")
        return False
    
    try:
        with open(output_path, "w", encoding="utf-8") as f:
            # 写入表头
            f.write("开始时间(秒)\t结束时间(秒)\t持续时间\t内容\n")
            f.write("------------\t------------\t--------\t----\n")
            
            for segment in transcript:
                start = round(segment['start'], 2)
                end = round(segment['end'], 2)
                duration = round(end - start, 2)
                text = segment['word']
                f.write(f"{start}\t{end}\t{duration}\t{text}\n")
        
        print(f"结果已保存到: {output_path}")
        return True
    except Exception as e:
        print(f"保存结果失败: {e}")
        return False

def main():
    # 配置参数
    AUDIO_FILE = "output_audio.mp3"  # 替换为你的音频文件
    MODEL_DIR = "vosk-model-small-cn-0.22"  # 模型目录
    OUTPUT_TXT = "transcript_cn.txt"  # 输出文件
    
    # 检查音频文件是否存在
    if not os.path.exists(AUDIO_FILE):
        print(f"错误: 音频文件不存在 {AUDIO_FILE}")
        return
    
    # 临时 WAV 文件路径
    wav_file = "temp_audio.wav"
    
    # 步骤1: 转换音频格式
    print("正在转换音频格式...")
    if not convert_audio(AUDIO_FILE, wav_file):
        return
    
    # 步骤2: 语音识别
    transcript = transcribe_audio(wav_file, MODEL_DIR)
    
    # 清理临时文件
    if os.path.exists(wav_file):
        os.remove(wav_file)
    
    if not transcript:
        print("语音识别失败")
        return
    
    # 步骤3: 保存结果
    print("生成带时间戳的文本...")
    format_to_txt(transcript, OUTPUT_TXT)
    
    print("处理完成!")

if __name__ == "__main__":
    main()