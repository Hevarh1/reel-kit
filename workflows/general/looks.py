"""Reel treatments. Filters run per clip, after reframing to 1080x1920."""

LOOKS = {
    'cinematic': {'caption': 'editorial', 'description': 'Warm muted grade, film grain and wide cinema bars; fades at clip boundaries.'},
    'travel': {'caption': 'minimal', 'description': 'Bright warm color, airy cream border and corner accents; gentle fades.'},
    'energetic': {'caption': 'pop', 'description': 'High contrast, vivid color, bold colored edge bars and white flash cuts.'},
    'documentary': {'caption': 'documentary', 'description': 'Muted color, subtle vignette and a slim documentary frame; fades.'},
    'retro': {'caption': 'typewriter', 'description': 'Faded warm color, grain, rounded-era inset frame and a white flash.'},
    'noir': {'caption': 'bold', 'description': 'High contrast monochrome with black cinema bars and vignette.'},
    'neon': {'caption': 'neon', 'description': 'Cool saturated grade, cyan and magenta framing, with dark fades.'},
    'scrapbook': {'caption': 'pastel', 'description': 'Warm soft picture inset in a paper frame, with colored tape accents.'},
    'product': {'caption': 'clean', 'description': 'Clean bright product framing with an off-white mat and fine accents.'},
    'news': {'caption': 'headline', 'description': 'Crisp cool grade with a broadcast header, bottom ticker panel and red rules.'},
}


def look_filter(name: str, duration: float) -> str:
    """Return FFmpeg filters for one clip; effects and fades reset at each cut."""
    if name not in LOOKS:
        raise ValueError('Unknown reel look: ' + name)
    # Inset/pad changes the geometry instead of covering the center of the video.
    filters = {
        'cinematic': 'eq=contrast=1.12:saturation=0.76:brightness=-0.025,colorbalance=rs=0.06:bs=-0.06,noise=alls=7:allf=t+u,drawbox=x=0:y=0:w=iw:h=190:color=black:t=fill,drawbox=x=0:y=ih-190:w=iw:h=190:color=black:t=fill',
        'travel': 'eq=contrast=1.03:saturation=1.24:brightness=0.035,colorbalance=rs=0.035:bs=-0.025,scale=1000:1680,pad=1080:1920:40:120:0xfff2dc,drawbox=x=65:y=145:w=120:h=8:color=0xf29464:t=fill,drawbox=x=895:y=1750:w=120:h=8:color=0xf29464:t=fill',
        'energetic': 'eq=contrast=1.25:saturation=1.55,drawbox=x=0:y=0:w=28:h=ih:color=0xff3b39:t=fill,drawbox=x=iw-28:y=0:w=28:h=ih:color=0xffe430:t=fill,drawbox=x=28:y=180:w=150:h=16:color=0xffe430:t=fill',
        'documentary': 'eq=contrast=1.08:saturation=0.62,vignette=PI/5,drawbox=x=50:y=230:w=iw-100:h=ih-460:color=white@0.5:t=3',
        'retro': 'eq=contrast=0.9:saturation=0.65:brightness=0.035,colorbalance=rs=0.09:gs=0.025:bs=-0.08,noise=alls=13:allf=t+u,scale=1000:1720,pad=1080:1920:40:100:0x302821,drawbox=x=65:y=125:w=950:h=1670:color=0xe9d7a7@0.8:t=5',
        'noir': 'hue=s=0,eq=contrast=1.35:brightness=-0.025,vignette=PI/4,drawbox=x=0:y=0:w=iw:h=165:color=black:t=fill,drawbox=x=0:y=ih-165:w=iw:h=165:color=black:t=fill',
        'neon': 'eq=contrast=1.18:saturation=1.3:brightness=-0.05,colorbalance=rs=-0.06:bs=0.13,drawbox=x=38:y=200:w=1004:h=1520:color=0x24efff@0.8:t=7,drawbox=x=60:y=225:w=960:h=1470:color=0xf643e8@0.7:t=4',
        'scrapbook': 'eq=contrast=0.93:saturation=0.78:brightness=0.035,colorbalance=rs=0.05:bs=-0.04,scale=940:1500,pad=1080:1920:70:210:0xf5e9d8,drawbox=x=75:y=160:w=240:h=60:color=0xe8aa91@0.8:t=fill,drawbox=x=765:y=1690:w=240:h=60:color=0x9bbdb3@0.8:t=fill',
        'product': 'eq=contrast=1.03:saturation=0.95:brightness=0.04,scale=960:1580,pad=1080:1920:60:170:0xf5f4f0,drawbox=x=80:y=190:w=920:h=1540:color=0x999d9a@0.8:t=3,drawbox=x=460:y=1780:w=160:h=8:color=0x9a8170:t=fill',
        'news': 'eq=contrast=1.16:saturation=0.85,colorbalance=bs=0.04,scale=1080:1490,pad=1080:1920:0:220:0x101e31,drawbox=x=0:y=190:w=iw:h=30:color=0xe63136:t=fill,drawbox=x=0:y=1710:w=iw:h=30:color=0xe63136:t=fill,drawbox=x=0:y=1740:w=iw:h=180:color=0x132b4a:t=fill',
    }
    fade = min(0.18, duration / 4)
    color = 'white' if name in ('energetic', 'retro') else 'black'
    # A short transition at each clip boundary keeps timing and audio unchanged.
    return filters[name] + f',fade=t=in:st=0:d={fade}:color={color},fade=t=out:st={max(0, duration-fade)}:d={fade}:color={color}'
