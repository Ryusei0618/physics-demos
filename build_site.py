#!/usr/bin/env python3
"""Build script for the High School Physics Interactive Courseware site."""

from __future__ import annotations

import html
import json
import pathlib
import re

SOURCE_DIR = pathlib.Path(r"E:\DSH Data\物理课件")
SITE_DIR = pathlib.Path(__file__).resolve().parent
DEMOS_DIR = SITE_DIR / "demos"
CATALOG_PATH = SITE_DIR / "catalog.json"
INDEX_PATH = SITE_DIR / "index.html"

AUTHOR_NAME = "Ryusei"
AUTHOR_GITHUB_USER = "Ryusei0618"
AUTHOR_GITHUB_URL = "https://github.com/Ryusei0618"
COPYRIGHT_NOTE = "© 2026 Ryusei 原创制作 · 仅供教学交流与学习使用"

REPORT_COMMENT_RE = re.compile(
    r"\s*<!--\s*(?:(?:DSH|AGY)-REPORT:START\b.*?(?:DSH|AGY)-REPORT:END|CLOUD_AGENT_REPORT_START\b.*?CLOUD_AGENT_REPORT_END|ANTIGRAVITY_REPORT\b.*?|\[DSH-SELF-REPORT\].*?)\s*-->\s*",
    re.IGNORECASE | re.DOTALL,
)
TITLE_RE = re.compile(r"<title[^>]*>(.*?)</title>", re.IGNORECASE | re.DOTALL)

MODULES: dict[str, dict[str, object]] = {
    "必修一": {
        "id": "bx1",
        "order": 1,
        "bg": "#eef2ff",
        "fg": "#4338ca",
        "border": "#c7d2fe",
        "desc": "运动的描述、匀变速直线运动、相互作用、力与平衡、牛顿运动定律",
    },
    "必修二": {
        "id": "bx2",
        "order": 2,
        "bg": "#e0f2fe",
        "fg": "#0369a1",
        "border": "#bae6fd",
        "desc": "功和机械能、抛体运动、圆周运动、万有引力定律及航天",
    },
    "必修三": {
        "id": "bx3",
        "order": 3,
        "bg": "#f3e8ff",
        "fg": "#7e22ce",
        "border": "#e9d5ff",
        "desc": "静电力与电场强度、电势能与电势差、恒定电流、闭合电路、电磁场",
    },
    "选择性必修": {
        "id": "xbx",
        "order": 4,
        "bg": "#d1fae5",
        "fg": "#047857",
        "border": "#a7f3d0",
        "desc": "动量与机械波、光学、电磁感应与交变电流、热学与原子物理",
    },
    "通用专题": {
        "id": "general",
        "order": 5,
        "bg": "#fef3c7",
        "fg": "#b45309",
        "border": "#fde68a",
        "desc": "跨模块综合专题与拓展物理实验",
    },
}

