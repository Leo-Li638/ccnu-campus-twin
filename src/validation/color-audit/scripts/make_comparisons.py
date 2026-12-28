# -*- coding: utf-8 -*-
import os, json, shutil, sys
from PIL import Image, ImageDraw, ImageFont
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
ROOT = 'Leo-Li638__ccnu-campus-twin'
AUD = f'{ROOT}/src/validation/color-audit'
REF = f'{AUD}/references'; CMP = f'{AUD}/comparisons'; SCR = f'{AUD}/screenshots'
for d in (REF, CMP, REF+'/douyin_style'):
    os.makedirs(d, exist_ok=True)
# --- copy verified references into repo ---
cp = [
 ('Leo-Li638__ccnu-campus-twin/reference/changji/raw/zhangjixiaoquzhengmen.jpg', REF+'/official_gate.jpg'),
 ('Leo-Li638__ccnu-campus-twin/reference/changji/raw/tiyuguan.jpg', REF+'/official_gym.jpg'),
 ('Leo-Li638__ccnu-campus-twin/reference/changji/raw/xueshengsushe.jpg', REF+'/official_dorm.jpg'),
 ('Leo-Li638__ccnu-campus-twin/reference/changji/raw/22222.jpg', REF+'/official_main_22222.jpg'),
 ('Leo-Li638__ccnu-campus-twin/reference/changji/raw/xintushuguan.jpg', REF+'/official_newlib_2023_oldtower.jpg'),
 ('refs_candidates/zhihu_lib/06.jpg', REF+'/zhihu_oldlib_06.jpg'),
 ('refs_candidates/zhihu_lib/07.jpg', REF+'/zhihu_oldlib_07.jpg'),
 ('refs_candidates/sohu_hongyi/01.jpg', REF+'/sohu_hongyi_01.jpg'),
 ('refs_candidates/sohu_hongyi/02.jpg', REF+'/sohu_hongyi_02.jpg'),
 ('refs_candidates/maigoo/13.jpg', REF+'/maigoo_gym_crosscheck_2017.jpg'),
 ('refs_candidates/douyin/t054.jpg', REF+'/douyin_style/t054.jpg'),
 ('refs_candidates/douyin/t062.jpg', REF+'/douyin_style/t062.jpg'),
 ('refs_candidates/douyin/t078.jpg', REF+'/douyin_style/t078.jpg'),
]
for a,b in cp:
    if os.path.exists(a): shutil.copyfile(a,b)
    else: print('MISSING SRC', a)
# --- fonts ---
def F(sz, bold=True):
    for p in ([r'C:/Windows/Fonts/msyhbd.ttc', r'C:/Windows/Fonts/msyh.ttc'] if bold else [r'C:/Windows/Fonts/msyh.ttc']):
        try: return ImageFont.truetype(p, sz)
        except Exception: pass
    return ImageFont.load_default()
de = {r['key']: r for r in json.load(open('_de_r2.json', encoding='utf-8'))['rows']}
W,H = 1680, 910
BG=(24,27,32); PANEL=(236,236,232); TXT=(238,238,232); DIM=(170,176,184); ACC=(240,205,120); BAD=(240,140,120); OK=(150,225,170)
def fit(im, mw, mh):
    r=min(mw/im.width, mh/im.height); return im.resize((max(1,int(im.width*r)), max(1,int(im.height*r))), Image.LANCZOS)
