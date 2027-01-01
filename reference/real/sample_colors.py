# -*- coding: utf-8 -*-
"""
长春师范大学长吉校区 · 真图取色脚本
从官网/ B 站实拍照片的指定区域取中位色（sRGB），输出 sampled_colors.json。

用法:  python sample_colors.py            # 取色 + 生成 ROI 校验拼图 .tmp/roi_check_*.jpg
      python sample_colors.py --check    # 只生成校验拼图
ROI 用归一化坐标 (x0,y0,x1,y1)，与图片分辨率无关。
"""
import json, os, sys
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(ROOT, '..', '..'))
CHANJI = os.path.join(REPO, 'reference', 'changji', 'raw')
BILI = os.path.join(REPO, 'reference', 'real', 'bilibili')
TMP = os.path.join(REPO, '.tmp')

# name -> (source file, [(roi_id, label, (x0,y0,x1,y1))])
SPEC = {
    # 官网《校园风光》原图（2023-12-11 资源）：南门
    'south_gate_pano': (os.path.join(CHANJI, 'zhangjixiaoquzhengmen.jpg'), [
        ('stone_lit',   '叠层石块·受光',   (0.72, 0.167, 0.91, 0.233)),
        ('stone_mid',   '叠层石块·中间调', (0.44, 0.22, 0.60, 0.32)),
        ('stone_shade', '叠层石块·背光',   (0.60, 0.45, 0.70, 0.58)),
        ('tablet',      '校名碑板·米黄',   (0.14, 0.520, 0.55, 0.565)),
    ]),
    # B 站封面 BV1vJ411A7ZC：南门校名墙近景（傍晚偏暗，仅作交叉核对）
    'south_gate_near': (os.path.join(BILI, 'BV1vJ411A7ZC.jpg'), [
        ('stone',  '灰色叠石',      (0.05, 0.03, 0.35, 0.18)),
        ('tablet', '校名碑板',      (0.07, 0.24, 0.92, 0.31)),
    ]),
    # 官网主楼日间实拍（蓝天背景）
    'main_22222': (os.path.join(CHANJI, '22222.jpg'), [
        ('wall_lit',  '主楼塔身·受光面', (0.533, 0.148, 0.578, 0.258)),
        ('glass',     '裙楼蓝玻璃',      (0.50, 0.812, 0.561, 0.904)),
    ]),
    # B 站封面 BV19E41167Yp：宣传片主楼航拍（阴天/傍晚，色偏灰）
    'main_bili': (os.path.join(BILI, 'BV19E41167Yp.jpg'), [
        ('wall_dusk', '主楼方格石墙·傍晚', (0.365, 0.44, 0.47, 0.55)),
        ('roof',      '主楼屋顶',         (0.52, 0.235, 0.575, 0.275)),
    ]),
    # 官网《校训石》实拍：花岗岩 + 主楼（白墙/蓝绿玻璃）+ 左侧粉色砖楼
    'main_cuishishi': (os.path.join(CHANJI, 'IMG_9537.jpeg'), [
        ('granite', '校训石·花岗岩',    (0.05, 0.50, 0.95, 0.55)),
        ('wall',    '主楼白墙',         (0.30, 0.08, 0.34, 0.16)),
        ('glass',   '主楼蓝绿玻璃',     (0.245, 0.35, 0.30, 0.40)),
        ('brick',   '左侧砖红粉楼',     (0.03, 0.30, 0.07, 0.38)),
    ]),
    # 官网美术学院实拍
    'art_IMG9639': (os.path.join(CHANJI, 'IMG_9639.jpg'), [
        ('wall',   '美术学院·米黄墙',   (0.68, 0.62, 0.90, 0.82)),
        ('glass',  '竖向蓝玻璃',        (0.614, 0.47, 0.655, 0.58)),
        ('red',    '竖向红条带',        (0.350, 0.78, 0.383, 0.95)),
    ]),
    # 官网体育馆实拍
    'gym': (os.path.join(CHANJI, 'tiyuguan.jpg'), [
        ('wall',  '体育馆白墙',     (0.33, 0.30, 0.38, 0.36)),
        ('glass', '弧形蓝绿玻璃带', (0.80, 0.30, 0.97, 0.325)),
    ]),
    # 官网学生宿舍实拍（逆光/蓝调，墙距归一参考）
    'dorm': (os.path.join(CHANJI, 'xueshengsushe.jpg'), [
        ('wall',  '宿舍背光墙（蓝调）', (0.49, 0.17, 0.62, 0.19)),
        ('wall_lit', '宿舍受光墙',      (0.66, 0.20, 0.80, 0.25)),
        ('band',  '蓝色腰线',           (0.49, 0.160, 0.62, 0.168)),
    ]),
    # B 站封面 BV1jC4y1g7Jb：学生食堂外立面（橙红招牌 + 黄雨棚）
    'canteen_bili': (os.path.join(BILI, 'BV1jC4y1g7Jb.jpg'), [
        ('sign',   '学生食堂橙红招牌', (0.20, 0.105, 0.95, 0.125)),
        ('canopy', '黄色雨棚',         (0.011, 0.178, 0.067, 0.235)),
    ]),
}

def med_hex(im, roi):
    w, h = im.size
    x0, y0, x1, y1 = roi
    box = (int(x0 * w), int(y0 * h), max(int(x1 * w), int(x0 * w) + 1), max(int(y1 * h), int(y0 * h) + 1))
    crop = im.crop(box).convert('RGB')
    px = list(crop.getdata())
    px.sort(key=lambda c: c[0] * 0.299 + c[1] * 0.587 + c[2] * 0.114)
    r, g, b = px[len(px) // 2]
    return '#%02X%02X%02X' % (r, g, b), box

def main():
    check_only = '--check' in sys.argv
    out = {'campus': '长春师范大学长吉校区', 'method': '实拍区域中位色（sRGB, 未做曝光归一）', 'sources': {}}
    os.makedirs(TMP, exist_ok=True)
    for key, (path, rois) in SPEC.items():
        if not os.path.exists(path):
            print('MISSING', path); continue
        im = Image.open(path).convert('RGB')
        entry = {'file': os.path.relpath(path, REPO).replace('\\', '/'), 'size': list(im.size), 'samples': {}}
        if not check_only:
            for rid, label, roi in rois:
                hx, box = med_hex(im, roi)
                entry['samples'][rid] = {'label': label, 'hex': hx, 'roi': list(roi)}
                print(f'{key:16s} {rid:11s} {hx}  {label}')
        # ROI 校验拼图
        th = im.copy(); th.thumbnail((900, 900))
        dr = ImageDraw.Draw(th)
        sx, sy = th.size[0] / im.size[0], th.size[1] / im.size[1]
        for rid, label, roi in rois:
            w, h = im.size
            bx = (roi[0] * w * sx, roi[1] * h * sy, roi[2] * w * sx, roi[3] * h * sy)
            dr.rectangle(bx, outline=(255, 0, 255), width=3)
            dr.text((bx[0] + 4, max(bx[1] - 14, 2)), rid, fill=(255, 0, 255))
        th.save(os.path.join(TMP, 'roi_' + key + '.jpg'), quality=80)
        if entry['samples']:
            out['sources'][key] = entry
    with open(os.path.join(ROOT, 'sampled_colors.json'), 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print('written sampled_colors.json')

if __name__ == '__main__':
    main()
