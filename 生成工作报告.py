"""
生成 FruitVision 项目工作报告 (.docx)
"""
from docx import Document
from docx.shared import Inches, Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
import os
import datetime

OUTPUT_DIR = os.path.dirname(os.path.abspath(__file__))

def set_cell_shading(cell, color):
    """设置表格单元格底色"""
    from docx.oxml import OxmlElement
    shading = OxmlElement('w:shd')
    shading.set(qn('w:fill'), color)
    shading.set(qn('w:val'), 'clear')
    cell._tc.get_or_add_tcPr().append(shading)

def add_styled_table(doc, headers, rows, col_widths=None):
    """添加美观的表格"""
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = 'Light Grid Accent 1'
    table.alignment = WD_TABLE_ALIGNMENT.CENTER

    # 表头
    for i, h in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = h
        for p in cell.paragraphs:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for run in p.runs:
                run.bold = True
                run.font.size = Pt(10)

    # 数据行
    for r, row in enumerate(rows):
        for c, val in enumerate(row):
            cell = table.rows[r + 1].cells[c]
            cell.text = str(val)
            for p in cell.paragraphs:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                for run in p.runs:
                    run.font.size = Pt(10)

    doc.add_paragraph("")  # 表后空行
    return table

def build_report():
    doc = Document()

    # ==================== 封面 ====================
    for _ in range(6):
        doc.add_paragraph("")

    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title.add_run("FruitVision 智能水果检测系统")
    run.font.size = Pt(28)
    run.bold = True
    run.font.color.rgb = RGBColor(0x2E, 0x7D, 0x32)

    subtitle = doc.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = subtitle.add_run("基于深度学习迁移学习的15种水果实时识别系统")
    run.font.size = Pt(16)
    run.font.color.rgb = RGBColor(0x55, 0x55, 0x55)

    doc.add_paragraph("")
    info = doc.add_paragraph()
    info.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = info.add_run("项目工作报告\n\n2024级机器学习大作业\n2026年7月")
    run.font.size = Pt(13)
    run.font.color.rgb = RGBColor(0x66, 0x66, 0x66)

    doc.add_page_break()

    # ==================== 目录页 ====================
    doc.add_heading("目  录", level=1)
    toc = [
        "一、项目概述",
        "二、技术方案设计",
        "三、数据集构建",
        "四、模型训练与优化",
        "五、模型评估与分析",
        "六、Grad-CAM 可解释性分析",
        "七、Web 交互应用开发",
        "八、桌面应用打包与发布",
        "九、工作量统计",
        "十、遇到的问题与解决方案",
        "十一、项目总结与展望",
    ]
    for item in toc:
        p = doc.add_paragraph(item)
        p.paragraph_format.space_after = Pt(6)
        for run in p.runs:
            run.font.size = Pt(13)

    doc.add_page_break()

    # ==================== 一、项目概述 ====================
    doc.add_heading("一、项目概述", level=1)

    doc.add_heading("1.1 项目背景", level=2)
    doc.add_paragraph(
        "水果识别在农业自动化、无人零售、智能餐饮等领域具有广泛的应用前景。"
        "传统的水果识别方法依赖人工特征提取(如颜色直方图、纹理特征)，识别精度有限且泛化能力差。"
        "近年来，深度学习特别是卷积神经网络(CNN)在图像分类任务上取得了突破性进展，"
        "为水果自动识别提供了新的技术路径。"
    )

    doc.add_heading("1.2 项目目标", level=2)
    doc.add_paragraph("本项目旨在构建一个完整的智能水果检测系统 FruitVision，包含以下核心目标：")
    goals = [
        "构建包含 15 种常见水果的高质量图像数据集，每类不少于 40 张真实图片",
        "基于迁移学习方法，训练一个高精度的水果图像分类模型（目标准确率 > 85%）",
        "实现模型可解释性分析（Grad-CAM 可视化），直观展示模型决策依据",
        "开发交互式 Web 应用，支持图片上传检测和实时摄像头检测",
        "将 Web 应用打包为独立桌面应用，拥有原生窗口和自定义图标，用户双击即可运行",
    ]
    for g in goals:
        doc.add_paragraph(g, style='List Bullet')

    doc.add_heading("1.3 系统功能概览", level=2)
    doc.add_paragraph("FruitVision 系统由以下核心模块组成：")
    modules = [
        ("数据采集模块", "多源数据爬取（Bing/DuckDuckGo搜索引擎 + Kaggle Fruits-360），"
         "数据清洗、去重、格式验证、类别均衡"),
        ("模型训练模块", "支持 MobileNetV3 / ResNet50 / EfficientNet-B3 三种架构，"
         "迁移学习 + 两阶段训练（冻结→全局微调）+ MixUp + 早停 + 学习率调度"),
        ("模型评估模块", "混淆矩阵可视化、分类报告（Precision/Recall/F1-Score）、多模型对比"),
        ("可解释性模块", "Grad-CAM 热力图生成，展示模型关注的图像区域"),
        ("Web 应用模块", "基于 Gradio 的交互式 Web 界面，支持图片上传检测 + 实时摄像头检测 + Top-3 置信度"),
        ("桌面打包模块", "PyInstaller 单文件打包 + pywebview 原生窗口 + 自定义图标"),
    ]
    for name, desc in modules:
        p = doc.add_paragraph()
        run = p.add_run(f"■ {name}：")
        run.bold = True
        p.add_run(desc)

    doc.add_page_break()

    # ==================== 二、技术方案设计 ====================
    doc.add_heading("二、技术方案设计", level=1)

    doc.add_heading("2.1 整体技术架构", level=2)
    doc.add_paragraph(
        "系统采用经典的三层架构：数据层（数据采集与预处理）→ 模型层（训练与评估）→ 应用层（Web服务与桌面打包）。"
        "底层框架为 PyTorch 深度学习框架，Web 服务基于 Gradio，桌面窗口基于 pywebview + PyInstaller。"
    )

    add_styled_table(doc,
        ["层级", "技术栈", "说明"],
        [
            ["数据层", "Kaggle + Bing + DuckDuckGo\nPillow + OpenCV", "多源数据采集、清洗、验证、增强"],
            ["模型层", "PyTorch + torchvision\nMobileNetV3 / ResNet50 / EfficientNet", "迁移学习 + MixUp + 两阶段训练"],
            ["应用层", "Gradio 4.x + pywebview 6.x\nPyInstaller 6.x + matplotlib", "Web 交互 + 原生桌面窗口 + 可视化"],
        ]
    )

    doc.add_heading("2.2 迁移学习策略", level=2)
    doc.add_paragraph(
        "考虑到本项目数据集规模有限（每类40-120张），从零训练深度学习模型容易过拟合。"
        "因此采用迁移学习策略：使用 ImageNet 预训练的骨干网络，替换分类头后在小数据集上微调。"
    )
    doc.add_paragraph("迁移学习三步流程：")
    steps = [
        "Step 1: 加载 ImageNet 预训练权重（骨干网络已具备通用视觉特征提取能力）",
        "Step 2: 冻结骨干网络，仅训练分类头（3个epoch，LR=1e-3），快速适应水果特征",
        "Step 3: 解冻全部参数，全局微调（LR=5e-4，ReduceLROnPlateau调度），精细优化",
    ]
    for s in steps:
        doc.add_paragraph(s, style='List Number')

    doc.add_heading("2.3 三种模型架构对比", level=2)
    add_styled_table(doc,
        ["模型", "参数量", "特点", "适用场景"],
        [
            ["MobileNetV3-Large", "4.2M", "轻量高效，SE注意力机制，h-swish激活", "移动端/桌面部署（本项目首选）"],
            ["ResNet50", "23.5M", "经典残差网络，性能强劲，成熟稳定", "精度优先场景"],
            ["EfficientNet-B3", "10.7M", "复合缩放，精度-速度最佳平衡", "GPU服务器部署"],
        ]
    )

    doc.add_page_break()

    # ==================== 三、数据集构建 ====================
    doc.add_heading("三、数据集构建", level=1)

    doc.add_heading("3.1 目标水果类别", level=2)
    doc.add_paragraph("选择日常生活中最常见的 15 种水果作为分类目标：")
    fruits_str = "苹果(apple) / 香蕉(banana) / 蓝莓(blueberry) / 樱桃(cherry) / 火龙果(dragonfruit) / 葡萄(grape) / 猕猴桃(kiwi) / 柠檬(lemon) / 芒果(mango) / 橙子(orange) / 桃子(peach) / 梨(pear) / 菠萝(pineapple) / 草莓(strawberry) / 西瓜(watermelon)"
    doc.add_paragraph(fruits_str)

    doc.add_heading("3.2 数据采集策略", level=2)
    doc.add_paragraph("采用多源异构数据采集方案，确保数据多样性和真实性：")

    add_styled_table(doc,
        ["数据源", "采集方式", "每类数量", "特点"],
        [
            ["Kaggle Fruits-360", "kagglehub API 自动下载", "~50-80张", "标准实验室拍摄，背景统一"],
            ["Bing 图片搜索", "bing_image_downloader", "~30张", "真实场景图片，背景多样"],
            ["DuckDuckGo 搜索", "duckduckgo_search API", "~30张", "补充搜索引擎图片，增加多样性"],
            ["离线数据增强", "PIL 翻转/旋转/亮度/对比度", "补充至≥40张", "扩充不足类别，提升泛化能力"],
        ]
    )

    doc.add_heading("3.3 数据预处理流程", level=2)
    doc.add_paragraph("经过以下严格的数据清洗与预处理流程：")
    preproc = [
        "图片格式验证：仅保留 .jpg / .jpeg / .png 格式",
        "图片完整性检查：PIL Image.verify() 验证文件完整性",
        "最小尺寸过滤：剔除边长 < 64px 的过小图片",
        "色彩模式检查：确保图片为 RGB 或 RGBA 模式",
        "MD5 去重：基于文件内容哈希值去除重复图片",
        "类别均衡：下采样过多样本，确保各类别样本量均衡",
        "数据集划分：70% 训练集 / 15% 验证集 / 15% 测试集（固定随机种子42）",
    ]
    for step in preproc:
        doc.add_paragraph(step, style='List Bullet')

    doc.add_heading("3.4 数据增强 Pipeline", level=2)
    doc.add_paragraph("训练阶段的在线数据增强包含以下变换：")
    aug_list = [
        "RandomResizedCrop(224, scale=(0.5, 1.0)) — 随机裁剪缩放",
        "RandomHorizontalFlip(p=0.5) / RandomVerticalFlip(p=0.3) — 随机翻转",
        "RandomRotation(45°) — 随机旋转",
        "RandomAffine(translate=0.1, scale=(0.8, 1.2)) — 随机仿射变换",
        "ColorJitter(brightness=0.5, contrast=0.5, saturation=0.5, hue=0.2) — 颜色抖动",
        "GaussianBlur(kernel=3, sigma=(0.1, 2.0)) — 高斯模糊",
        "RandomErasing(p=0.3) — 随机擦除",
        "MixUp(alpha=0.2) — 样本混合增强",
    ]
    for a in aug_list:
        doc.add_paragraph(a, style='List Bullet')

    doc.add_page_break()

    # ==================== 四、模型训练 ====================
    doc.add_heading("四、模型训练与优化", level=1)

    doc.add_heading("4.1 训练配置", level=2)
    add_styled_table(doc,
        ["超参数", "值", "说明"],
        [
            ["图像尺寸", "224×224", "ImageNet 标准输入尺寸"],
            ["批次大小", "16", "适配 CPU 训练环境"],
            ["训练轮数", "80 (早停=15)", "早停机制防止过拟合"],
            ["优化器", "AdamW", "Adam + 解耦权重衰减"],
            ["初始学习率 (阶段1)", "1e-3", "仅训练分类头"],
            ["初始学习率 (阶段2)", "5e-4", "全局微调"],
            ["学习率调度", "ReduceLROnPlateau", "验证损失停滞时自动降LR"],
            ["权重衰减", "1e-2", "L2 正则化"],
            ["Label Smoothing", "0.1", "防止过置信"],
            ["梯度裁剪", "1.0", "防止梯度爆炸"],
            ["MixUp Alpha", "0.2", "样本混合强度"],
            ["随机种子", "42", "确保可复现"],
        ]
    )

    doc.add_heading("4.2 训练过程", level=2)
    doc.add_paragraph(
        "训练共进行 40 个 epoch（触发早停），最终在验证集上取得 89.83% 的准确率。"
        "训练过程中的关键观察："
    )
    observations = [
        "阶段1（冻结3轮）：分类头快速收敛，验证准确率从64.4%升至72.9%",
        "阶段2（解冻微调）：准确率稳步上升，在第13轮达到82.2%",
        "最佳验证准确率出现在第39轮：89.83%，验证损失降至0.9136",
        "训练曲线显示无明显的过拟合迹象，验证损失与训练损失同步下降",
    ]
    for o in observations:
        doc.add_paragraph(o, style='List Bullet')

    doc.add_heading("4.3 关键优化技术", level=2)

    doc.add_paragraph("■ MixUp 混合增强", style='List Bullet')
    doc.add_paragraph(
        "MixUp 将两张随机图片按比例混合：x_mix = λ·x_i + (1-λ)·x_j，"
        "标签也按相同比例混合。对于小数据集特别有效，强制模型学习线性插值行为，"
        "提升泛化能力并减少对噪声标签的敏感性。"
    )

    doc.add_paragraph("■ Label Smoothing 标签平滑", style='List Bullet')
    doc.add_paragraph(
        "将硬标签（one-hot）替换为软标签：y_smooth = (1-ε)·y_onehot + ε/K。"
        "ε=0.1 时，正确类别置信度为0.9，其余均匀分配0.1/(K-1)，避免模型过自信，提升泛化能力。"
    )

    doc.add_paragraph("■ 两阶段训练策略", style='List Bullet')
    doc.add_paragraph(
        "阶段1（冻结backbone）：高学习率 1e-3，仅优化分类头，快速适应新分类任务。"
        "阶段2（全局微调）：中等学习率 5e-4，使用 ReduceLROnPlateau 自动调度。"
        "两阶段设计避免预训练权重在初期被破坏，同时保证了最终的微调精度。"
    )

    doc.add_paragraph("■ 早停机制 (Early Stopping)", style='List Bullet')
    doc.add_paragraph(
        "监控验证准确率，patience=15。若连续15轮未创新高则停止训练，"
        "恢复最佳模型权重。本项目在第40轮触发早停，避免继续训练导致过拟合。"
    )

    doc.add_page_break()

    # ==================== 五、模型评估 ====================
    doc.add_heading("五、模型评估与分析", level=1)

    doc.add_heading("5.1 测试集性能", level=2)
    doc.add_paragraph("在独立的测试集（15%数据，共120张图片）上评估模型性能：")

    add_styled_table(doc,
        ["指标", "值", "说明"],
        [
            ["测试准确率", "87.50%", "整体分类正确率"],
            ["Macro Precision", "0.8885", "各类别精确率算数平均"],
            ["Macro Recall", "0.8796", "各类别召回率算数平均"],
            ["Macro F1-Score", "0.8745", "精确率与召回率的调和平均"],
            ["Weighted F1-Score", "0.8757", "按样本量加权的F1平均"],
            ["模型参数量", "4,221,247", "约4.2M，适合桌面部署"],
        ]
    )

    doc.add_heading("5.2 各类别性能分析", level=2)
    doc.add_paragraph("表现最佳的类别（F1=1.0）：蓝莓、猕猴桃、菠萝 — 这些水果外观特征独特，模型容易区分。")
    doc.add_paragraph("表现较弱的类别：柠檬（F1=0.7059）、橙子（F1=0.7273）— 两者外观相似度较高，易混淆。")
    doc.add_paragraph("苹果（Recall 87.5% / Precision 77.8%）— 召回率较好但精确率偏低，存在将其他水果误判为苹果的情况。")

    doc.add_heading("5.3 混淆矩阵分析", level=2)
    doc.add_paragraph(
        "通过混淆矩阵（结果保存在 results/ 目录），可以直观看到各类别间的混淆模式。"
        "主要混淆对：(柠檬, 橙子)、(苹果, 桃子)、(葡萄, 蓝莓)。"
        "这些混淆对在视觉上确实具有一定相似性，符合人类直觉。"
    )

    doc.add_page_break()

    # ==================== 六、Grad-CAM ====================
    doc.add_heading("六、Grad-CAM 可解释性分析", level=1)

    doc.add_heading("6.1 Grad-CAM 原理", level=2)
    doc.add_paragraph(
        "Grad-CAM (Gradient-weighted Class Activation Mapping) 是一种可视化 CNN 模型决策区域的技术。"
        "它通过计算目标类别相对于最后一层卷积特征图的梯度，生成热力图，"
        "高亮显示模型做出分类决策时关注的图像区域。"
    )

    doc.add_heading("6.2 实现方案", level=2)
    doc.add_paragraph("Grad-CAM 模块的实现要点：")
    cam_points = [
        "自动识别模型架构（MobileNetV3/ResNet50/EfficientNet），定位最后一个卷积层",
        "注册 forward hook 捕获激活图 + backward hook 捕获梯度",
        "全局平均池化梯度 → 各通道权重 → 加权求和激活图 → ReLU → 归一化",
        "热力图与原图叠加（OpenCV addWeighted），生成三栏对比图（原图/热力图/叠加结果）",
        "支持命令行调用和代码导入两种使用方式",
    ]
    for p in cam_points:
        doc.add_paragraph(p, style='List Bullet')

    doc.add_heading("6.3 可视化结果", level=2)
    doc.add_paragraph(
        "已对测试集中的多张水果图片进行了 Grad-CAM 分析（结果保存在 results/gradcam_*.png）。"
        "热力图显示，模型主要关注水果的主体区域，而非背景，说明模型学到了有意义的水果视觉特征。"
    )

    doc.add_page_break()

    # ==================== 七、Web 应用 ====================
    doc.add_heading("七、Web 交互应用开发", level=1)

    doc.add_heading("7.1 技术选型", level=2)
    doc.add_paragraph(
        "选择 Gradio 4.x 作为 Web 框架，原因包括：Python 原生支持无需前后端分离、"
        "自动生成 UI 组件、内置摄像头流支持、易于嵌入 PyTorch 模型。"
    )

    doc.add_heading("7.2 应用功能", level=2)

    doc.add_paragraph("■ Tab 1 — 图片检测", style='List Bullet')
    doc.add_paragraph(
        "用户上传水果图片后点击检测，模型返回 Top-3 预测结果。"
        "结果以两种形式展示：(1) matplotlib 生成的横向柱状图可视化；(2) Markdown 格式的置信度文本。"
        "每种水果配有专属 emoji 和品牌色。"
    )

    doc.add_paragraph("■ Tab 2 — 实时摄像头检测", style='List Bullet')
    doc.add_paragraph(
        "通过 Gradio 的流式摄像头接口（streaming=True），实时捕获画面帧，"
        "在每帧上叠加预测标签和置信度（半透明顶部条 + OpenCV 文字绘制），"
        "实现毫秒级实时识别。"
    )

    doc.add_paragraph("■ Tab 3 — 系统信息", style='List Bullet')
    doc.add_paragraph(
        "展示模型架构、分类类别数、输入尺寸、运行设备、技术栈、以及全部 15 种水果列表。"
    )

    doc.add_heading("7.3 UI/UX 设计", level=2)
    doc.add_paragraph("前端设计考虑了以下用户体验要点：")
    ux_points = [
        "现代扁平风格配色（15种水果各有专属品牌色）",
        "渐变色标题（#4ECDC4 → #45B7D1 → #96CEB4）",
        "水果标签云展示（彩色圆角标签 + emoji）",
        "中文字体自适应（优先微软雅黑/黑体，fallback 到系统默认）",
        "matplotlib 图表中文化（标题、坐标轴、图例全部中文）",
        "响应式布局（Gradio Soft 主题 + 自定义 CSS）",
    ]
    for p in ux_points:
        doc.add_paragraph(p, style='List Bullet')

    doc.add_page_break()

    # ==================== 八、桌面应用打包 ====================
    doc.add_heading("八、桌面应用打包与发布", level=1)

    doc.add_heading("8.1 打包目标", level=2)
    doc.add_paragraph("将 Gradio Web 应用打包为独立的 Windows 桌面应用，满足以下要求：")
    pack_goals = [
        "独立原生窗口（非浏览器标签页），拥有自己的标题栏和任务栏图标",
        "单文件 .exe 可执行程序，用户双击即可运行，无需安装 Python 环境",
        "自定义应用图标（从用户手绘图标生成多尺寸 .ico）",
        "关闭窗口时有确认对话框，防止误关闭",
        "无控制台黑窗，纯桌面应用体验",
    ]
    for g in pack_goals:
        doc.add_paragraph(g, style='List Bullet')

    doc.add_heading("8.2 技术方案", level=2)
    add_styled_table(doc,
        ["组件", "技术", "作用"],
        [
            ["Gradio 服务器", "gradio 4.x", "提供 Web 界面服务 (127.0.0.1:7862)"],
            ["原生窗口", "pywebview 6.x + Edge WebView2", "在原生窗口中嵌入 Web 界面"],
            ["打包工具", "PyInstaller 6.x", "将 Python 项目打包为单文件 .exe"],
            ["图标生成", "Pillow + 手动ICO构建", "2048² PNG → 7尺寸 ICO (16~256px)"],
            ["启动流程", "多线程 + HTTP健康检查", "后台启动→轮询就绪→弹出窗口"],
        ]
    )

    doc.add_heading("8.3 打包配置要点", level=2)
    doc.add_paragraph("PyInstaller 打包配置文件 FruitVision.spec 的核心设置：")
    spec_points = [
        "入口脚本：desktop_app.py（pywebview 窗口启动器）",
        "数据文件：src/（源码）、models/（模型权重 ~17MB）",
        "隐藏导入：torch, torchvision, gradio, webview, pythonnet, matplotlib, cv2, sklearn 等",
        "排除模块：tkinter, scipy, IPython, jupyter 等不必要的库以减小体积",
        "console=False：不显示控制台窗口",
        "icon='FruitVision.ico'：嵌入自定义图标",
        "UPX 压缩：进一步减小 exe 体积",
    ]
    for s in spec_points:
        doc.add_paragraph(s, style='List Bullet')

    doc.add_heading("8.4 最终产出", level=2)
    doc.add_paragraph("打包结果：单文件 FruitVision.exe（约 308 MB），包含：")
    exe_content = [
        "Python 3.11 运行时",
        "PyTorch 2.x + torchvision（含 MobileNetV3 预训练权重）",
        "Gradio 4.x Web 服务器（含全部模板和静态资源）",
        "pywebview 6.x 原生窗口引擎 + Edge WebView2 桥接",
        "MobileNetV3 训练模型权重（87.5% 测试准确率）",
        "matplotlib + seaborn + scikit-learn 可视化与评估库",
        "OpenCV + Pillow 图像处理库",
        "项目完整源码（src/）+ 用户自定义图标",
    ]
    for c in exe_content:
        doc.add_paragraph(c, style='List Bullet')

    doc.add_page_break()

    # ==================== 九、工作量统计 ====================
    doc.add_heading("九、工作量统计", level=1)

    doc.add_heading("9.1 代码量统计", level=2)
    add_styled_table(doc,
        ["模块", "文件名", "代码行数", "功能"],
        [
            ["模型定义", "src/model.py", "76行", "MobileNetV3/ResNet50/EfficientNet 工厂"],
            ["工具函数", "src/utils.py", "232行", "数据加载/增强/MixUp/可视化"],
            ["模型训练", "src/train.py", "304行", "两阶段训练/早停/超参数搜索"],
            ["模型评估", "src/evaluate.py", "254行", "混淆矩阵/分类报告/多模型对比"],
            ["Grad-CAM", "src/grad_cam.py", "160行", "可解释性热力图生成"],
            ["Web 应用", "src/app.py", "427行", "Gradio 三标签页交互界面"],
            ["桌面启动", "desktop_app.py", "102行", "pywebview 原生窗口 + 服务器启动"],
            ["数据采集", "dataset/*.py (7个)", "~600行", "多源爬虫/清洗/组织/增强"],
            ["打包配置", "FruitVision.spec", "91行", "PyInstaller 单文件配置"],
            ["合计", "9+ 文件", "~2246行", "完整机器学习项目"],
        ]
    )

    doc.add_heading("9.2 工作内容分解", level=2)
    add_styled_table(doc,
        ["工作阶段", "主要任务", "产出物"],
        [
            ["需求分析 & 方案设计", "确定15种水果类别、技术路线选型\n迁移学习 vs 从零训练对比", "技术方案文档"],
            ["数据集构建", "多源数据采集 (Kaggle+Bing+DDG)\n数据清洗/去重/验证/均衡/增强", "~120张/类高质量数据集"],
            ["模型开发", "3种架构实现 + 训练脚本\nMixUp/LabelSmooth/两阶段训练", "训练曲线 + 模型权重 (.pth)"],
            ["模型评估", "混淆矩阵 + 分类报告\n多模型对比可视化", "评估报告 + 对比图表"],
            ["可解释性", "Grad-CAM 实现 + 可视化\n多模型架构适配", "热力图叠加结果"],
            ["Web 应用", "Gradio 3标签页界面\n图片检测 + 实时摄像头 + 系统信息", "可交互 Web 应用"],
            ["桌面打包", "pywebview 原生窗口集成\n自定义图标制作\nPyInstaller 单文件打包", "FruitVision.exe (308MB)"],
            ["文档 & 汇报", "工作报告 + 学习记录\nPPT + 视频脚本", "4份完整文档"],
        ]
    )

    doc.add_page_break()

    # ==================== 十、问题与方案 ====================
    doc.add_heading("十、遇到的问题与解决方案", level=1)

    problems = [
        ("数据集规模不足",
         "初始仅 Kaggle Fruits-360 数据集，部分类别仅 30-50 张图片",
         "采用多源数据采集策略（Bing + DuckDuckGo 搜索引擎爬取）+ 离线数据增强（翻转/旋转/亮度/对比度）将每类扩充至 40-120 张"),
        ("CPU 训练速度慢",
         "无 GPU 环境下训练 80 个 epoch 耗时长",
         "选择轻量级 MobileNetV3 架构（参数量仅 4.2M）+ 合理的早停 patience=15 + 两阶段训练策略加速收敛"),
        ("水果类别易混淆",
         "柠檬与橙子、苹果与桃子外观相似，分类难度大",
         "MixUp 增强提升模型鲁棒性 + Label Smoothing 防止过自信 + Grad-CAM 分析混淆原因"),
        ("Gradio 依赖浏览器",
         "Gradio 默认在浏览器中打开，用户体验不够桌面化",
         "使用 pywebview + Edge WebView2 在原生窗口中嵌入 Web 界面，实现独立桌面窗口"),
        ("PyInstaller 打包体积大",
         "PyTorch + Gradio + 模型文件导致 exe 体积达 308MB",
         "排除不必要模块 (scipy/jupyter/tkinter) + UPX 压缩 + 接受合理体积（含完整AI能力）"),
        ("图标格式转换",
         "用户手绘 2048×2048 PNG 图标，PyInstaller 需要 .ico 格式",
         "Pillow 读取 PNG → 缩放至7种尺寸 → 手动构建ICO文件格式（含PNG压缩数据块）"),
    ]

    for i, (title, problem, solution) in enumerate(problems, 1):
        doc.add_heading(f"10.{i} {title}", level=2)
        doc.add_paragraph(f"问题：{problem}")
        doc.add_paragraph(f"解决：{solution}")

    doc.add_page_break()

    # ==================== 十一、总结 ====================
    doc.add_heading("十一、项目总结与展望", level=1)

    doc.add_heading("11.1 项目成果总结", level=2)
    summary = [
        "✅ 构建了包含 15 种水果、每类 40-120 张的多源高质量数据集",
        "✅ 基于 MobileNetV3 迁移学习训练了分类模型，测试准确率 87.5%，Macro F1 0.8745",
        "✅ 实现了 Grad-CAM 模型可解释性分析",
        "✅ 开发了基于 Gradio 的 Web 交互应用（图片检测 + 实时摄像头 + Top-3 置信度）",
        "✅ 成功将应用打包为独立桌面 .exe（pywebview 原生窗口 + 自定义图标）",
        "✅ 完成了完整的项目文档（工作报告、学习记录、PPT、视频脚本）",
    ]
    for s in summary:
        doc.add_paragraph(s, style='List Bullet')

    doc.add_heading("11.2 技术亮点", level=2)
    highlights = [
        "多源异构数据采集方案：Kaggle 标准数据集 + 搜索引擎爬虫 + 离线增强",
        "丰富的训练优化技术：MixUp + Label Smoothing + 两阶段训练 + ReduceLROnPlateau + 早停",
        "完整的模型评估体系：混淆矩阵 + 逐类 F1 + 多模型对比",
        "Grad-CAM 可解释性：让模型的黑盒决策变得可视化",
        "桌面应用完整闭环：从 Python 代码到双击运行的 .exe",
        "中文 UI 全适配：matplotlib 中文字体 + Gradio 中文界面",
    ]
    for h in highlights:
        doc.add_paragraph(h, style='List Bullet')

    doc.add_heading("11.3 未来改进方向", level=2)
    future = [
        "扩大数据集规模：目标每类 200+ 张，进一步提升模型泛化能力",
        "增加水果成熟度/品质分级：从分类任务扩展到回归/多标签任务",
        "GPU 训练优化：使用 CUDA 加速 + 更大 batch size + 更长训练轮数",
        "模型压缩与量化：ONNX 导出 + INT8 量化，减小模型体积至 <5MB",
        "移动端部署：转换为 TensorFlow Lite / Core ML 格式，部署到手机",
        "云端服务化：Docker 容器化 + REST API，支持多用户并发访问",
        "增加物体检测：YOLO 目标检测，支持一张图中有多种水果",
    ]
    for f in future:
        doc.add_paragraph(f, style='List Bullet')

    # ==================== 保存 ====================
    output_path = os.path.join(OUTPUT_DIR, "工作报告_FruitVision.docx")
    doc.save(output_path)
    print(f"[DONE] Report saved: {output_path}")
    return output_path

if __name__ == "__main__":
    build_report()