# Ordered curriculum mapping rules aligned with LuKe (2019, Liao Boqin).
CURRICULUM_RULES: list[dict[str, object]] = [
    # 必修一
    {
        "keywords": ["必修一概念辨析"],
        "module": "必修一",
        "chapter_group": "必修一 · 全册综合复习",
        "chapter": "必修第一册 · 全册综合复习专题（第1–5章）",
        "sort_key": 100,
        "title": "必修一概念辨析 · 4选2",
        "summary": "鲁科版 2019 全 5 章 35 考点 350 论断，漳州期末高频权重驱动；教室大屏与手机双端自适应，支持在线练习与离线单文件下载",
        "tags": ["35 考点 · 350 论断", "高频权重驱动", "双端自适应"],
        "icon": "balance",
        "theme": "mechanics",
    },
    {
        "keywords": ["打点计时器", "瞬时速度"],
        "module": "必修一",
        "chapter_group": "第2章 匀变速直线运动",
        "chapter": "第2章 匀变速直线运动 · 第4节 科学测量：做直线运动物体的瞬时速度",
        "sort_key": 204,
        "title": "打点计时器与瞬时速度",
        "summary": "缩放时间间隔 Δt，动态体验平均速度逼近瞬时速度的极限过程",
        "tags": ["纸带测速", "极限思想", "Δx/Δt 逼近"],
        "icon": "motion",
        "theme": "kinematics",
    },
    {
        "keywords": ["微元法", "位移变化规律"],
        "module": "必修一",
        "chapter_group": "第2章 匀变速直线运动",
        "chapter": "第2章 匀变速直线运动 · 第2节 位移变化规律",
        "sort_key": 202,
        "title": "匀变速直线运动 · 微元法",
        "summary": "逐步细分区间条形面积，直观推导匀变速直线运动位移公式",
        "tags": ["v-t 图像面积", "微元累加", "位移公式"],
        "icon": "graph",
        "theme": "kinematics",
    },
    {
        "keywords": ["追及相遇"],
        "module": "必修一",
        "chapter_group": "第2章 匀变速直线运动",
        "chapter": "第2章 匀变速直线运动 · 专题：追及与相遇",
        "sort_key": 206,
        "title": "追及相遇问题实验室",
        "summary": "联动调节初速度与加速度，同步观测 v-t 图像与共速临界距离",
        "tags": ["v-t 图像", "临界共速", "相对位移"],
        "icon": "motion",
        "theme": "kinematics",
    },
    {
        "keywords": ["自由落体"],
        "module": "必修一",
        "chapter_group": "第2章 匀变速直线运动",
        "chapter": "第2章 匀变速直线运动 · 第5节 自由落体运动",
        "sort_key": 205,
        "title": "自由落体运动与伽利略斜面外推",
        "summary": "牛顿管对比真空与空气下落，呈现 1:3:5:7 频闪规律，伽利略斜面 s-t² 自动外推",
        "tags": ["牛顿管对比", "1:3:5:7 频闪", "s-t² 自动外推"],
        "icon": "gravity",
        "theme": "kinematics",
    },
    {
        "keywords": ["重心"],
        "module": "必修一",
        "chapter_group": "第3章 相互作用",
        "chapter": "第3章 相互作用 · 第1节 重力与重心",
        "sort_key": 301,
        "title": "重力与重心探究",
        "summary": "交互式盘子平衡、注水瓶重心升降与倾倒稳度直观探究",
        "tags": ["等效作用点", "悬挂法", "稳度分析"],
        "icon": "gravity",
        "theme": "mechanics",
    },
    {
        "keywords": ["弹簧弹力", "伸长量", "胡克"],
        "module": "必修一",
        "chapter_group": "第3章 相互作用",
        "chapter": "第3章 相互作用 · 第2节 科学探究：弹力（实验）",
        "sort_key": 302,
        "title": "探究弹簧弹力与伸长量关系",
        "summary": "挂钩码模拟测读与误差估读，自动绘制 F-x 散点及最小二乘拟合",
        "tags": ["胡克定律", "F-x 图像", "最小二乘拟合"],
        "icon": "spring",
        "theme": "experiment",
    },
    {
        "keywords": ["摩擦力"],
        "module": "必修一",
        "chapter_group": "第3章 相互作用",
        "chapter": "第3章 相互作用 · 第3节 摩擦力",
        "sort_key": 303,
        "title": "",
        "summary": "动态调节拉力和接触面粗糙程度，实时观测静摩擦向滑动摩擦突变",
        "tags": ["静摩擦力", "滑动摩擦力", "动摩擦因数"],
        "icon": "balance",
        "theme": "mechanics",
    },
    {
        "keywords": ["验证力的平行四边形定则"],
        "module": "必修一",
        "chapter_group": "第4章 力与平衡",
        "chapter": "第4章 力与平衡 · 第1节 力的合成（实验探究）",
        "sort_key": 401,
        "title": "验证力的平行四边形定则",
        "summary": "还原双弹簧测力计拉至 O 点等效替代过程与平行四边形作图检验",
        "tags": ["等效替代", "双弹簧测力计", "实验作图"],
        "icon": "lab",
        "theme": "experiment",
    },
    {
        "keywords": ["力的合成"],
        "module": "必修一",
        "chapter_group": "第4章 力与平衡",
        "chapter": "第4章 力与平衡 · 第1节 科学探究：力的合成",
        "sort_key": 402,
        "title": "力的合成 · 平行四边形定则",
        "summary": "自由拖拽两分力大小与夹角，实时观察合力变化及定则几何关系",
        "tags": ["矢量合成", "合力与夹角", "等效替代"],
        "icon": "vector",
        "theme": "mechanics",
    },
    {
        "keywords": ["力的分解"],
        "module": "必修一",
        "chapter_group": "第4章 力与平衡",
        "chapter": "第4章 力与平衡 · 第2节 力的分解",
        "sort_key": 403,
        "title": "力的分解与按效果分解",
        "summary": "对比按效果分解与正交分解，动态联动斜面模型与平行四边形变形",
        "tags": ["正交分解", "斜面效应", "平行四边形定则"],
        "icon": "vector",
        "theme": "mechanics",
    },
    {
        "keywords": ["共点力的平衡"],
        "module": "必修一",
        "chapter_group": "第4章 力与平衡",
        "chapter": "第4章 力与平衡 · 第3节 共点力的平衡",
        "sort_key": 404,
        "title": "共点力的平衡条件",
        "summary": "支持斜面、悬绳、滑轮等多场景受力分析与动态平衡矢量三角形",
        "tags": ["受力分析", "动态平衡", "矢量三角形"],
        "icon": "balance",
        "theme": "mechanics",
    },
    {
        "keywords": ["水平横杆双环", "双环悬吊水瓶"],
        "module": "必修一",
        "chapter_group": "第4章 力与平衡",
        "chapter": "第4章 力与平衡 · 第3节 共点力的平衡",
        "sort_key": 405,
        "title": "水平横杆双环悬吊水瓶 · 动态平衡",
        "summary": "双轻环拖拽动态演示，支持水瓶/轻环/整体法三视角切换、60° 临界对比与大字解析",
        "tags": ["双环悬吊", "三视角受力", "60° 临界点"],
        "icon": "balance",
        "theme": "mechanics",
    },
    {
        "keywords": ["加速度与力", "牛顿第二"],
        "module": "必修一",
        "chapter_group": "第5章 牛顿运动定律",
        "chapter": "第5章 牛顿运动定律 · 第2节 探究 a 与 F、m 的关系",
        "sort_key": 502,
        "title": "探究加速度与力、质量的关系",
        "summary": "控制变量模拟补偿阻力与打点数据，生成 a-F 及 a-1/m 关系图线",
        "tags": ["控制变量法", "补偿阻力", "a-1/m 图像"],
        "icon": "lab",
        "theme": "experiment",
    },
    {
        "keywords": ["超重与失重"],
        "module": "必修一",
        "chapter_group": "第5章 牛顿运动定律",
        "chapter": "第5章 牛顿运动定律 · 第5节 超重与失重",
        "sort_key": 505,
        "title": "超重与失重课堂互动",
        "summary": "电梯升降实时联动台秤视重表盘与 a-t 曲线，呈现超重与完全失重",
        "tags": ["视重与实重", "加速度方向", "完全失重"],
        "icon": "elevator",
        "theme": "dynamics",
    },
    # 必修二
    {
        "keywords": ["功和功率", "动能定理", "机械能守恒", "重力势能", "弹性势能"],
        "module": "必修二",
        "chapter_group": "第1章 功和机械能",
        "chapter": "第1章 功和机械能",
        "sort_key": 601,
        "title": "",
        "summary": "追踪动能与势能实时转化条形图，定量验证做功与机械能守恒",
        "tags": ["功与能", "动能定理", "机械能守恒"],
        "icon": "graph",
        "theme": "dynamics",
    },
    {
        "keywords": ["平抛", "斜抛", "抛体", "曲线运动", "小船过河", "运动的合成与分解"],
        "module": "必修二",
        "chapter_group": "第2章 抛体运动",
        "chapter": "第2章 抛体运动",
        "sort_key": 602,
        "title": "",
        "summary": "同步分解水平匀速与竖直自由落体轨迹，直观展示运动独立性原理",
        "tags": ["运动合成与分解", "平抛轨迹", "独立性原理"],
        "icon": "motion",
        "theme": "kinematics",
    },
    {
        "keywords": ["圆周运动", "向心力", "向心加速度", "角速度", "线速度"],
        "module": "必修二",
        "chapter_group": "第3章 圆周运动",
        "chapter": "第3章 圆周运动",
        "sort_key": 603,
        "title": "",
        "summary": "动态调节转速与半径观察向心力矢量及临界脱轨条件变化",
        "tags": ["匀速圆周运动", "向心力", "离心现象"],
        "icon": "vector",
        "theme": "mechanics",
    },
    {
        "keywords": ["万有引力", "开普勒", "天体", "航天", "宇宙速度", "双星"],
        "module": "必修二",
        "chapter_group": "第4章 万有引力定律及航天",
        "chapter": "第4章 万有引力定律及航天",
        "sort_key": 604,
        "title": "",
        "summary": "互动演示椭圆轨道扫过面积与卫星变轨前后机械能、速度变化",
        "tags": ["开普勒定律", "万有引力", "轨道与变轨"],
        "icon": "gravity",
        "theme": "dynamics",
    },
    # 必修三
    {
        "keywords": ["库仑", "电场强度", "电场线", "静电"],
        "module": "必修三",
        "chapter_group": "第1章 静电力与电场强度",
        "chapter": "第1章 静电力与电场强度",
        "sort_key": 701,
        "title": "",
        "summary": "拖拽点电荷位置与电量，实时渲染叠加电场线分布及检验电荷受力",
        "tags": ["库仑定律", "电场强度", "电场线"],
        "icon": "vector",
        "theme": "mechanics",
    },
    {
        "keywords": ["示波管", "电子束偏转"],
        "module": "必修三",
        "chapter_group": "第2章 电势能与电势差",
        "chapter": "第2章 电势能与电势差 · 第4节 带电粒子在电场中的运动",
        "sort_key": 704,
        "title": "示波管 · 电子束偏转 3D 交互仿真",
        "summary": "3D 演示电子枪加速、偏转板电场与荧光屏余晖，滑块联动观察电子束轨迹",
        "tags": ["电子束加速", "电场偏转", "荧光屏余晖"],
        "icon": "vector",
        "theme": "kinematics",
    },
    {
        "keywords": ["电势能", "电势差", "等势面", "电容器", "带电粒子在电场"],
        "module": "必修三",
        "chapter_group": "第2章 电势能与电势差",
        "chapter": "第2章 电势能与电势差",
        "sort_key": 702,
        "title": "",
        "summary": "可视化等势面与带电粒子偏转轨迹，联动展示电势能与动能转化",
        "tags": ["电势差", "等势面", "类平抛偏转"],
        "icon": "graph",
        "theme": "kinematics",
    },
    {
        "keywords": ["欧姆定律", "电阻", "伏安特性", "多用电表", "闭合电路", "电动势"],
        "module": "必修三",
        "chapter_group": "第3–4章 恒定电流与闭合电路",
        "chapter": "第3–4章 恒定电流与闭合电路",
        "sort_key": 703,
        "title": "",
        "summary": "调节滑动变阻器阻值，同步绘出路端电压与输出功率动态曲线",
        "tags": ["闭合电路", "路端电压", "电功率"],
        "icon": "lab",
        "theme": "experiment",
    },
    {
        "keywords": ["磁场", "磁感应强度", "电磁波"],
        "module": "必修三",
        "chapter_group": "第5章 初识电磁场与电磁波",
        "chapter": "第5章 初识电磁场与电磁波",
        "sort_key": 705,
        "title": "",
        "summary": "立体呈现常见电流周围磁感线分布与电磁场相互激发传播过程",
        "tags": ["磁场", "磁感线", "电磁波"],
        "icon": "motion",
        "theme": "dynamics",
    },
    # 选择性必修
    {
        "keywords": ["动量", "冲量", "碰撞", "反冲"],
        "module": "选择性必修",
        "chapter_group": "选必一 · 第1章 动量及其守恒定律",
        "chapter": "选择性必修第一册 · 第1章 动量及其守恒定律",
        "sort_key": 801,
        "title": "",
        "summary": "调节恢复系数体验弹性与非弹性碰撞，验证碰撞前后总动量守恒",
        "tags": ["动量定理", "动量守恒", "碰撞模型"],
        "icon": "motion",
        "theme": "dynamics",
    },
    {
        "keywords": ["简谐", "单摆", "机械振动", "共振", "机械波", "多普勒"],
        "module": "选择性必修",
        "chapter_group": "选必一 · 第2–3章 机械振动与波",
        "chapter": "选择性必修第一册 · 第2–3章 机械振动与机械波",
        "sort_key": 802,
        "title": "",
        "summary": "同步联动质点振动图与波形传播图，直观分辨振速与波速关系",
        "tags": ["简谐运动", "波的图像", "干涉与衍射"],
        "icon": "graph",
        "theme": "kinematics",
    },
    {
        "keywords": ["折射", "全反射", "双缝干涉", "光的干涉", "衍射", "偏振"],
        "module": "选择性必修",
        "chapter_group": "选必一 · 第4–5章 几何与物理光学",
        "chapter": "选择性必修第一册 · 第4–5章 几何与物理光学",
        "sort_key": 804,
        "title": "",
        "summary": "改变入射角与介质折射率，实时观测全反射临界角及条纹间距变化",
        "tags": ["折射定律", "全反射", "波动光学"],
        "icon": "lab",
        "theme": "experiment",
    },
    {
        "keywords": ["安培力", "洛伦兹力", "回旋加速器", "质谱仪", "电磁感应", "法拉第", "楞次", "交变电流", "变压器", "传感器"],
        "module": "选择性必修",
        "chapter_group": "选必二 · 磁场与电磁感应",
        "chapter": "选择性必修第二册 · 磁场与电磁感应",
        "sort_key": 811,
        "title": "",
        "summary": "动态追踪磁场中粒子偏转半径、磁通量变化与感应电流方向",
        "tags": ["洛伦兹力", "电磁感应", "交变电流"],
        "icon": "vector",
        "theme": "mechanics",
    },
    {
        "keywords": ["分子动理论", "理想气体", "热力学", "原子结构", "原子核", "光电效应", "波粒二象性"],
        "module": "选择性必修",
        "chapter_group": "选必三 · 热学与近代物理",
        "chapter": "选择性必修第三册 · 热学与近代物理",
        "sort_key": 821,
        "title": "",
        "summary": "交互调节微观参数或入射光频率，直观呈现状态方程与量子规律",
        "tags": ["气体定律", "热力学定律", "波粒二象性"],
        "icon": "lab",
        "theme": "experiment",
    },
]

