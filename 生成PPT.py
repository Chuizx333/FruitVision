"""
生成 FruitVision 项目汇报 PPT (.pptx)
"""
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
import os

OUTPUT_DIR = os.path.dirname(os.path.abspath(__file__))

# 配色方案
PRIMARY = RGBColor(0x2E, 0x7D, 0x32)      # 深绿
SECONDARY = RGBColor(0x4E, 0xCD, 0xC4)     # 青绿
ACCENT = RGBColor(0xFF, 0x6B, 0x6B)        # 红
DARK = RGBColor(0x22, 0x22, 0x22)          # 黑
GRAY = RGBColor(0x66, 0x66, 0x66)          # 灰
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
LIGHT_BG = RGBColor(0xF5, 0xF7, 0xFA)

def add_bg(slide, color):
    """设置幻灯片背景色"""
    background = slide.background
    fill = background.fill
    fill.solid()
    fill.fore_color.rgb = color

def add_title_slide(prs, title, subtitle=""):
    """添加带标题的幻灯片"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])  # 空白布局
    add_bg(slide, WHITE)

    # 顶部色条
    from pptx.util import Inches, Pt
    shape = slide.shapes.add_shape(
        1, Inches(0), Inches(0), Inches(13.333), Inches(0.08)  # 1 = 矩形
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = SECONDARY
    shape.line.fill.background()

    # 标题
    txBox = slide.shapes.add_textbox(Inches(0.8), Inches(0.6), Inches(11.5), Inches(1.2))
    tf = txBox.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = title
    p.font.size = Pt(36)
    p.font.bold = True
    p.font.color.rgb = DARK

    if subtitle:
        txBox2 = slide.shapes.add_textbox(Inches(0.8), Inches(1.8), Inches(11.5), Inches(0.8))
        tf2 = txBox2.text_frame
        p2 = tf2.paragraphs[0]
        p2.text = subtitle
        p2.font.size = Pt(18)
        p2.font.color.rgb = GRAY

    return slide

def add_bullet_slide(prs, title, bullets, note=""):
    """添加要点列表幻灯片"""
    slide = add_title_slide(prs, title, note)

    txBox = slide.shapes.add_textbox(Inches(1.0), Inches(2.6), Inches(11.0), Inches(4.5))
    tf = txBox.text_frame
    tf.word_wrap = True

    for i, bullet in enumerate(bullets):
        if i == 0:
            p = tf.paragraphs[0]
        else:
            p = tf.add_paragraph()
        p.text = bullet
        p.font.size = Pt(20)
        p.font.color.rgb = DARK
        p.space_after = Pt(12)
        p.level = 0
        # 添加圆点前缀
        p.text = f"● {bullet}"

    return slide

def add_image_slide(prs, title, content_items):
    """添加图文混排幻灯片"""
    slide = add_title_slide(prs, title)

    y = Inches(2.8)
    for item in content_items:
        txBox = slide.shapes.add_textbox(Inches(1.0), y, Inches(5.5), Inches(1.5))
        tf = txBox.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = item
        p.font.size = Pt(18)
        p.font.color.rgb = DARK
        y += Inches(1.4)

    return slide

def add_end_slide(prs):
    """添加结束页"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_bg(slide, WHITE)

    txBox = slide.shapes.add_textbox(Inches(1.5), Inches(2.5), Inches(10), Inches(2))
    tf = txBox.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "谢谢观看！"
    p.font.size = Pt(48)
    p.font.bold = True
    p.font.color.rgb = PRIMARY
    p.alignment = PP_ALIGN.CENTER

    p2 = tf.add_paragraph()
    p2.text = "🍎 FruitVision — 智能水果检测系统"
    p2.font.size = Pt(20)
    p2.font.color.rgb = GRAY
    p2.alignment = PP_ALIGN.CENTER
    p2.space_before = Pt(20)

    p3 = tf.add_paragraph()
    p3.text = "2024级机器学习大作业 · 2026年7月"
    p3.font.size = Pt(16)
    p3.font.color.rgb = GRAY
    p3.alignment = PP_ALIGN.CENTER
    p3.space_before = Pt(12)

