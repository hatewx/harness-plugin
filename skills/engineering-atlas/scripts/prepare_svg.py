#!/usr/bin/env python3
"""展开工程图语义配色，检查自包含 SVG，并按论文物理尺寸校验文字与线宽。"""
import argparse
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET

SVG_NS = 'http://www.w3.org/2000/svg'
ET.register_namespace('', SVG_NS)
VARIABLE = re.compile(r'var\(\s*(--[\w-]+)\s*\)')
NUMBER = re.compile(r'^([\d.]+)(?:px)?$')


def number(value):
    """读取 SVG 用户单位；拒绝无法可靠测量的相对单位。"""
    match = NUMBER.fullmatch(value.strip())
    if not match:
        raise ValueError(f'无法测量的尺寸 {value!r}，请使用显式数字或 px')
    return float(match.group(1))


def prepare(source, theme, output, width_mm=None):
    """应用主题，并在输出前完成有界的静态检查。"""
    if source.resolve() == output.resolve():
        raise ValueError('输出不能覆盖源 SVG；保留可编辑原稿')
    palettes = json.loads((Path(__file__).resolve().parents[1] / 'assets/themes.json').read_text())['themes']
    raw = source.read_text()
    variables = dict(re.findall(r'(--[\w-]+)\s*:\s*([^;}]+)', raw))
    variables.update({'--' + key: value for key, value in palettes[theme].items()})

    def resolve(match):
        """替换一个语义变量，未定义的变量立即报错。"""
        key = match.group(1)
        if key not in variables:
            raise ValueError(f'未定义的颜色变量 {key}')
        return variables[key].strip()

    resolved = VARIABLE.sub(resolve, raw)
    if 'var(' in resolved or '@import' in resolved or '<!ENTITY' in resolved:
        raise ValueError('存在未展开的变量、外部样式或实体，请先内联资源')
    root = ET.fromstring(resolved)
    if root.tag != f'{{{SVG_NS}}}svg':
        raise ValueError('输入必须是带 SVG 命名空间的矢量图')
    ids = {node.get('id') for node in root.iter() if node.get('id')}
    for node in root.iter():
        tag = node.tag.rsplit('}', 1)[-1]
        if tag in {'image', 'foreignObject', 'script', 'filter', 'linearGradient', 'radialGradient'}:
            raise ValueError(f'平面矢量准备不支持 {tag}；请保留独立原稿并手动处理')
        for key, value in node.attrib.items():
            if key.rsplit('}', 1)[-1] == 'href' and (not value.startswith('#') or value[1:] not in ids):
                raise ValueError(f'非自包含或无效引用：{value}')
            for ref in re.findall(r'url\(([^)]+)\)', value):
                ref = ref.strip("\"' ")
                if not ref.startswith('#') or ref[1:] not in ids:
                    raise ValueError(f'非自包含或无效 URL：{ref}')
        if tag == 'style' and node.text:
            css = node.text
            if re.search(r'url\(|@|font-size\s*:|stroke(?:-width)?\s*:', css):
                raise ValueError('尺寸或描边依赖 CSS；请改为显式 SVG 属性后再校验')
    root_style = root.get('style', '')
    declarations = [part.strip() for part in root_style.split(';') if part.strip()]
    if any(not re.fullmatch(r'--[\w-]+\s*:[^;]+', part) for part in declarations):
        raise ValueError('根 style 只允许语义变量声明；其他样式请改为显式 SVG 属性')
    root.attrib.pop('style', None)
    result = {'theme': theme, 'output': str(output)}
    if theme in {'paper', 'mono'} or width_mm is not None:
        width_mm = 180 if width_mm is None else width_mm
        if width_mm <= 0:
            raise ValueError('最终宽度必须大于零')
        viewbox = [float(v) for v in re.split(r'[ ,]+', root.get('viewBox', '').strip())]
        if len(viewbox) != 4 or min(viewbox[2:]) <= 0:
            raise ValueError('必须提供有效 viewBox')
        scale = width_mm * 72 / 25.4 / viewbox[2]
        fonts, strokes = [], []

        def measure(node, inherited_stroke='none', inherited_width='1'):
            """检查显式文本尺寸与继承描边，拒绝会改变物理比例的变换。"""
            transform = node.get('transform', '')
            if transform and re.search(r'scale|matrix|skew', transform):
                raise ValueError('存在缩放／矩阵变换；请展开几何后再校验物理尺寸')
            if 'vector-effect' in node.attrib:
                raise ValueError('存在 vector-effect；请改为固定描边后校验')
            if 'style' in node.attrib:
                raise ValueError('存在内联 style；请将属性显式化后校验尺寸')
            tag = node.tag.rsplit('}', 1)[-1]
            stroke = node.get('stroke', inherited_stroke)
            width = node.get('stroke-width', inherited_width)
            if tag in {'text', 'tspan'} and ''.join(node.itertext()).strip():
                if tag == 'text' and node.get('font-size') is None:
                    raise ValueError('每个 text 必须有显式 font-size')
                if node.get('font-size'):
                    fonts.append(number(node.get('font-size')) * scale)
            if stroke != 'none' and tag in {'path', 'rect', 'circle', 'ellipse', 'line', 'polyline', 'polygon', 'use'}:
                symbol_scale = 1
                if tag == 'use':
                    reference = node.get('href', node.get('{http://www.w3.org/1999/xlink}href', ''))
                    target = next((item for item in root.iter() if item.get('id') == reference[1:]), None)
                    if target is None or target.tag.rsplit('}', 1)[-1] != 'symbol':
                        raise ValueError('物理尺寸检查只支持 use 引用简单 symbol')
                    box = [float(v) for v in re.split(r'[ ,]+', target.get('viewBox', '').strip())]
                    if len(box) != 4 or min(box[2:]) <= 0 or not node.get('width') or not node.get('height'):
                        raise ValueError('symbol 需要 viewBox，use 需要显式 width 和 height')
                    if any(item.get('preserveAspectRatio', 'xMidYMid meet') != 'xMidYMid meet' for item in [node, target]):
                        raise ValueError('symbol 尺寸检查只支持默认 xMidYMid meet')
                    if any(any(key in item.attrib for key in ['stroke', 'stroke-width', 'transform', 'style'])
                           or item.tag.rsplit('}', 1)[-1] in {'use', 'svg'} for item in target.iter()):
                        raise ValueError('symbol 内存在嵌套缩放或描边覆盖；请展开符号再检查')
                    symbol_scale = min(number(node.get('width')) / box[2], number(node.get('height')) / box[3])
                strokes.append(number(width) * scale * symbol_scale)
            for child in node:
                measure(child, stroke, width)

        measure(root)
        if fonts and min(fonts) < 8:
            raise ValueError(f'最终文字过小：{min(fonts):.2f}pt < 8pt；请精简／重排，而非只放大位图')
        if strokes and min(strokes) < 0.5:
            raise ValueError(f'最终描边过细：{min(strokes):.2f}pt < 0.5pt')
        root.set('width', f'{width_mm:g}mm')
        root.set('height', f'{width_mm * viewbox[3] / viewbox[2]:g}mm')
        result.update(width_mm=width_mm, min_font_pt=round(min(fonts), 2) if fonts else None,
                      min_stroke_pt=round(min(strokes), 2) if strokes else None)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(ET.tostring(root, encoding='unicode') + '\n')
    return result


def main():
    """提供可复用 CLI；失败时不写入新文件。"""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('--theme', choices=['personal', 'pinefield', 'paper', 'mono'], default='personal')
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--width-mm', type=float)
    args = parser.parse_args()
    try:
        print(json.dumps(prepare(args.source, args.theme, args.output, args.width_mm), ensure_ascii=False))
    except (ValueError, ET.ParseError, OSError) as error:
        parser.exit(2, f'{error}\n')


if __name__ == '__main__':
    main()
