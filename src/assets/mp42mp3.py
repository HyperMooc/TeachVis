from moviepy import VideoFileClip  # 注意是 editor 不是 editory 或其他拼写
import os

def convert_video_to_mp3(video_path, output_path=None):
    """
    将视频文件转换为MP3音频文件
    
    参数:
        video_path (str): 输入视频文件路径
        output_path (str, optional): 输出MP3文件路径。如果为None，则使用视频同名路径
        
    返回:
        str: 输出的MP3文件路径
    """
    # 检查输入文件是否存在
    if not os.path.exists(video_path):
        raise FileNotFoundError(f"视频文件不存在: {video_path}")
    
    # 设置默认输出路径
    if output_path is None:
        output_path = os.path.splitext(video_path)[0] + ".mp3"
    
    # 加载视频文件
    video = VideoFileClip(video_path)
    
    # 提取音频
    audio = video.audio
    
    # 保存为MP3
    audio.write_audiofile(output_path)
    
    # 关闭资源
    audio.close()
    video.close()
    
    return output_path

# 使用示例
if __name__ == "__main__":
    input_video = "C:/Users/WangL/Desktop/teachVis/inputVideo.mp4"
    output_audio = "output_audio.mp3"
    
    try:
        result = convert_video_to_mp3(input_video, output_audio)
        print(f"转换成功! MP3文件已保存到: {result}")
    except Exception as e:
        print(f"转换失败: {str(e)}")