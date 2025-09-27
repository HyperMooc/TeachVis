import os
import json
import subprocess
from vosk import Model, KaldiRecognizer
import wave

def transcribe_to_sentences(audio_path, model_path):
    """
    将音频转换为带时间戳的句子段落
    返回格式: [{"text": "完整句子", "start": 开始时间, "end": 结束时间}, ...]
    """
    # 1. 加载模型
    model = Model(model_path)
    
    # 2. 读取音频
    with wave.open(audio_path, "rb") as wf:
        recognizer = KaldiRecognizer(model, wf.getframerate())
        recognizer.SetWords(False)  # 禁用单词级输出
        
        sentences = []
        current_sentence = {"text": "", "start": 0, "end": 0}
        
        while True:
            data = wf.readframes(4000)
            if len(data) == 0:
                break
            
            if recognizer.AcceptWaveform(data):
                result = json.loads(recognizer.Result())
                
                # 提取完整句子
                if "text" in result and result["text"]:
                    # 获取句子时间戳（Vosk 的 PartialResult 不包含时间戳，需特殊处理）
                    # 这里简化处理，实际可能需要用语音活动检测(VAD)划分句子
                    sentence = {
                        "text": result["text"],
                        "start": current_sentence["end"],  # 近似值
                        "end": current_sentence["end"] + len(result["text"].split()) * 0.3  # 假设每个词0.3秒
                    }
                    sentences.append(sentence)
                    current_sentence["end"] = sentence["end"]
        
        # 处理最后未结束的句子
        final_result = json.loads(recognizer.FinalResult())
        if "text" in final_result and final_result["text"]:
            sentences.append({
                "text": final_result["text"],
                "start": current_sentence["end"],
                "end": current_sentence["end"] + len(final_result["text"].split()) * 0.3
            })
    
    return sentences

def save_as_txt(sentences, output_path):
    """保存为带时间戳的句子段落"""
    with open(output_path, "w", encoding="utf-8") as f:
        f.write("开始时间\t结束时间\t内容\n")
        f.write("-------\t-------\t------\n")
        for seg in sentences:
            f.write(f"{seg['start']:.2f}\t{seg['end']:.2f}\t{seg['text']}\n")

if __name__ == "__main__":
    # 配置
    AUDIO_FILE = "lecture.wav"  # 需先转换为WAV
    MODEL_PATH = "vosk-model-small-cn-0.22"
    OUTPUT_FILE = "sentences.txt"

    # 执行转换
    sentences = transcribe_to_sentences(AUDIO_FILE, MODEL_PATH)
    save_as_txt(sentences, OUTPUT_FILE)
    print(f"转换完成！结果保存到 {OUTPUT_FILE}")