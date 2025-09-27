import json
import os
import re

# 配置路径
json_path = '../data/content/content.json'  # 相对于脚本位置的JSON路径
slide_dir = '../slide'  # 相对于脚本位置的幻灯片目录

def main():
    # 获取当前脚本所在目录
    script_dir = os.path.dirname(os.path.abspath(__file__))
    
    # 构建绝对路径
    abs_json_path = os.path.normpath(os.path.join(script_dir, json_path))
    abs_slide_dir = os.path.normpath(os.path.join(script_dir, slide_dir))
    
    # 检查路径是否存在
    if not os.path.exists(abs_json_path):
        print(f"错误：JSON文件不存在 {abs_json_path}")
        return
    if not os.path.exists(abs_slide_dir):
        print(f"错误：幻灯片目录不存在 {abs_slide_dir}")
        return

    # 加载JSON数据
    try:
        with open(abs_json_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except Exception as e:
        print(f"加载JSON失败: {e}")
        return

    # 获取所有幻灯片文件并提取时间戳
    slide_files = [f for f in os.listdir(abs_slide_dir) if f.endswith('.png')]
    slide_times = {}
    
    for filename in slide_files:
        # 使用正则提取数字部分（兼容整数和小数）
        match = re.match(r'^(\d+\.\d+|\d+)', filename)
        if match:
            try:
                time = float(match.group(1))
                slide_times[time] = os.path.splitext(filename)[0]  # 保存不带扩展名的文件名
            except ValueError:
                continue

    # 处理每个父元素
    for parent in data:
        start = parent['startTime']
        end = parent['endTime']
        slides_in_range = []
        
        # 查找在时间范围内的幻灯片
        for time, slide_id in slide_times.items():
            if start <= time <= end:
                slides_in_range.append(slide_id)
        
        # 按时间排序并添加到父元素
        if slides_in_range:
            slides_in_range.sort()
            parent['slides'] = slides_in_range

    # 保存修改后的JSON
    try:
        with open(abs_json_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        print(f"成功更新JSON文件！添加了 {sum(len(p.get('slides', [])) for p in data)} 个幻灯片引用")
    except Exception as e:
        print(f"保存JSON失败: {e}")

if __name__ == "__main__":
    main()