def base(title, ref_label, ren_label, verdict, vcol=OK):
    im=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(im)
    d.rectangle((0,0,W,76), fill=(18,20,24))
    d.text((34,14), title, font=F(38), fill=TXT)
    # verdict badge
    fw=d.textlength(verdict, font=F(24)); d.rounded_rectangle((W-fw-62,18,W-28,60), 12, fill=(44,48,54)); d.text((W-fw-45,25), verdict, font=F(24), fill=vcol)
    d.text((34,92), ref_label, font=F(23), fill=DIM)
    d.text((W//2+24,92), ren_label, font=F(23), fill=DIM)
    return im,d
def put_ref(im, path, crop=None, area=(30,126,810,680)):
    x0,y0,x1,y1=area; im2=Image.open(path).convert('RGB')
    if crop: im2=im2.crop(crop)
    im2=fit(im2, x1-x0, y1-y0); x=x0+((x1-x0)-im2.width)//2; y=y0+((y1-y0)-im2.height)//2
    im.paste(im2,(x,y)); ImageDraw.Draw(im).rectangle((x-1,y-1,x+im2.width,y+im2.height), outline=(90,95,102))
def card(im, lines, area=(30,126,810,680), color=(34,38,45)):
    d=ImageDraw.Draw(im); x0,y0,x1,y1=area; d.rounded_rectangle(area, 16, fill=color, outline=(92,98,108), width=2)
    y=y0+44
    for i,ln in enumerate(lines):
        col = ACC if i==0 else (TXT if len(ln)<34 else DIM)
        d.text((x0+42, y), ln, font=F(30 if i==0 else 24), fill=col); y += 58 if i==0 else 46
    return y
def put_ren(im, view, area=(W//2+24,126,W-30,680)):
    x0,y0,x1,y1=area; im2=fit(Image.open(f'{SCR}/r2_{view}.png').convert('RGB'), x1-x0, y1-y0)
    x=x0+((x1-x0)-im2.width)//2; y=y0+((y1-y0)-im2.height)//2
    im.paste(im2,(x,y)); ImageDraw.Draw(im).rectangle((x-1,y-1,x+im2.width,y+im2.height), outline=(90,95,102))
def footer(im, keys, vmean, vmax, notes, confidence, verdict_line):
    d=ImageDraw.Draw(im); y0=700
    d.rounded_rectangle((30,y0,W-30,H-24), 14, fill=(31,35,42), outline=(70,76,86))
    d.text((52,y0+16), f'区域中位色  →  r2 渲染 / 参考取样     mean ΔE00 = {vmean:.2f}   max ΔE00 = {vmax:.2f}   [{verdict_line}]', font=F(23), fill=TXT)
    x=52; y=y0+58
    for k in keys:
        r=de[k]; col=OK if r['dE00']<=8 else (ACC if r['dE00']<=12 else BAD)
        def sw(hx):
            try:
                im2=Image.new('RGB',(26,26),hx); im.paste(im2,(x,y+2)); return hx
            except Exception: return hx
        d.text((x,y), k, font=F(19), fill=DIM); x+=d.textlength(k,font=F(19))+8
        x+=32; d.text((x,y), r['render'], font=F(19), fill=TXT); x+=d.textlength(r['render'],font=F(19))+10
        d.text((x,y), '→', font=F(19), fill=DIM); x+=24
        x+=32; d.text((x,y), r['target'], font=F(19), fill=DIM); x+=d.textlength(r['target'],font=F(19))+12
        d.text((x,y), f"ΔE {r['dE00']:.2f}", font=F(19), fill=col); x+=d.textlength(f"ΔE {r['dE00']:.2f}",font=F(19))+26
        if x>W-360: x=52; y+=30
    ny=y0+112
    for ln in notes:
        d.text((52,ny), ln, font=F(20), fill=(210,214,220)); ny+=28
    d.text((W-360, y0+18), confidence, font=F(21), fill=ACC)

# 1 gate
im,d=base('南门 · 叠层石材 / 校名碑  |  多源对比 r2', '参考：官网校园风光「长吉校区正门」(2023-12 更新)', 'r2 中性渲染 · audit=1 · 无 Bloom/LUT/雾', '参考：官网 high')
put_ref(im, f'{REF}/official_gate.jpg')
put_ren(im,'gate')
footer(im, ['gate_stone','gate_tablet','gate_ink'], 6.27, 9.59,
 ['人工检查：暖灰叠层石材、层间灰缝、倒角阴影、中央/两侧门洞、米黄碑底+黑字均可分辨；未做夜景 Bloom 验证（本轮仅中性日间）。',
  '冲突记录：官网实拍为黑色书法+米黄碑底，用户锚点“暖金校名”属叙事/方案；本轮以官网 high 为准，未把字做成金色。'], 'confidence: high（石/碑）', '通过（材料颜色）')
im.save(f'{CMP}/01_south_gate.jpg', quality=92)

# 2 oldlib
im,d=base('旧图书馆 · 砖红檐口 + 淡黄墙面  |  对比 r2', '参考：知乎@花先灿 2019 实拍（阴天欠曝；取样经曝光归一）', 'r2 中性渲染 · 独立檐口/墙面材质槽', '参考：实拍 medium')
put_ref(im, f'{REF}/zhihu_oldlib_06.jpg')
put_ren(im,'oldlib')
footer(im, ['old_wall','old_eave'], 1.48, 1.71,
 ['人工检查：砖红檐口与淡黄墙面是两个独立材质槽（roughness 0.93 / 0.88），颜色与质感可分辨；檐口为凸出带，竖排“图书馆”金漆字。',
  '限制：参考照片为 2019 年阴天手机照，曝光/白平衡不稳定；HEX 由区域中位色再按中性灰/亮度归一得到，非直接像素值。'], 'confidence: medium（旧图）', '通过（颜色）')
im.save(f'{CMP}/02_old_library_eave.jpg', quality=92)

# 3 dunpin
im,d=base('敦品阁 · 黄白相间  |  对比 r2', '参考：无可核验外观照片（仅公开文字线索）', 'r2 中性渲染 · 黄墙 + 米白檐/腰线/勒脚', '未通过验收：无参考图 blocked')
card(im, ['没有可用外观参考图', '公开文字线索（长师官微/检索摘要）：', '  “黄白相间 / 温暖的色调 / 弧形屋檐”', '  微信原文返回验证码，未取得可核验外观图', '  360/必应图片仅有食堂内景与食物', '本轮处理：', '  黄墙 #c6b48f + 米白 #d8d5c9（非纯白）', '  檐口/腰线/勒脚三段白色带 + 黄墙独立材质', '  颜色只是暂定方向，不能当作“官网取样”', '  confidence: low → 不计入通过率'])
put_ren(im,'dunpin')
footer(im, ['dun_wall','dun_trim'], 3.38, 4.11,
 ['人工检查：黄白相间可辨，黄色不发柠檬黄、白色不是纯白；但“弧形屋檐”未建模，参考外形也无法核对。',
  '结论：ΔE 仅说明渲染匹配暂定色，不代表匹配真实建筑；必须补拍敦品阁外观后才可判定。'], 'confidence: low（阻塞）', '阻塞 / 不计入通过')
im.save(f'{CMP}/03_dunpin.jpg', quality=92)

# 4 newlib
im,d=base('新图书馆 · 临湖弧形红棕  |  对比 r2', '参考：官网 2023 旧塔（与 2026 弧形新馆不符）+ 2026 文字线索', 'r2 中性渲染 · 红棕墙 + 三面南向玻璃带（暂定）', '未通过验收：无同代实拍 blocked')
# split left: official old tower top, card bottom
card(im, ['', ''], area=(30,126,810,680), color=(34,38,45))
put_ref(im, f'{REF}/official_newlib_2023_oldtower.jpg', area=(44,140,796,420))
card(im, ['2023 官网图 = 浅灰塔楼 + 蓝玻璃（旧馆）', '2026 小红书文字（无图）：“临湖而立的弧形红棕色建筑”', '→ 二者不是同一代；本轮按 2026 方向做暂定，不冒充官网取样'], area=(30,438,810,680), color=(52,40,36))
put_ren(im,'newlib')
footer(im, ['new_wall','new_glass'], 5.14, 8.05,
 ['人工检查：红棕立面 + 蓝灰玻璃可读，玻璃未把红棕墙洗成天空蓝；三面南向玻璃带构成 U 形弧段。',
  '阻塞：无 2026 弧形新馆实拍，无法验证“弧形立面颜色与官网一致”；模型湖在主楼北侧、新图在南侧，两栋间隔约 100m，无法同框验证临水反射/洗白（本轮未验证）。'], 'confidence: low（阻塞）', '阻塞 / 不计入通过')
im.save(f'{CMP}/04_new_library_lake.jpg', quality=92)

# 5 gym
im,d=base('体育馆 · 浅灰墙 + 弧形檐口 + 蓝绿玻璃  |  对比 r2', '参考：官网校园风光「体育馆」(2023-12 更新)', 'r2 中性渲染 · 长立面玻璃带', '参考：官网 medium')
put_ref(im, f'{REF}/official_gym.jpg')
put_ren(im,'gym')
footer(im, ['gym_wall','gym_glass'], 2.96, 4.50,
 ['人工检查：浅灰墙、浅灰檐口、蓝绿玻璃带、白/浅灰基调与参考一致；无蓝灰大屋面，无镜面洗白。',
  '形状阻塞：模型 #109 为 OSM 矩形 ring4（直檐、长条体量），参考照片的“弧形屋檐/弧形体量”未建模；本轮只验收颜色与玻璃带位置，不能声称弧形已实现。'], 'confidence: medium（颜色）', '颜色通过 / 形状未通过')
im.save(f'{CMP}/05_gym_curved_eave.jpg', quality=92)

# 6 hongyi
im,d=base('弘毅堂 · 米色门架 + 蓝绿玻璃幕墙 + 红字  |  对比 r2', '参考：搜狐/长师官微 2017 实拍（640×480）', 'r2 中性渲染 · 玻璃幕墙 + 红字标识', '参考：实拍 medium')
put_ref(im, f'{REF}/sohu_hongyi_01.jpg')
put_ren(im,'hongyi')
footer(im, ['hon_wall','hon_glass','hon_sign'], 2.97, 4.50,
 ['人工检查：米色门架、蓝绿玻璃幕墙、红色“弘毅堂”字均可辨；没有做成灰白方楼。',
  '限制：参考为 2017 年官微转载图（640×480），不排除后续立面改造；本轮按 2017 实拍取色，confidence medium。'], 'confidence: medium（2017 实拍）', '通过（颜色）')
im.save(f'{CMP}/06_hongyi_hall.jpg', quality=92)

# 7 main
im,d=base('主楼 / 教学综合楼 · 暖灰白塔楼 + 蓝玻璃条带  |  对比 r2', '参考：官网校园风光「教学综合楼」22222（日间）', 'r2 中性渲染 · 东南斜视（新图在南侧遮挡正南机位）', '参考：官网 high')
put_ref(im, f'{REF}/official_main_22222.jpg')
put_ren(im,'main')
footer(im, ['main_wall','main_glass'], 1.70, 1.99,
 ['人工检查：暖灰白塔楼、蓝玻璃中央条带、灰色女儿墙可辨；未用 222.jpg 蓝调时刻做夜间/蓝调验收。',
  '机位限制：新图书馆紧贴主楼南侧，正南机位被新图遮挡；本轮用东南斜视。条带世界坐标居中（u=0.40–0.60），因透视在画面中偏右；尚德广场未在本轮取景验证。'], 'confidence: high（颜色）', '通过（颜色）')
im.save(f'{CMP}/07_main_shangde.jpg', quality=92)

# 8 dorm
im,d=base('学生公寓（第四学生公寓）· 米白墙 + 蓝灰腰线  |  对比 r2', '参考：官网校园风光「学生宿舍」', 'r2 中性渲染 · 米白墙 + 蓝灰腰线/边条', '参考：官网 medium')
put_ref(im, f'{REF}/official_dorm.jpg')
put_ren(im,'dorm')
footer(im, ['dorm_wall','dorm_trim'], 2.49, 2.56,
 ['人工检查：米白/奶油墙（非纯白）+ 蓝灰横向腰线与竖向边条可辨，窗户深色框未过度镜面化。',
  '限制：官网仅一张宿舍照片，无法逐栋核对；本轮以 #122 第四学生公寓为代表。'], 'confidence: medium', '通过（颜色）')
im.save(f'{CMP}/08_dorm.jpg', quality=92)
print('comparisons saved:', sorted(os.listdir(CMP)))