def build_ppt():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    # ============ 第1页：封面 ============
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_bg(slide, WHITE)

    # 装饰性色块
    shape = slide.shapes.add_shape(1, Inches(0), Inches(0), Inches(13.333), Inches(0.15))
    shape.fill.solid(); shape.fill.fore_color.rgb = SECONDARY; shape.line.fill.background()

    shape2 = slide.shapes.add_shape(1, Inches(0), Inches(7.35), Inches(13.333), Inches(0.15))
    shape2.fill.solid(); shape2.fill.fore_color.rgb = PRIMARY; shape2.line.fill.background()

    txBox = slide.shapes.add_textbox(Inches(1.5), Inches(1.5), Inches(10.5), Inches(2.0))
    tf = txBox.text_frame; tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "🍎 FruitVision"
    p.font.size = Pt(52); p.font.bold = True; p.font.color.rgb = PRIMARY; p.alignment = PP_ALIGN.CENTER

    p2 = tf.add_paragraph()
    p2.text = "基于深度学习迁移学习的智能水果检测系统"; p2.font.size = Pt(24)
    p2.font.color.rgb = GRAY; p2.alignment = PP_ALIGN.CENTER; p2.space_before = Pt(12)

    txBox2 = slide.shapes.add_textbox(Inches(2), Inches(3.8), Inches(9.5), Inches(2.5))
    tf2 = txBox2.text_frame; tf2.word_wrap = True
    info_lines = [
        "15种常见水果 · 实时识别 · 87.5%准确率",
        "MobileNetV3迁移学习 · Grad-CAM可解释性",
        "独立桌面应用 · 双击即可运行",
    ]
    for i, line in enumerate(info_lines):
        p = tf2.paragraphs[0] if i == 0 else tf2.add_paragraph()
        p.text = line; p.font.size = Pt(18); p.font.color.rgb = GRAY; p.alignment = PP_ALIGN.CENTER
        p.space_after = Pt(8)

    txBox3 = slide.shapes.add_textbox(Inches(3), Inches(5.8), Inches(7.5), Inches(1))
    tf3 = txBox3.text_frame
    p = tf3.paragraphs[0]
    p.text = "2024级机器学习大作业  |  2026年7月"; p.font.size = Pt(16)
    p.font.color.rgb = GRAY; p.alignment = PP_ALIGN.CENTER

    # ============ 第2页：项目背景 ============
    add_bullet_slide(prs, "项目背景与目标", [
        "水果识别在农业自动化、无人零售、智能餐饮等领域具有广泛应用前景",
        "传统方法依赖人工特征提取，精度有限、泛化能力差",
        "深度学习为图像分类带来了突破性进展",
        "",
        "🎯 构建15种常见水果的高质量图像数据集",
        "🎯 基于迁移学习训练高精度分类模型（目标 >85%）",
        "🎯 实现Grad-CAM可解释性可视化",
        "🎯 开发交互式Web应用并打包为独立桌面程序",
    ], "📋 研究背景  ·  核心目标")

    # ============ 第3页：数据集 ============
    add_bullet_slide(prs, "数据集构建", [
        "15种水果：苹果 香蕉 蓝莓 樱桃 火龙果 葡萄 猕猴桃 柠檬 芒果 橙子 桃子 梨 菠萝 草莓 西瓜",
        "",
        "📦 多源数据采集策略：",
        "  · Kaggle Fruits-360 — 标准实验室拍摄 (~50-80张/类)",
        "  · Bing图片搜索 — 真实场景图片 (~30张/类)",
        "  · DuckDuckGo搜索 — 补充多样性 (~30张/类)",
        "  · 离线数据增强 — 翻转/旋转/亮度/对比度 (补充至≥40张/类)",
        "",
        "🔧 数据预处理：格式验证 → 完整性检查 → 尺寸过滤 → MD5去重 → 类别均衡",
        "📊 数据划分：70%训练 / 15%验证 / 15%测试 (固定随机种子42)",
    ], "📦 数据采集  ·  预处理  ·  增强")

    # ============ 第4页：技术方案 ============
    add_bullet_slide(prs, "技术方案总览", [
        "🏗️ 三层架构设计：",
        "",
        "📁 数据层：Kaggle + Bing + DuckDuckGo多源采集",
        "    → Pillow + OpenCV清洗验证 → 8种在线增强 + MixUp",
        "",
        "🧠 模型层：PyTorch + torchvision",
        "    → MobileNetV3 / ResNet50 / EfficientNet三种架构",
        "    → ImageNet预训练迁移学习 + 两阶段微调策略",
        "",
        "🖥️ 应用层：Gradio Web服务 → pywebview原生窗口",
        "    → PyInstaller单文件打包 → FruitVision.exe",
    ], "🏗️ 三层架构  ·  端到端方案")

    # ============ 第5页：迁移学习 ============
    add_bullet_slide(prs, "迁移学习策略", [
        "💡 核心思想：将ImageNet（1400万张图/1000类）预训练的知识迁移到小数据集",
        "",
        "📋 三步训练流程：",
        "  Step 1：加载ImageNet预训练权重（骨干网络已具备通用视觉特征）",
        "  Step 2：冻结骨干网络 → 仅训练分类头3个epoch (LR=1e-3)",
        "  Step 3：解冻全部参数 → 全局微调 (LR=5e-4 + ReduceLROnPlateau)",
        "",
        "✅ 优势：收敛快（40轮触发早停）+ 泛化好（87.5%测试准确率）",
        "✅ 仅需4.2M参数即可达到实用精度",
    ], "🧠 ImageNet预训练  ·  两阶段微调")

    # ============ 第6页：模型对比 ============
    add_bullet_slide(prs, "三种模型架构对比", [
        "┌──────────────────┬──────────┬──────────────────────────┐",
        "│  MobileNetV3      │  4.2M    │  轻量高效 · 本项目首选      │",
        "│  ResNet50         │  23.5M   │  经典残差 · 性能强劲        │",
        "│  EfficientNet-B3  │  10.7M   │  精度-速度最佳平衡          │",
        "└──────────────────┴──────────┴──────────────────────────┘",
        "",
        "🔑 MobileNetV3关键技术：",
        "  · 深度可分离卷积 — 大幅减少参数量和计算量",
        "  · SE注意力机制 — 自适应增强有用特征",
        "  · h-swish激活函数 — 硬件友好的高效非线性变换",
        "  · NAS架构搜索 — 自动优化网络结构",
    ], "🔬 模型选型  ·  轻量化设计")

    # ============ 第7页：训练技巧 ============
    add_bullet_slide(prs, "训练优化技术", [
        "🎯 数据增强 (8种)：RandomResizedCrop + 翻转 + 旋转 + 仿射 + 颜色抖动 + 高斯模糊 + 随机擦除 + MixUp",
        "",
        "🔀 MixUp样本混合：将两张图片按λ比例线性插值，强制模型学习软边界",
        "   x_mix = λ·x_i + (1-λ)·x_j    y_mix = λ·y_i + (1-λ)·y_j",
        "",
        "🏷️ Label Smoothing (ε=0.1)：将硬标签替换为软标签，防止模型过自信",
        "",
        "📈 两阶段训练：阶段1冻结backbone(LR=1e-3) → 阶段2全局微调(LR=5e-4)",
        "",
        "⏹️ 早停机制 (patience=15) + ReduceLROnPlateau自适应学习率调度",
    ], "⚙️ MixUp  ·  LabelSmooth  ·  两阶段训练  ·  早停")

    # ============ 第8页：训练结果 ============
    add_bullet_slide(prs, "训练结果与评估", [
        "📊 最终训练结果：",
        "  · 最佳验证准确率：89.83% (第39轮)",
        "  · 验证损失：0.9136 → 训练-验证曲线同步下降，无过拟合",
        "",
        "🧪 测试集评估（120张/15%数据）：",
        "  · 测试准确率：87.50%",
        "  · Macro Precision：0.8885    Macro Recall：0.8796",
        "  · Macro F1-Score：0.8745      Weighted F1：0.8757",
        "",
        "⭐ 最佳表现类别 (F1=1.0)：蓝莓、猕猴桃、菠萝",
        "⚠️ 待改进类别：柠檬(F1=0.71)、橙子(F1=0.73) — 外观相似易混淆",
    ], "📊 89.83%验证  ·  87.5%测试  ·  0.875 F1")

    # ============ 第9页：Grad-CAM ============
    add_bullet_slide(prs, "Grad-CAM 可解释性分析", [
        "🔍 Grad-CAM：让模型'开口说话'，展示它做决策时关注的图像区域",
        "",
        "📐 工作原理：",
        "  ① 计算目标类别得分对最后一层卷积特征的梯度",
        "  ② 全局平均池化梯度 → 各通道重要性权重",
        "  ③ 加权组合激活图 → ReLU过滤 → 上采样叠加原图",
        "",
        "✅ 实践发现：",
        "  · 模型主要关注水果主体区域（非背景），学到的特征是合理的",
        "  · 自动适配MobileNetV3/ResNet50/EfficientNet三种架构的目标层",
        "  · Hook机制在不修改模型代码的情况下捕获中间层激活和梯度",
    ], "🔍 模型可解释性  ·  热力图可视化")

    # ============ 第10页：Web应用 ============
    add_bullet_slide(prs, "Web交互应用开发", [
        "🌐 基于Gradio 4.x的三标签页交互界面：",
        "",
        "📷 Tab 1 — 图片检测",
        "  上传水果图片 → AI推理 → Top-3结果（可视化柱状图 + 置信度文本）",
        "",
        "🎥 Tab 2 — 实时摄像头检测",
        "  启动摄像头 → 实时捕获帧 → 逐帧预测 → 叠加显示水果名+置信度",
        "",
        "ℹ️ Tab 3 — 系统信息",
        "  展示模型架构、类别列表、技术栈、性能指标等完整信息",
        "",
        "🎨 现代扁平风格UI · 15种水果专属品牌色 · 中文全适配",
    ], "🌐 Gradio  ·  三标签页  ·  实时摄像头")

    # ============ 第11页：桌面应用 ============
    add_bullet_slide(prs, "桌面应用打包", [
        "📦 将Web应用打包为独立Windows桌面程序：",
        "",
        "🪟 技术方案：",
        "  · Gradio Web服务器 → 后台线程启动 (127.0.0.1:7862)",
        "  · pywebview 6.x → 创建原生窗口 (Edge WebView2引擎)",
        "  · PyInstaller 6.x → 单文件.exe打包 (含全部依赖)",
        "",
        "🎯 最终产出：FruitVision.exe (308MB)",
        "  ✅ 独立原生窗口 · 自定义图标 · 双击即运行",
        "  ✅ 无控制台黑窗 · 关闭前确认 · 无需安装Python",
        "  ✅ 包含PyTorch + Gradio + 模型权重 + 完整源码",
    ], "🪟 pywebview  ·  PyInstaller  ·  独立窗口")

    # ============ 第12页：项目亮点 ============
    add_bullet_slide(prs, "项目亮点总结", [
        "⭐ 完整闭环：从数据采集 → 模型训练 → 评估 → 可视化 → Web应用 → 桌面打包",
        "",
        "⭐ 多源数据：Kaggle标准数据集 + 搜索引擎爬虫 + 离线增强 = 高质量多样数据集",
        "",
        "⭐ 先进技术：MixUp + LabelSmooth + 两阶段训练 + ReduceLROnPlateau + 早停",
        "",
        "⭐ 可解释性：Grad-CAM热力图可视化，直观展示模型决策依据",
        "",
        "⭐ 工程化：中文全适配 · 自定义图标 · 独立桌面窗口 · 双击即用的.exe",
        "",
        "⭐ 代码规范：模块化设计 (model/train/evaluate/grad_cam/app/utils) · ~2246行",
    ], "🌟 项目价值  ·  技术特色")

    # ============ 第13页：工作量 ============
    add_bullet_slide(prs, "工作量统计", [
        "📝 代码产出：9+文件 · ~2246行Python代码 · 完整的模块化项目结构",
        "",
        "🗂️ 模块分布：",
        "  · 模型定义 76行  · 工具函数 232行  · 训练脚本 304行",
        "  · 评估模块 254行  · Grad-CAM 160行  · Web应用 427行",
        "  · 桌面启动 102行  · 数据采集 ~600行  · 打包配置 91行",
        "",
        "📦 数据产出：15种水果 · 每类40-120张 · 总计~1000张高质量图片",
        "",
        "📄 文档产出：工作报告 + 学习记录 + PPT演示 + 视频脚本（4份完整文档）",
    ], "📊 工作量  ·  产出统计")

    # ============ 第14页：总结展望 ============
    add_bullet_slide(prs, "总结与展望", [
        "✅ 项目成果：",
        "  成功构建端到端水果检测系统，87.5%测试准确率 + 完整桌面应用",
        "",
        "🚀 未来改进方向：",
        "  · 扩大数据集至每类200+张，进一步提升泛化能力",
        "  · 增加水果成熟度/品质分级功能",
        "  · GPU训练加速 + 模型量化（ONNX导出 + INT8）",
        "  · 移动端部署（TensorFlow Lite / Core ML）",
        "  · 云端服务化（Docker + REST API多用户并发）",
        "  · 目标检测升级（YOLO支持单图多水果检测）",
    ], "🔮 成果回顾  ·  未来方向")

    # ============ 第15页：结束页 ============
    add_end_slide(prs)

    # ============ 保存 ============
    output_path = os.path.join(OUTPUT_DIR, "FruitVision_汇报.pptx")
    prs.save(output_path)
    print(f"[DONE] PPT saved: {output_path}")

if __name__ == "__main__":
    build_ppt()