SVG_ICONS: dict[str, str] = {
    "motion": (
        '<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" '
        'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
        '<path d="M3 17h13"/><path d="M13 13l4 4-4 4"/><circle cx="7" cy="9" r="3"/>'
        '<path d="M12 9h8"/></svg>'
    ),
    "graph": (
        '<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" '
        'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
        '<path d="M3 3v18h18"/><path d="M6 16l5-6 4 3 5-7"/></svg>'
    ),
    "gravity": (
        '<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" '
        'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
        '<circle cx="12" cy="8" r="4"/><path d="M12 12v8"/><path d="M9 17l3 3 3-3"/>'
        '<path d="M4 21h16"/></svg>'
    ),
    "spring": (
        '<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" '
        'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
        '<path d="M6 3h12"/><path d="M12 3v3l-4 2.5 8 3-8 3 8 3-4 2.5V21"/>'
        '<rect x="8" y="19" width="8" height="3" rx="1"/></svg>'
    ),
    "vector": (
        '<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" '
        'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
        '<path d="M4 19L19 5"/><path d="M13 5h6v6"/><path d="M4 19h13"/>'
        '<path d="M4 19V7" stroke-dasharray="2.5 2.5"/></svg>'
    ),
    "balance": (
        '<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" '
        'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
        '<path d="M12 4v16"/><path d="M5 8h14"/><path d="M5 8l-2 6h4z"/>'
        '<path d="M19 8l-2 6h4z"/><path d="M8 20h8"/></svg>'
    ),
    "lab": (
        '<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" '
        'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
        '<path d="M9 3h6"/><path d="M10 3v5l-5 9a2 2 0 0 0 1.7 3h10.6a2 2 0 0 0 1.7-3l-5-9V3"/>'
        '<path d="M7.5 14h9"/></svg>'
    ),
    "elevator": (
        '<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" '
        'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
        '<rect x="5" y="4" width="14" height="16" rx="2"/><path d="M12 8v8"/>'
        '<path d="M9 11l3-3 3 3"/></svg>'
    ),
}


def clean_demo_html(text: str) -> str:
    """Strip DSH-REPORT and AGY-REPORT inspection blocks (single or paired tags)."""
    cleaned = REPORT_COMMENT_RE.sub("\n", text)
    cleaned = cleaned.replace("\r\n", "\n").replace("\r", "\n").rstrip() + "\n"
    return cleaned


def extract_title(text: str, fallback_stem: str) -> str:
    """Extract <title> text or fall back to filename stem."""
    match = TITLE_RE.search(text)
    if not match:
        return fallback_stem
    raw = html.unescape(re.sub(r"\s+", " ", match.group(1))).strip()
    return raw or fallback_stem


def polish_title(raw_title: str, fallback_stem: str) -> str:
    """Clean repetitive suffixes from raw <title> when generating display titles."""
    cleaned = re.split(r"[·｜|—]", raw_title)[0].strip()
    return cleaned or fallback_stem


def classify_demo(filename: str, raw_title: str) -> dict[str, object]:
    """Classify a courseware HTML file according to LuKe (2019) high school physics."""
    stem = pathlib.Path(filename).stem
    haystack = f"{stem} {raw_title}"

    for rule in CURRICULUM_RULES:
        keywords = rule["keywords"]
        if any(kw in haystack for kw in keywords):
            module_name = str(rule["module"])
            mod_meta = MODULES[module_name]
            display_title = str(rule["title"]) or polish_title(raw_title, stem)
            return {
                "module": module_name,
                "module_id": mod_meta["id"],
                "module_order": mod_meta["order"],
                "chapter_group": str(rule["chapter_group"]),
                "chapter": str(rule["chapter"]),
                "sort_key": rule["sort_key"],
                "title": display_title,
                "summary": str(rule["summary"]),
                "tags": list(rule["tags"]),
                "icon": str(rule["icon"]),
                "theme": str(rule["theme"]),
            }

    mod_meta = MODULES["通用专题"]
    return {
        "module": "通用专题",
        "module_id": mod_meta["id"],
        "module_order": mod_meta["order"],
        "chapter_group": "物理专题与实验拓展",
        "chapter": "物理专题与实验拓展",
        "sort_key": 900,
        "title": polish_title(raw_title, stem),
        "summary": "单文件交互物理演示课件，支持在线直连操作与离线保存使用",
        "tags": ["互动演示", "物理探究", "单文件 HTML"],
        "icon": "lab",
        "theme": "dynamics",
    }


def sync_demos() -> list[dict[str, object]]:
    """Copy and sanitize HTML demos from SOURCE_DIR to DEMOS_DIR."""
    if not SOURCE_DIR.is_dir():
        raise FileNotFoundError(f"Source directory not found: {SOURCE_DIR}")

    DEMOS_DIR.mkdir(parents=True, exist_ok=True)
    source_files = sorted(SOURCE_DIR.glob("*.html"), key=lambda p: p.name)
    source_names = {p.name for p in source_files}

    for existing in DEMOS_DIR.glob("*.html"):
        if existing.name not in source_names:
            existing.unlink()

    items: list[dict[str, object]] = []
    for src in source_files:
        raw_text = src.read_text(encoding="utf-8-sig")
        cleaned_text = clean_demo_html(raw_text)
        dest = DEMOS_DIR / src.name
        dest.write_text(cleaned_text, encoding="utf-8", newline="\n")

        size_bytes = dest.stat().st_size
        size_kb = round(size_bytes / 1024, 1)
        raw_title = extract_title(cleaned_text, src.stem)
        meta = classify_demo(src.name, raw_title)

        tags: list[str] = list(meta["tags"])
        search_tokens = [
            str(meta["title"]),
            raw_title,
            str(meta["module"]),
            str(meta["chapter_group"]),
            str(meta["chapter"]),
            str(meta["summary"]),
            src.stem,
            *tags,
        ]
        items.append(
            {
                "filename": src.name,
                "title": meta["title"],
                "raw_title": raw_title,
                "summary": meta["summary"],
                "module": meta["module"],
                "module_id": meta["module_id"],
                "module_order": meta["module_order"],
                "chapter_group": meta["chapter_group"],
                "chapter": meta["chapter"],
                "sort_key": meta["sort_key"],
                "tags": tags,
                "icon": meta["icon"],
                "theme": meta["theme"],
                "size_bytes": size_bytes,
                "size_kb": size_kb,
                "href": f"./demos/{src.name}",
                "search_text": " ".join(search_tokens).lower(),
            }
        )

    items.sort(key=lambda item: (int(item["module_order"]), int(item["sort_key"]), str(item["filename"])))
    return items


