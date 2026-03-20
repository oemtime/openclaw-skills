# 视频剪辑技能 - 2只猫项目经验教训

**日期**: 2026-03-18  
**项目**: 2只猫AI配音视频制作  
**状态**: ✅ 已完成并复盘

---

## 🎯 核心成果

建立了一套完整的视频剪辑+字幕烧录工作流，支持：
- 多素材拼接（支持不同分辨率）
- 自动缩放裁剪（消除黑边）
- 倒放特效
- PIL绘制中文字幕（避免乱码）
- 精确时长控制

---

## ❌ 错误记录与修复

### 错误1: 视频时长超标
**现象**: 生成26秒视频，而非目标16秒  
**原因**: `concatenate_videoclips` 后未限制输出时长  
**修复**: 添加 `.subclipped(0, 16)`  
**自检命令**: `ffprobe -v error -show_entries format=duration -of csv=p=0 视频.mp4`

### 错误2: 素材有黑边
**现象**: 部分镜头四周大黑边，只有一个是满屏  
**原因**: 素材分辨率不统一（720p/1080p/2K混用）  
**修复**: 统一用 `scale=1280:720:force_original_aspect_ratio=decrease,pad=1280:720`  
**注意**: `force_original_aspect_ratio=decrease` 保持比例，`pad` 填充黑边而非拉伸

### 错误3: 字幕乱码
**现象**: 中文字幕显示为方框/乱码  
**原因**: moviepy默认字体不支持中文  
**修复**: 改用PIL手动绘制字幕，使用系统苹方字体(PingFang.ttc)  
**代码**:
```python
from PIL import Image, ImageDraw, ImageFont
font = ImageFont.truetype("/System/Library/Fonts/PingFang.ttc", 48)
```

### 错误4: 音频缺失
**现象**: 视频无声音  
**原因**: 部分素材本身无音频轨道  
**修复**: 用 `anullsrc` 生成静音轨道补齐  
**命令**: `ffmpeg -f lavfi -i anullsrc=r=48000:cl=stereo`

---

## ✅ 标准工作流

```python
#!/usr/bin/env python3
"""标准视频剪辑+字幕模板"""
from moviepy import VideoFileClip, CompositeVideoClip, concatenate_videoclips
from moviepy.video.VideoClip import ImageClip
from PIL import Image, ImageDraw, ImageFont
import numpy as np

# 1. 准备素材（统一处理）
# ffmpeg -i input.mp4 -vf "scale=1280:720:force_original_aspect_ratio=decrease,pad=1280:720:(ow-iw)/2:(oh-ih)/2" -c:v libx264 -c:a aac output.mp4

# 2. 加载并拼接
clips = [VideoFileClip(f"/tmp/fix{i}.mp4") for i in range(1, 7)]
video = concatenate_videoclips(clips, method="compose")

# 3. 添加字幕（PIL方式）
def create_text_frame(text, size=(1280, 720)):
    img = Image.new('RGBA', size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    font = ImageFont.truetype("/System/Library/Fonts/PingFang.ttc", 48)
    
    bbox = draw.textbbox((0, 0), text, font=font)
    x = (size[0] - (bbox[2]-bbox[0])) // 2
    y = size[1] - (bbox[3]-bbox[1]) - 80
    
    # 描边
    for dx in [-2, 0, 2]:
        for dy in [-2, 0, 2]:
            if dx or dy:
                draw.text((x+dx, y+dy), text, font=font, fill=(0,0,0,255))
    draw.text((x, y), text, font=font, fill=(255,255,255,255))
    return np.array(img)

subtitles = [(0, 3, "字幕1"), (3, 6, "字幕2")]
subtitle_clips = []
for start, end, text in subtitles:
    txt_clip = ImageClip(create_text_frame(text))
    txt_clip = txt_clip.with_start(start).with_end(end)
    subtitle_clips.append(txt_clip)

# 4. 合成并限制时长
final = CompositeVideoClip([video] + subtitle_clips, size=(1280, 720))
final = final.subclipped(0, 16)  # ⭐关键：限制时长

# 5. 输出
final.write_videofile("output.mp4", codec='libx264', audio_codec='aac', threads=4)
```

---

## 🔍 自检清单（交付前必做）

| 检查项 | 命令 | 通过标准 |
|--------|------|----------|
| 时长 | `ffprobe -show_entries format=duration` | 等于目标时长 |
| 分辨率 | `ffprobe -show_entries stream=width,height` | 1280x720 |
| 字幕 | 目视检查 | 中文正常、无乱码 |
| 音频 | `ffprobe -show_entries stream=codec_type` | 有audio流 |
| 文件大小 | `ls -lh` | > 1MB |

---

## 📚 关键参数解释

### FFmpeg缩放参数
```
scale=1280:720:force_original_aspect_ratio=decrease
```
- `decrease`: 按比例缩小，不拉伸
- 结果可能小于目标尺寸，需要pad填充

```
pad=1280:720:(ow-iw)/2:(oh-ih)/2
```
- `ow/oh`: 输出宽高
- `iw/ih`: 输入宽高
- 计算居中偏移量，四周填充黑边

### MoviePy注意事项
1. `concatenate_videoclips` 后视频时长是累加的
2. 必须用 `subclipped()` 截断，不会自动截
3. `CompositeVideoClip` 叠加字幕时，所有clip必须有明确时长

---

## 🎯 使用触发词

当用户提到以下任一内容时，调用此技能：
- "剪辑视频"
- "加字幕"
- "视频拼接"
- "烧录字幕"
- "视频有黑边"
- "字幕乱码"
- "2只猫"

---

*最后更新: 2026-03-18*  
*教训来源: 老板亲自质检，血泪教训*