def build_catalog(items: list[dict[str, object]]) -> dict[str, object]:
    """Assemble catalog metadata dictionary and write catalog.json."""
    module_counts: dict[str, int] = {}
    chapter_groups_by_module: dict[str, list[dict[str, object]]] = {}

    for item in items:
        mod = str(item["module"])
        ch_group = str(item["chapter_group"])
        module_counts[mod] = module_counts.get(mod, 0) + 1

        mod_chapters = chapter_groups_by_module.setdefault(mod, [])
        existing = next((c for c in mod_chapters if c["name"] == ch_group), None)
        if existing is None:
            mod_chapters.append({"name": ch_group, "count": 1})
        else:
            existing["count"] = int(existing["count"]) + 1

    active_modules = [
        {
            "name": name,
            "id": meta["id"],
            "order": meta["order"],
            "count": module_counts[name],
            "bg": meta["bg"],
            "fg": meta["fg"],
            "border": meta["border"],
            "desc": meta["desc"],
            "chapters": chapter_groups_by_module.get(name, []),
        }
        for name, meta in sorted(MODULES.items(), key=lambda kv: int(kv[1]["order"]))
        if name in module_counts
    ]

    catalog = {
        "site": {
            "title": "高中物理互动课件库",
            "subtitle": "鲁科版（2019） · 单文件 HTML 在线直连演示与离线下载",
            "edition": "鲁科版（2019 版，廖伯琴主编）",
            "author": AUTHOR_NAME,
            "github_user": AUTHOR_GITHUB_USER,
            "github_url": AUTHOR_GITHUB_URL,
            "copyright": COPYRIGHT_NOTE,
            "total": len(items),
        },
        "modules": active_modules,
        "items": items,
    }
    CATALOG_PATH.write_text(
        json.dumps(catalog, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    return catalog


def render_module_pills(modules: list[dict[str, object]], total: int) -> str:
    """Render module filter capsule buttons."""
    parts = [
        f'<button type="button" class="filter-pill is-active" data-module="ALL" aria-pressed="true">'
        f'<span>全部</span><span class="pill-count">{total}</span></button>'
    ]
    for mod in modules:
        name = html.escape(str(mod["name"]))
        count = int(mod["count"])
        parts.append(
            f'<button type="button" class="filter-pill" data-module="{name}" aria-pressed="false">'
            f'<span>{name}</span><span class="pill-count">{count}</span></button>'
        )
    return "\n            ".join(parts)


def render_chapter_pills(modules: list[dict[str, object]], total: int) -> str:
    """Render initial chapter filter capsule buttons across all active modules."""
    parts = [
        f'<button type="button" class="chapter-pill is-active" data-chapter="ALL" aria-pressed="true">'
        f'<span>全部章节</span><span class="chapter-count">{total}</span></button>'
    ]
    for mod in modules:
        for ch in list(mod.get("chapters", [])):
            ch_name = html.escape(str(ch["name"]))
            ch_count = int(ch["count"])
            parts.append(
                f'<button type="button" class="chapter-pill" data-chapter="{ch_name}" aria-pressed="false">'
                f'<span>{ch_name}</span><span class="chapter-count">{ch_count}</span></button>'
            )
    return "\n          ".join(parts)


def render_cards(items: list[dict[str, object]]) -> str:
    """Render initial SSR card markup so page works cleanly even without JS."""
    cards: list[str] = []
    for item in items:
        mod_name = str(item["module"])
        mod_id = str(item["module_id"])
        ch_group = str(item["chapter_group"])
        theme = str(item["theme"])
        title = html.escape(str(item["title"]))
        chapter = html.escape(str(item["chapter"]))
        summary = html.escape(str(item["summary"]))
        filename = html.escape(str(item["filename"]))
        href = html.escape(str(item["href"]))
        size_kb = f'{float(item["size_kb"]):.1f} KB'
        icon_svg = SVG_ICONS.get(str(item["icon"]), SVG_ICONS["lab"])
        tags_html = "".join(
            f'<span class="tag-chip">{html.escape(str(tag))}</span>'
            for tag in list(item["tags"])[:3]
        )
        cards.append(
            f"""      <article class="course-card glass-surface theme-{html.escape(theme)}" data-module="{html.escape(mod_name)}" data-chapter="{html.escape(ch_group)}" data-filename="{filename}">
        <span class="card-accent" aria-hidden="true"></span>
        <div class="card-head">
          <div class="card-meta">
            <span class="module-badge badge-{html.escape(mod_id)}">{html.escape(mod_name)}</span>
            <span class="size-badge">{size_kb}</span>
          </div>
          <span class="icon-box" aria-hidden="true">
            {icon_svg}
          </span>
        </div>
        <div class="card-body">
          <p class="card-chapter">{chapter}</p>
          <h2 class="card-title">{title}</h2>
          <p class="card-summary">{summary}</p>
          <div class="tag-row">{tags_html}</div>
        </div>
        <div class="card-actions">
          <a class="btn btn-primary" href="{href}" target="_blank" rel="noopener">
            <svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polygon points="6 4 20 12 6 20 6 4"/></svg>
            <span>在线演示</span>
          </a>
          <a class="btn btn-secondary" href="{href}" download="{filename}">
            <svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3v12"/><path d="M7 11l5 5 5-5"/><path d="M4 20h16"/></svg>
            <span>下载离线版</span>
          </a>
        </div>
      </article>"""
        )
    return "\n".join(cards)


def build_index_html(catalog: dict[str, object]) -> None:
    """Generate polished glassmorphism index.html with embedded catalog JSON."""
    items: list[dict[str, object]] = list(catalog["items"])  # type: ignore[arg-type]
    modules: list[dict[str, object]] = list(catalog["modules"])  # type: ignore[arg-type]
    total = len(items)

    safe_json = json.dumps(catalog, ensure_ascii=False).replace("</", "<\\/")
    module_pills_html = render_module_pills(modules, total)
    chapter_pills_html = render_chapter_pills(modules, total)
    cards_html = render_cards(items)

    html_doc = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>高中物理互动课件库 · 鲁科版（2019）</title>
  <link rel="icon" type="image/png" href="./favicon.png">
  <link rel="icon" type="image/x-icon" href="./favicon.ico">
  <style>
    :root {{
      --font-sans: "Microsoft YaHei", "Noto Sans SC", "SimHei", sans-serif;
      --font-mono: "Consolas", "Cambria Math", monospace;
      --text-main: #0f172a;
      --text-secondary: #334155;
      --text-muted: #475569;
      --glass-bg: rgba(255, 255, 255, 0.68);
      --glass-bg-strong: rgba(255, 255, 255, 0.84);
      --glass-border: rgba(255, 255, 255, 0.88);
      --glass-border-hover: rgba(255, 255, 255, 0.98);
      --glass-shadow: 0 8px 32px rgba(31, 38, 135, 0.08), inset 0 1px 0 rgba(255, 255, 255, 0.96);
      --glass-shadow-hover: 0 18px 42px rgba(31, 38, 135, 0.14), inset 0 1px 0 rgba(255, 255, 255, 1);
      --primary-grad: linear-gradient(135deg, #4f46e5 0%, #0ea5e9 100%);
      --focus-ring: #4f46e5;
      --radius-lg: 20px;
      --radius-md: 18px;
      --radius-sm: 12px;
    }}

    *, *::before, *::after {{
      box-sizing: border-box;
    }}

    html, body {{
      margin: 0;
      padding: 0;
      min-height: 100%;
      overflow-x: clip;
    }}

    body {{
      font-family: var(--font-sans);
      color: var(--text-main);
      background-color: #eef2ff;
      background-image:
        radial-gradient(rgba(79, 70, 229, 0.085) 1px, transparent 1px),
        linear-gradient(135deg, #eef2ff 0%, #f5f3ff 35%, #ecfeff 70%, #f0fdf4 100%);
      background-size: 24px 24px, 100% 100%;
      background-attachment: fixed;
      line-height: 1.55;
      -webkit-font-smoothing: antialiased;
    }}

    .aurora-bg {{
      position: fixed;
      inset: 0;
      z-index: 0;
      overflow: hidden;
      pointer-events: none;
    }}

    .aurora-blob {{
      position: fixed;
      border-radius: 9999px;
      filter: blur(80px);
      pointer-events: none;
      opacity: 0.62;
    }}

    .blob-1 {{
      width: 520px;
      height: 520px;
      top: -150px;
      left: -60px;
      background: radial-gradient(circle, rgba(99, 102, 241, 0.45) 0%, rgba(168, 85, 247, 0.16) 48%, rgba(99, 102, 241, 0) 72%);
    }}

    .blob-2 {{
      width: 540px;
      height: 540px;
      top: 14%;
      right: -110px;
      background: radial-gradient(circle, rgba(14, 165, 233, 0.40) 0%, rgba(56, 189, 248, 0.14) 50%, rgba(14, 165, 233, 0) 74%);
    }}

    .blob-3 {{
      width: 480px;
      height: 480px;
      bottom: -110px;
      left: 24%;
      background: radial-gradient(circle, rgba(16, 185, 129, 0.34) 0%, rgba(139, 92, 246, 0.14) 52%, rgba(16, 185, 129, 0) 74%);
    }}

    .page-shell {{
      position: relative;
      z-index: 1;
      max-width: 1280px;
      margin: 0 auto;
      padding: 24px 24px 36px;
    }}

    .glass-surface {{
      background: var(--glass-bg);
      backdrop-filter: blur(18px) saturate(175%);
      -webkit-backdrop-filter: blur(18px) saturate(175%);
      border: 1px solid var(--glass-border);
      box-shadow: var(--glass-shadow);
    }}

    .hero-panel {{
      border-radius: var(--radius-lg);
      padding: 20px 24px;
      margin-bottom: 22px;
    }}

    .hero-top {{
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 14px;
      margin-bottom: 16px;
    }}

    .hero-brand {{
      display: flex;
      align-items: center;
      gap: 14px;
      min-width: 0;
      flex: 1 1 320px;
    }}

    .brand-emblem {{
      width: 44px;
      height: 44px;
      border-radius: 13px;
      background: var(--primary-grad);
      color: #ffffff;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      flex-shrink: 0;
      box-shadow: 0 6px 18px rgba(79, 70, 229, 0.28), inset 0 1px 0 rgba(255, 255, 255, 0.42);
    }}

    .hero-title-wrap {{
      min-width: 0;
    }}

    h1 {{
      margin: 0;
      font-size: clamp(22px, 2.6vw, 29px);
      font-weight: 800;
      line-height: 1.2;
      letter-spacing: -0.015em;
      background: linear-gradient(135deg, #1e1b4b 0%, #4338ca 52%, #0284c7 100%);
      -webkit-background-clip: text;
      background-clip: text;
      color: transparent;
    }}

    .hero-subtitle {{
      margin: 4px 0 0;
      font-size: 13.5px;
      color: var(--text-secondary);
    }}

    .hero-meta-pills {{
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 8px;
      max-width: 100%;
      min-width: 0;
    }}

    .author-pill {{
      display: inline-flex;
      align-items: center;
      gap: 6px;
      padding: 8px 13px;
      border-radius: 9999px;
      background: rgba(238, 242, 255, 0.86);
      border: 1px solid rgba(199, 210, 254, 0.95);
      box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.92);
      font-size: 13px;
      font-weight: 700;
      color: #3730a3;
      text-decoration: none;
      white-space: nowrap;
      flex-shrink: 0;
      transition: background-color 0.18s ease, border-color 0.18s ease, color 0.18s ease, transform 0.18s ease;
    }}

    .author-pill:hover {{
      background: rgba(224, 231, 255, 0.98);
      border-color: #818cf8;
      color: #312e81;
      transform: translateY(-1px);
    }}

    .stats-pill {{
      display: inline-flex;
      align-items: center;
      gap: 7px;
      padding: 8px 14px;
      border-radius: 9999px;
      background: rgba(255, 255, 255, 0.84);
      border: 1px solid rgba(226, 232, 240, 0.95);
      box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.95);
      font-size: 13px;
      font-weight: 600;
      color: #1e293b;
      white-space: nowrap;
      flex-shrink: 0;
    }}

    .stats-dot {{
      width: 8px;
      height: 8px;
      border-radius: 9999px;
      background: #10b981;
      box-shadow: 0 0 0 3px rgba(16, 185, 129, 0.18);
      flex-shrink: 0;
    }}

    .stats-num {{
      font-family: var(--font-mono);
      font-weight: 700;
      color: #4338ca;
    }}

    .toolbar {{
      display: flex;
      flex-direction: column;
      gap: 12px;
    }}

    .toolbar-primary {{
      display: flex;
      flex-direction: column;
      gap: 12px;
    }}

    @media (min-width: 860px) {{
      .toolbar-primary {{
        flex-direction: row;
        align-items: center;
        justify-content: space-between;
        gap: 14px;
      }}
    }}

    .search-box {{
      position: relative;
      flex: 1 1 auto;
      min-width: 0;
    }}

    .search-icon {{
      position: absolute;
      left: 14px;
      top: 50%;
      transform: translateY(-50%);
      color: #64748b;
      pointer-events: none;
      display: flex;
    }}

    .search-input {{
      width: 100%;
      height: 42px;
      padding: 0 42px 0 40px;
      border-radius: var(--radius-sm);
      border: 1px solid rgba(203, 213, 225, 0.88);
      background: rgba(255, 255, 255, 0.86);
      color: var(--text-main);
      font-family: var(--font-sans);
      font-size: 14px;
      transition: border-color 0.2s ease, box-shadow 0.2s ease, background-color 0.2s ease;
    }}

    .search-input::placeholder {{
      color: #64748b;
    }}

    .search-input:focus-visible {{
      outline: none;
      border-color: #4f46e5;
      background: #ffffff;
      box-shadow: 0 0 0 3px rgba(79, 70, 229, 0.16);
    }}

    .kbd-hint {{
      position: absolute;
      right: 11px;
      top: 50%;
      transform: translateY(-50%);
      font-family: var(--font-mono);
      font-size: 12px;
      font-weight: 700;
      color: #64748b;
      background: rgba(241, 245, 249, 0.92);
      border: 1px solid rgba(203, 213, 225, 0.95);
      border-radius: 6px;
      padding: 1px 7px;
      pointer-events: none;
      user-select: none;
    }}

    .kbd-hint[hidden] {{
      display: none;
    }}

    @media (max-width: 859px) {{
      .kbd-hint {{
        display: none;
      }}
    }}

    .clear-btn {{
      position: absolute;
      right: 8px;
      top: 50%;
      transform: translateY(-50%);
      width: 28px;
      height: 28px;
      border: none;
      border-radius: 8px;
      background: rgba(226, 232, 240, 0.78);
      color: #334155;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      cursor: pointer;
      transition: background-color 0.18s ease, color 0.18s ease;
    }}

    .clear-btn[hidden] {{
      display: none;
    }}

    .clear-btn:hover {{
      background: rgba(203, 213, 225, 0.96);
      color: #0f172a;
    }}

    .clear-btn:focus-visible,
    .author-pill:focus-visible,
    .footer-link:focus-visible,
    .filter-pill:focus-visible,
    .chapter-pill:focus-visible,
    .btn:focus-visible,
    .reset-btn:focus-visible {{
      outline: 2px solid var(--focus-ring);
      outline-offset: 2px;
    }}

    .filter-pills {{
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 8px;
      flex-shrink: 0;
    }}

    .filter-pill {{
      display: inline-flex;
      align-items: center;
      gap: 6px;
      height: 36px;
      padding: 0 13px;
      border-radius: 9999px;
      border: 1px solid rgba(203, 213, 225, 0.85);
      background: rgba(255, 255, 255, 0.74);
      color: #334155;
      font-family: var(--font-sans);
      font-size: 13px;
      font-weight: 600;
      cursor: pointer;
      transition: transform 0.18s ease, background-color 0.18s ease, border-color 0.18s ease, color 0.18s ease;
    }}

    .filter-pill:hover {{
      background: rgba(255, 255, 255, 0.96);
      border-color: rgba(148, 163, 184, 0.9);
      color: #0f172a;
    }}

    .filter-pill.is-active {{
      background: var(--primary-grad);
      border-color: transparent;
      color: #ffffff;
      box-shadow: 0 4px 14px rgba(79, 70, 229, 0.25);
    }}

    .pill-count {{
      font-family: var(--font-mono);
      font-size: 12px;
      padding: 1px 6px;
      border-radius: 9999px;
      background: rgba(15, 23, 42, 0.08);
      color: inherit;
    }}

    .filter-pill.is-active .pill-count {{
      background: rgba(255, 255, 255, 0.22);
    }}

    .chapter-bar {{
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 8px;
      padding-top: 10px;
      border-top: 1px solid rgba(148, 163, 184, 0.22);
    }}

    .chapter-label {{
      font-size: 12px;
      font-weight: 700;
      color: var(--text-muted);
      margin-right: 2px;
      white-space: nowrap;
    }}

    .chapter-pills {{
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 6px;
      min-width: 0;
    }}

    .chapter-pill {{
      display: inline-flex;
      align-items: center;
      gap: 5px;
      height: 30px;
      padding: 0 11px;
      border-radius: 9999px;
      border: 1px solid rgba(203, 213, 225, 0.8);
      background: rgba(255, 255, 255, 0.62);
      color: #334155;
      font-family: var(--font-sans);
      font-size: 12.5px;
      font-weight: 600;
      cursor: pointer;
      white-space: nowrap;
      transition: background-color 0.16s ease, border-color 0.16s ease, color 0.16s ease;
    }}

    .chapter-pill:hover {{
      background: rgba(255, 255, 255, 0.94);
      border-color: rgba(129, 140, 248, 0.7);
      color: #312e81;
    }}

    .chapter-pill.is-active {{
      background: #e0e7ff;
      border-color: #818cf8;
      color: #3730a3;
    }}

    .chapter-count {{
      font-family: var(--font-mono);
      font-size: 11px;
      color: inherit;
      opacity: 0.78;
    }}

    .card-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(min(320px, 100%), 1fr));
      gap: 20px;
      align-items: stretch;
    }}

    .course-card {{
      position: relative;
      overflow: hidden;
      border-radius: var(--radius-md);
      padding: 21px 20px 18px;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      gap: 14px;
      min-width: 0;
      transition: transform 0.22s ease, border-color 0.22s ease, box-shadow 0.22s ease, background-color 0.22s ease;
    }}

    .course-card:hover {{
      transform: translateY(-4px);
      background: var(--glass-bg-strong);
      border-color: var(--glass-border-hover);
      box-shadow: var(--glass-shadow-hover);
    }}

    .course-card[hidden] {{
      display: none;
    }}

    .card-accent {{
      position: absolute;
      top: 0;
      left: 0;
      right: 0;
      height: 3px;
      opacity: 0.9;
    }}

    .theme-kinematics .card-accent {{
      background: linear-gradient(90deg, #0284c7, #38bdf8);
    }}
    .theme-kinematics .icon-box {{
      background: rgba(224, 242, 254, 0.92);
      color: #0369a1;
      border: 1px solid #bae6fd;
    }}

    .theme-mechanics .card-accent {{
      background: linear-gradient(90deg, #4f46e5, #818cf8);
    }}
    .theme-mechanics .icon-box {{
      background: rgba(238, 242, 255, 0.92);
      color: #4338ca;
      border: 1px solid #c7d2fe;
    }}

    .theme-experiment .card-accent {{
      background: linear-gradient(90deg, #059669, #34d399);
    }}
    .theme-experiment .icon-box {{
      background: rgba(209, 250, 229, 0.92);
      color: #047857;
      border: 1px solid #a7f3d0;
    }}

    .theme-dynamics .card-accent {{
      background: linear-gradient(90deg, #d97706, #fbbf24);
    }}
    .theme-dynamics .icon-box {{
      background: rgba(254, 243, 199, 0.92);
      color: #b45309;
      border: 1px solid #fde68a;
    }}

    .card-head {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
    }}

    .card-meta {{
      display: flex;
      align-items: center;
      flex-wrap: wrap;
      gap: 8px;
      min-width: 0;
    }}

    .module-badge {{
      display: inline-flex;
      align-items: center;
      padding: 4px 10px;
      border-radius: 9999px;
      font-size: 12px;
      font-weight: 700;
      line-height: 1.2;
      white-space: nowrap;
    }}

    .badge-bx1 {{ background: #eef2ff; color: #4338ca; border: 1px solid #c7d2fe; }}
    .badge-bx2 {{ background: #e0f2fe; color: #0369a1; border: 1px solid #bae6fd; }}
    .badge-bx3 {{ background: #f3e8ff; color: #7e22ce; border: 1px solid #e9d5ff; }}
    .badge-xbx {{ background: #d1fae5; color: #047857; border: 1px solid #a7f3d0; }}
    .badge-general {{ background: #fef3c7; color: #b45309; border: 1px solid #fde68a; }}

    .size-badge {{
      font-family: var(--font-mono);
      font-size: 12px;
      font-weight: 600;
      color: var(--text-muted);
      background: rgba(241, 245, 249, 0.88);
      border: 1px solid rgba(226, 232, 240, 0.9);
      padding: 3px 8px;
      border-radius: 8px;
      white-space: nowrap;
    }}

    .icon-box {{
      width: 40px;
      height: 40px;
      border-radius: 12px;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      flex-shrink: 0;
      box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.8);
    }}

    .card-body {{
      display: flex;
      flex-direction: column;
      gap: 7px;
      flex: 1;
      min-width: 0;
    }}

    .card-chapter {{
      margin: 0;
      font-size: 12px;
      font-weight: 600;
      color: var(--text-muted);
      line-height: 1.4;
      overflow-wrap: anywhere;
    }}

    .card-title {{
      margin: 0;
      font-size: 18px;
      font-weight: 700;
      line-height: 1.35;
      color: #0f172a;
      overflow-wrap: anywhere;
    }}

    .card-summary {{
      margin: 0;
      font-size: 13px;
      line-height: 1.5;
      color: var(--text-secondary);
      overflow-wrap: anywhere;
    }}

    .tag-row {{
      display: flex;
      flex-wrap: wrap;
      gap: 6px;
      margin-top: 4px;
    }}

    .tag-chip {{
      font-size: 12px;
      color: #334155;
      background: rgba(255, 255, 255, 0.78);
      border: 1px solid rgba(203, 213, 225, 0.78);
      padding: 3px 9px;
      border-radius: 8px;
      line-height: 1.35;
    }}

    .card-actions {{
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 10px;
      padding-top: 12px;
      border-top: 1px solid rgba(148, 163, 184, 0.18);
    }}

    .btn {{
      height: 40px;
      padding: 0 12px;
      border-radius: var(--radius-sm);
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 6px;
      font-family: var(--font-sans);
      font-size: 13px;
      font-weight: 600;
      text-decoration: none;
      white-space: nowrap;
      cursor: pointer;
      min-width: 0;
      transition: transform 0.16s ease, box-shadow 0.18s ease, background-color 0.18s ease, filter 0.18s ease;
    }}

    .btn-primary {{
      background: var(--primary-grad);
      color: #ffffff;
      border: 1px solid transparent;
      box-shadow: 0 4px 12px rgba(79, 70, 229, 0.24), inset 0 1px 0 rgba(255, 255, 255, 0.28);
    }}

    .btn-primary:hover {{
      filter: brightness(1.07);
      box-shadow: 0 6px 18px rgba(14, 165, 233, 0.30), inset 0 1px 0 rgba(255, 255, 255, 0.35);
    }}

    .btn-secondary {{
      background: rgba(255, 255, 255, 0.88);
      color: #1e293b;
      border: 1px solid rgba(203, 213, 225, 0.92);
    }}

    .btn-secondary:hover {{
      background: #ffffff;
      border-color: #94a3b8;
      color: #0f172a;
    }}

    .empty-state {{
      border-radius: var(--radius-lg);
      padding: 48px 24px;
      text-align: center;
      margin-top: 8px;
    }}

    .empty-state[hidden] {{
      display: none;
    }}

    .empty-icon {{
      width: 52px;
      height: 52px;
      margin: 0 auto 14px;
      border-radius: 16px;
      background: rgba(238, 242, 255, 0.9);
      color: #4338ca;
      display: flex;
      align-items: center;
      justify-content: center;
    }}

    .empty-title {{
      margin: 0 0 6px;
      font-size: 18px;
      font-weight: 700;
      color: #0f172a;
    }}

    .empty-desc {{
      margin: 0 0 18px;
      font-size: 14px;
      color: var(--text-muted);
    }}

    .reset-btn {{
      height: 40px;
      padding: 0 20px;
      border-radius: var(--radius-sm);
      border: none;
      background: var(--primary-grad);
      color: #ffffff;
      font-family: var(--font-sans);
      font-size: 14px;
      font-weight: 600;
      cursor: pointer;
      box-shadow: 0 4px 12px rgba(79, 70, 229, 0.22);
    }}

    .reset-btn:hover {{
      filter: brightness(1.06);
    }}

    .site-footer {{
      margin-top: 26px;
      padding: 15px 20px;
      border-radius: 16px;
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 6px;
      text-align: center;
    }}

    .footer-primary {{
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: center;
      gap: 6px 10px;
      font-size: 13.5px;
      font-weight: 600;
      color: var(--text-secondary);
    }}

    .footer-sep {{
      color: #94a3b8;
    }}

    .footer-link {{
      display: inline-flex;
      align-items: center;
      gap: 5px;
      padding: 3px 10px;
      border-radius: 9999px;
      background: rgba(238, 242, 255, 0.78);
      border: 1px solid rgba(199, 210, 254, 0.9);
      color: #4338ca;
      font-size: 13px;
      font-weight: 600;
      text-decoration: none;
      transition: background-color 0.18s ease, border-color 0.18s ease, color 0.18s ease;
    }}

    .footer-link:hover {{
      background: #e0e7ff;
      border-color: #818cf8;
      color: #312e81;
    }}

    .footer-note {{
      margin: 0;
      font-size: 12.5px;
      color: var(--text-muted);
    }}

    @media (max-width: 640px) {{
      .page-shell {{
        padding: 14px 14px 26px;
      }}

      .hero-panel {{
        padding: 16px;
        border-radius: 16px;
      }}

      .brand-emblem {{
        width: 38px;
        height: 38px;
        border-radius: 11px;
      }}

      .author-pill,
      .stats-pill {{
        padding: 6px 10px;
        font-size: 12.5px;
      }}

      .footer-primary {{
        font-size: 12.5px;
      }}

      .footer-sep {{
        display: none;
      }}

      .course-card {{
        padding: 18px 16px 16px;
        border-radius: 16px;
      }}

      .card-actions {{
        gap: 8px;
      }}

      .btn {{
        font-size: 13px;
        padding: 0 8px;
      }}
    }}

    @media (prefers-reduced-motion: reduce) {{
      .course-card,
      .btn,
      .author-pill,
      .footer-link,
      .filter-pill,
      .chapter-pill,
      .search-input,
      .clear-btn {{
        transition: none;
      }}

      .course-card:hover,
      .author-pill:hover {{
        transform: none;
      }}
    }}
  </style>
</head>
<body>
  <div class="aurora-bg" aria-hidden="true">
    <div class="aurora-blob blob-1"></div>
    <div class="aurora-blob blob-2"></div>
    <div class="aurora-blob blob-3"></div>
  </div>

  <div class="page-shell">
    <header class="hero-panel glass-surface">
      <div class="hero-top">
        <div class="hero-brand">
          <div class="brand-emblem" aria-hidden="true">
            <svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
              <circle cx="12" cy="12" r="2.2" fill="currentColor" stroke="none"/>
              <ellipse cx="12" cy="12" rx="10" ry="4.2" transform="rotate(32 12 12)"/>
              <ellipse cx="12" cy="12" rx="10" ry="4.2" transform="rotate(-32 12 12)"/>
            </svg>
          </div>
          <div class="hero-title-wrap">
            <h1>高中物理互动课件库</h1>
            <p class="hero-subtitle">鲁科版（2019） · 单文件 HTML 在线直连演示与离线下载</p>
          </div>
        </div>
        <div class="hero-meta-pills">
          <a class="author-pill" href="{html.escape(AUTHOR_GITHUB_URL)}" target="_blank" rel="noopener noreferrer" aria-label="查看作者 {html.escape(AUTHOR_NAME)} 的 GitHub 主页">
            <svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
              <path d="M12 19l7-7 3 3-7 7-3-3z"/>
              <path d="M18 13l-1.5-7.5L2 2l3.5 14.5L13 18l5-5z"/>
              <path d="M2 2l7.586 7.586"/>
              <circle cx="11" cy="11" r="2"/>
            </svg>
            <span>原创 · {html.escape(AUTHOR_NAME)}</span>
            <svg viewBox="0 0 24 24" width="13" height="13" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
              <path d="M7 17L17 7"/><path d="M8 7h9v9"/>
            </svg>
          </a>
          <div class="stats-pill" id="stats-pill" aria-live="polite">
            <span class="stats-dot" aria-hidden="true"></span>
            <span>显示</span>
            <span class="stats-num" id="visible-count">{total}</span>
            <span>/ 共</span>
            <span class="stats-num" id="total-count">{total}</span>
            <span>个课件</span>
          </div>
        </div>
      </div>

      <div class="toolbar">
        <div class="toolbar-primary">
          <div class="search-box">
            <span class="search-icon" aria-hidden="true">
              <svg viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                <circle cx="11" cy="11" r="7"/>
                <path d="M20 20l-3.5-3.5"/>
              </svg>
            </span>
            <input
              id="search-input"
              class="search-input"
              type="search"
              placeholder="搜索标题、章节或知识点…"
              aria-label="搜索课件标题、章节或知识点"
              autocomplete="off"
            >
            <span class="kbd-hint" id="kbd-hint" aria-hidden="true">/</span>
            <button id="clear-search" class="clear-btn" type="button" aria-label="清空搜索关键词" hidden>
              <svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true">
                <path d="M6 6l12 12"/><path d="M18 6L6 18"/>
              </svg>
            </button>
          </div>

          <nav class="filter-pills" id="filter-pills" aria-label="按鲁科版教材模块筛选">
            {module_pills_html}
          </nav>
        </div>

        <div class="chapter-bar" id="chapter-bar">
          <span class="chapter-label">按章筛选：</span>
          <nav class="chapter-pills" id="chapter-pills" aria-label="按章节筛选">
          {chapter_pills_html}
          </nav>
        </div>
      </div>
    </header>

    <main>
      <section class="card-grid" id="card-grid" aria-label="物理互动课件列表">
{cards_html}
      </section>

      <section class="empty-state glass-surface" id="empty-state" hidden aria-live="polite">
        <div class="empty-icon" aria-hidden="true">
          <svg viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <circle cx="11" cy="11" r="7"/>
            <path d="M20 20l-3.5-3.5"/>
            <path d="M8.5 11h5"/>
          </svg>
        </div>
        <h2 class="empty-title">未找到匹配的互动课件</h2>
        <p class="empty-desc">当前筛选条件或关键词没有命中课件，可尝试更换关键词或重置筛选。</p>
        <button type="button" class="reset-btn" id="reset-filters">重置筛选</button>
      </section>
    </main>

    <footer class="site-footer glass-surface">
      <div class="footer-primary">
        <span>{html.escape(COPYRIGHT_NOTE)}</span>
        <span class="footer-sep" aria-hidden="true">·</span>
        <a class="footer-link" href="{html.escape(AUTHOR_GITHUB_URL)}" target="_blank" rel="noopener noreferrer">
          <svg viewBox="0 0 24 24" width="15" height="15" fill="currentColor" aria-hidden="true">
            <path d="M12 2C6.477 2 2 6.484 2 12.017c0 4.425 2.865 8.18 6.839 9.504.5.092.682-.217.682-.483 0-.237-.008-.868-.013-1.703-2.782.605-3.369-1.343-3.369-1.343-.454-1.158-1.11-1.466-1.11-1.466-.908-.62.069-.608.069-.608 1.003.07 1.53 1.032 1.53 1.032.892 1.53 2.341 1.088 2.91.832.092-.647.35-1.088.636-1.338-2.22-.253-4.555-1.113-4.555-4.951 0-1.093.39-1.988 1.029-2.688-.103-.253-.446-1.272.098-2.65 0 0 .84-.27 2.75 1.026A9.564 9.564 0 0 1 12 6.844a9.59 9.59 0 0 1 2.504.337c1.909-1.296 2.747-1.027 2.747-1.027.546 1.379.202 2.398.1 2.651.64.7 1.028 1.595 1.028 2.688 0 3.848-2.339 4.695-4.566 4.943.359.309.678.92.678 1.855 0 1.338-.012 2.419-.012 2.747 0 .268.18.58.688.482A10.02 10.02 0 0 0 22 12.017C22 6.484 17.522 2 12 2z"/>
          </svg>
          <span>GitHub @{html.escape(AUTHOR_GITHUB_USER)}</span>
        </a>
      </div>
      <p class="footer-note">离线说明：所有课件均为零外链单文件 HTML，支持下载后离线双击运行，或直接在本地通过浏览器打开本目录 index.html 使用。</p>
    </footer>
  </div>

  <script id="catalog-data" type="application/json">{safe_json}</script>
  <script>
    (function () {{
      "use strict";

      var dataEl = document.getElementById("catalog-data");
      if (!dataEl) return;

      var catalog;
      try {{
        catalog = JSON.parse(dataEl.textContent || "{{}}");
      }} catch (err) {{
        return;
      }}

      var items = Array.isArray(catalog.items) ? catalog.items : [];
      var modules = Array.isArray(catalog.modules) ? catalog.modules : [];
      var itemByFilename = Object.create(null);
      for (var i = 0; i < items.length; i += 1) {{
        itemByFilename[items[i].filename] = items[i];
      }}

      var searchInput = document.getElementById("search-input");
      var kbdHint = document.getElementById("kbd-hint");
      var clearBtn = document.getElementById("clear-search");
      var filterPillsEl = document.getElementById("filter-pills");
      var chapterBarEl = document.getElementById("chapter-bar");
      var chapterPillsEl = document.getElementById("chapter-pills");
      var cardGrid = document.getElementById("card-grid");
      var emptyState = document.getElementById("empty-state");
      var resetBtn = document.getElementById("reset-filters");
      var visibleCountEl = document.getElementById("visible-count");
      var totalCountEl = document.getElementById("total-count");

      var cards = cardGrid ? Array.prototype.slice.call(cardGrid.querySelectorAll(".course-card")) : [];
      var activeModule = "ALL";
      var activeChapter = "ALL";
      var searchQuery = "";

      if (totalCountEl) {{
        totalCountEl.textContent = String(items.length || cards.length);
      }}

      function getChaptersForModule(modName) {{
        var list = [];
        var totalInMod = 0;
        for (var m = 0; m < modules.length; m += 1) {{
          if (modName === "ALL" || modules[m].name === modName) {{
            totalInMod += Number(modules[m].count || 0);
            var chs = Array.isArray(modules[m].chapters) ? modules[m].chapters : [];
            for (var c = 0; c < chs.length; c += 1) {{
              list.push(chs[c]);
            }}
          }}
        }}
        return {{ total: totalInMod, chapters: list }};
      }}

      function rebuildChapterPills() {{
        if (!chapterPillsEl || !chapterBarEl) return;
        var info = getChaptersForModule(activeModule);
        if (info.chapters.length <= 1) {{
          chapterBarEl.hidden = true;
          activeChapter = "ALL";
          return;
        }}
        chapterBarEl.hidden = false;
        chapterPillsEl.textContent = "";

        function createChapterPill(label, count, value, isActive) {{
          var btn = document.createElement("button");
          btn.type = "button";
          btn.className = "chapter-pill" + (isActive ? " is-active" : "");
          btn.setAttribute("data-chapter", value);
          btn.setAttribute("aria-pressed", isActive ? "true" : "false");

          var textSpan = document.createElement("span");
          textSpan.textContent = label;
          var countSpan = document.createElement("span");
          countSpan.className = "chapter-count";
          countSpan.textContent = String(count);

          btn.appendChild(textSpan);
          btn.appendChild(countSpan);
          return btn;
        }}

        chapterPillsEl.appendChild(createChapterPill("全部章节", info.total, "ALL", activeChapter === "ALL"));
        for (var c = 0; c < info.chapters.length; c += 1) {{
          var ch = info.chapters[c];
          chapterPillsEl.appendChild(
            createChapterPill(ch.name, ch.count, ch.name, activeChapter === ch.name)
          );
        }}
      }}

      function syncModulePillsUI() {{
        if (!filterPillsEl) return;
        var allPills = filterPillsEl.querySelectorAll(".filter-pill");
        for (var k = 0; k < allPills.length; k += 1) {{
          var isCurrent = (allPills[k].getAttribute("data-module") || "ALL") === activeModule;
          allPills[k].classList.toggle("is-active", isCurrent);
          allPills[k].setAttribute("aria-pressed", isCurrent ? "true" : "false");
        }}
      }}

      function syncChapterPillsUI() {{
        if (!chapterPillsEl) return;
        var chPills = chapterPillsEl.querySelectorAll(".chapter-pill");
        for (var k = 0; k < chPills.length; k += 1) {{
          var isCurrent = (chPills[k].getAttribute("data-chapter") || "ALL") === activeChapter;
          chPills[k].classList.toggle("is-active", isCurrent);
          chPills[k].setAttribute("aria-pressed", isCurrent ? "true" : "false");
        }}
      }}

      function applyFilter() {{
        var q = searchQuery.trim().toLowerCase();
        var visibleCount = 0;

        for (var j = 0; j < cards.length; j += 1) {{
          var card = cards[j];
          var filename = card.getAttribute("data-filename") || "";
          var mod = card.getAttribute("data-module") || "";
          var ch = card.getAttribute("data-chapter") || "";
          var meta = itemByFilename[filename];
          var haystack = meta && meta.search_text ? meta.search_text : (card.textContent || "").toLowerCase();

          var matchModule = activeModule === "ALL" || mod === activeModule;
          var matchChapter = activeChapter === "ALL" || ch === activeChapter;
          var matchQuery = !q || haystack.indexOf(q) !== -1;
          var visible = matchModule && matchChapter && matchQuery;

          card.hidden = !visible;
          if (visible) visibleCount += 1;
        }}

        if (visibleCountEl) {{
          visibleCountEl.textContent = String(visibleCount);
        }}
        if (emptyState) {{
          emptyState.hidden = visibleCount !== 0;
        }}
        if (clearBtn) {{
          clearBtn.hidden = searchQuery.length === 0;
        }}
        if (kbdHint) {{
          kbdHint.hidden = searchQuery.length > 0;
        }}
      }}

      if (filterPillsEl) {{
        filterPillsEl.addEventListener("click", function (event) {{
          var target = event.target;
          var pill = target && target.closest ? target.closest(".filter-pill") : null;
          if (!pill) return;

          activeModule = pill.getAttribute("data-module") || "ALL";
          activeChapter = "ALL";
          syncModulePillsUI();
          rebuildChapterPills();
          applyFilter();
        }});
      }}

      if (chapterPillsEl) {{
        chapterPillsEl.addEventListener("click", function (event) {{
          var target = event.target;
          var pill = target && target.closest ? target.closest(".chapter-pill") : null;
          if (!pill) return;

          activeChapter = pill.getAttribute("data-chapter") || "ALL";
          syncChapterPillsUI();
          applyFilter();
        }});
      }}

      if (searchInput) {{
        searchInput.addEventListener("input", function () {{
          searchQuery = searchInput.value || "";
          applyFilter();
        }});
      }}

      if (clearBtn) {{
        clearBtn.addEventListener("click", function () {{
          searchQuery = "";
          if (searchInput) {{
            searchInput.value = "";
            searchInput.focus();
          }}
          applyFilter();
        }});
      }}

      if (resetBtn) {{
        resetBtn.addEventListener("click", function () {{
          activeModule = "ALL";
          activeChapter = "ALL";
          searchQuery = "";
          if (searchInput) searchInput.value = "";
          syncModulePillsUI();
          rebuildChapterPills();
          applyFilter();
        }});
      }}

      document.addEventListener("keydown", function (event) {{
        if (event.key === "/" && document.activeElement !== searchInput && !event.ctrlKey && !event.metaKey && !event.altKey) {{
          var tag = document.activeElement ? document.activeElement.tagName : "";
          if (tag !== "INPUT" && tag !== "TEXTAREA") {{
            event.preventDefault();
            if (searchInput) searchInput.focus();
          }}
        }} else if (event.key === "Escape" && document.activeElement === searchInput && searchQuery) {{
          searchQuery = "";
          searchInput.value = "";
          applyFilter();
        }}
      }});

      rebuildChapterPills();
      applyFilter();
    }})();
  </script>
</body>
</html>
"""
    INDEX_PATH.write_text(html_doc, encoding="utf-8", newline="\n")


def main() -> None:
    items = sync_demos()
    catalog = build_catalog(items)
    build_index_html(catalog)
    print(f"Built site with {len(items)} demos -> {SITE_DIR}")


if __name__ == "__main__":
    main()
