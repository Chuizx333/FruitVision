"""
生成 FruitVision 项目学习记录 (.docx)
"""
from docx import Document
from docx.shared import Inches, Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
import os

OUTPUT_DIR = os.path.dirname(os.path.abspath(__file__))

def add_table(doc, headers, rows):
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = 'Light Grid Accent 1'
    for i, h in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = h
        for p in cell.paragraphs:
            for run in p.runs:
                run.bold = True
    for r, row in enumerate(rows):
        for c, val in enumerate(row):
            table.rows[r + 1].cells[c].text = str(val)
    doc.add_paragraph("")

def build_learning_record():
    doc = Document()

    # ============ 封面 ============
    for _ in range(6):
        doc.add_paragraph("")
    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title.add_run("FruitVision 项目学习记录")
    run.font.size = Pt(28)
    run.bold = True
    run.font.color.rgb = RGBColor(0x15, 0x65, 0xC0)

    subtitle = doc.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = subtitle.add_run("机器学习课程大作业 · 深度学习水果检测系统\n从零到一构建完整 AI 应用的学习过程记录")
    run.font.size = Pt(14)
    run.font.color.rgb = RGBColor(0x66, 0x66, 0x66)

    doc.add_paragraph("")
    info = doc.add_paragraph()
    info.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = info.add_run("2024级机器学习大作业\n2026年7月")
    run.font.size = Pt(13)

    doc.add_page_break()

    # ============ 一、学习目标 ============
    doc.add_heading("一、学习目标与项目规划", level=1)

    doc.add_heading("1.1 学习目标", level=2)
    goals = [
        "深入理解卷积神经网络（CNN）的基本原理和架构设计",
        "掌握迁移学习（Transfer Learning）的核心思想与实践方法",
        "熟练使用 PyTorch 深度学习框架进行模型训练、评估和调优",
        "学习模型可解释性技术（Grad-CAM）",
        "掌握 Web 应用框架 Gradio 的使用",
        "学习 Python 项目的桌面打包发布流程（PyInstaller + pywebview）",
        "完成一个从数据处理到应用部署的完整机器学习项目",
    ]
    for g in goals:
        doc.add_paragraph(g, style='List Bullet')

    doc.add_heading("1.2 15种目标水果", level=2)
    doc.add_paragraph(
        "苹果、香蕉、蓝莓、樱桃、火龙果、葡萄、猕猴桃、柠檬、芒果、橙子、桃子、梨、菠萝、草莓、西瓜"
    )

    doc.add_page_break()

    # ============ 二、深度学习基础 ============
    doc.add_heading("二、深度学习基础理论学习", level=1)

    doc.add_heading("2.1 卷积神经网络 (CNN)", level=2)
    doc.add_paragraph("CNN 是图像分类任务的核心架构，由以下基本组件构成：")
    cnn_layers = [
        ("卷积层 (Convolution Layer)", "通过可学习的卷积核在输入图像上滑动，提取局部特征（边缘、纹理、形状等）。"
         "浅层卷积提取低级特征（边缘、颜色），深层卷积提取高级语义特征（物体部件、整体结构）。"),
        ("池化层 (Pooling Layer)", "对特征图进行下采样，减少参数量的同时保留关键信息。"
         "常用的最大池化（MaxPooling）选取局部区域最大值，提供平移不变性。"),
        ("激活函数 (Activation Function)", "引入非线性变换，ReLU 是最常用的激活函数，MobileNetV3 使用 h-swish 改进版。"),
        ("全连接层 (Fully Connected Layer)", "将卷积提取的高维特征映射到分类空间，输出每个类别的得分。"),
        ("批归一化 (Batch Normalization)", "加速训练收敛，缓解内部协变量偏移问题，有一定正则化效果。"),
    ]
    for name, desc in cnn_layers:
        p = doc.add_paragraph()
        run = p.add_run(f"■ {name}：")
        run.bold = True
        p.add_run(desc)

    doc.add_heading("2.2 迁移学习 (Transfer Learning)", level=2)
    doc.add_paragraph(
        "迁移学习是深度学习中最实用的技术之一。核心思想是：将在大规模数据集（如 ImageNet，1400万张图片/1000类）"
        "上预训练的模型权重，迁移到新的小规模任务上进行微调。"
    )
    doc.add_paragraph("迁移学习的三种主要方式：")
    transfer_types = [
        ("作为固定特征提取器", "冻结预训练网络的全部卷积层，仅替换并训练最后的分类层。"
         "适合新任务与原始任务非常相似且数据量少的场景。"),
        ("微调 (Fine-tuning)", "不仅训练新的分类层，也对预训练网络的部分或全部层进行微调。"
         "通常使用较小的学习率，避免破坏预训练学到的通用特征。本项目采用此方式。"),
        ("从头训练", "随机初始化全部参数。仅在大数据集且计算资源充足时适用。"),
    ]
    for name, desc in transfer_types:
        p = doc.add_paragraph()
        run = p.add_run(f"■ {name}：")
        run.bold = True
        p.add_run(desc)

    doc.add_heading("2.3 MobileNetV3 架构学习", level=2)
    doc.add_paragraph(
        "MobileNetV3 是 Google 提出的轻量级 CNN 架构，专为移动端和嵌入式设备设计。核心创新包括："
    )
    mobilenet_features = [
        "深度可分离卷积 (Depthwise Separable Convolution)：将标准卷积分解为深度卷积 + 逐点卷积，大幅减少参数量和计算量",
        "SE 注意力机制 (Squeeze-and-Excitation)：通过学习通道间的关系，自适应地增强有用特征、抑制无用特征",
        "h-swish 激活函数：swish 的硬件友好近似，在深层网络中表现优于 ReLU",
        "NetAdapt 结构搜索：通过神经网络架构搜索 (NAS) 自动优化网络结构",
        "本项目使用的 MobileNetV3-Large 仅 4.2M 参数，非常适合桌面和移动端部署",
    ]
    for m in mobilenet_features:
        doc.add_paragraph(m, style='List Bullet')

    doc.add_page_break()

    # ============ 三、PyTorch框架 ============
    doc.add_heading("三、PyTorch 框架学习与实践", level=1)

    doc.add_heading("3.1 核心概念", level=2)
    add_table(doc,
        ["概念", "说明", "示例"],
        [
            ["torch.Tensor", "多维数组，类似 NumPy 但支持 GPU 加速", "torch.randn(3, 224, 224)"],
            ["nn.Module", "所有神经网络的基类，封装层和参数", "class MyModel(nn.Module)"],
            ["DataLoader", "批量数据加载器，支持多线程和预处理", "DataLoader(ds, batch_size=16)"],
            ["Optimizer", "优化器，更新模型参数", "AdamW(model.parameters(), lr=1e-4)"],
            ["Loss Function", "损失函数，衡量预测与真实值的差距", "CrossEntropyLoss()"],
            ["torch.no_grad()", "上下文管理器，禁用梯度计算（推理用）", "with torch.no_grad():"],
        ]
    )

    doc.add_heading("3.2 训练循环基本范式", level=2)
    doc.add_paragraph("PyTorch 的标准训练循环包含以下步骤（本项目 train.py 完整实现）：")
    train_loop = [
        "model.train() — 切换到训练模式（启用 Dropout、BatchNorm 更新）",
        "for images, labels in dataloader: — 逐批迭代",
        "optimizer.zero_grad() — 清零上轮梯度",
        "outputs = model(images) — 前向传播",
        "loss = criterion(outputs, labels) — 计算损失",
        "loss.backward() — 反向传播（自动求导）",
        "optimizer.step() — 更新参数",
        "scheduler.step() — 更新学习率（每 epoch）",
    ]
    for step in train_loop:
        doc.add_paragraph(step, style='List Number')

    doc.add_heading("3.3 模型保存与加载", level=2)
    doc.add_paragraph("本项目使用字典格式保存完整检查点：")
    doc.add_paragraph(
        'torch.save({"model_name": ..., "model_state_dict": ..., "best_val_acc": ..., '
        '"class_names": ..., "history": ...}, path)',
        style='List Bullet'
    )
    doc.add_paragraph("加载时：checkpoint = torch.load(path, map_location=device); model.load_state_dict(checkpoint['model_state_dict'])")

    doc.add_page_break()

    # ============ 四、训练技巧 ============
    doc.add_heading("四、深度学习训练技巧学习", level=1)

    doc.add_heading("4.1 数据增强 (Data Augmentation)", level=2)
    doc.add_paragraph(
        "数据增强是提升小数据集模型泛化能力的最有效手段。通过在训练时对每张图片施加随机变换，"
        "模型每次看到的是同一图片的不同版本，从而学到变换不变性。"
    )
    doc.add_paragraph("本项目使用的 8 种增强变换：")
    augs = [
        "RandomResizedCrop — 随机裁剪并缩放，模拟不同拍摄距离和构图",
        "RandomHorizontalFlip / RandomVerticalFlip — 翻转增强，消除方向偏见",
        "RandomRotation(45°) — 旋转增强，模拟不同拍摄角度",
        "ColorJitter — 颜色抖动，模拟不同光照条件",
        "GaussianBlur — 高斯模糊，模拟对焦不准",
        "RandomErasing — 随机遮挡部分区域，提升模型对遮挡的鲁棒性",
        "MixUp — 两图混合，强制模型学习软边界",
        "Normalize — ImageNet 均值/标准差归一化，与预训练模型保持一致",
    ]
    for a in augs:
        doc.add_paragraph(a, style='List Bullet')

    doc.add_heading("4.2 MixUp 数据增强", level=2)
    doc.add_paragraph(
        "MixUp 是一种特殊的样本混合增强方法，每次从训练集中随机选取两张图片，"
        "按 Beta 分布采样的比例 λ 进行线性插值："
    )
    doc.add_paragraph("x_mix = λ·x_i + (1-λ)·x_j")
    doc.add_paragraph("y_mix = λ·y_i + (1-λ)·y_j")
    doc.add_paragraph(
        "例如 λ=0.7 时，混合图片 70% 像苹果、30% 像橙子。模型学会输出软标签，"
        "而非对单一类别过度自信。这是防止过拟合的强大利器。"
    )

    doc.add_heading("4.3 Label Smoothing", level=2)
    doc.add_paragraph(
        "传统的交叉熵损失使用 one-hot 硬标签（正确类别=1，其余=0），促使模型输出极端置信度。"
        "Label Smoothing 将硬标签替换为软标签：y_smooth = (1-ε)·y_onehot + ε/K"
    )
    doc.add_paragraph(
        "本项目 ε=0.1：正确类别置信度 0.9，其余 14 类各分 0.0071。"
        "这防止了模型过自信，提升了泛化能力和校准度。"
    )

    doc.add_heading("4.4 两阶段训练策略", level=2)
    doc.add_paragraph("本项目独创的两阶段训练流程：")
    two_stage = [
        ("阶段1 — 分类头预热 (Epoch 1-3)", "冻结 backbone 全部参数 → 仅训练分类层 → 高学习率 1e-3 → "
         "目的：让随机初始化的分类头快速适应水果特征空间，同时保护预训练 backbone"),
        ("阶段2 — 全局微调 (Epoch 4-40)", "解冻全部参数 → 降低学习率至 5e-4 → ReduceLROnPlateau 自动调度 → "
         "目的：精细调整 backbone 的卷积核，更好地适配水果图像域"),
    ]
    for name, desc in two_stage:
        p = doc.add_paragraph()
        run = p.add_run(f"■ {name}：")
        run.bold = True
        p.add_run(desc)

    doc.add_heading("4.5 早停与学习率调度", level=2)
    doc.add_paragraph("■ Early Stopping (patience=15)：", style='List Bullet')
    doc.add_paragraph(
        "在每个 epoch 后监控验证准确率，若连续 15 轮未创新高则停止训练，恢复最佳模型权重。"
        "本项目在第 40 轮触发早停，最佳验证准确率 89.83%。"
    )
    doc.add_paragraph("■ ReduceLROnPlateau：", style='List Bullet')
    doc.add_paragraph(
        "当验证损失连续 5 个 epoch（阶段1）或 8 个 epoch（阶段2）不再下降时，"
        "将学习率减半（factor=0.5）。这种自适应调度比固定衰减更智能，"
        "能自动在损失平台期降低学习率进行精细搜索。"
    )

    doc.add_page_break()

    # ============ 五、模型评估 ============
    doc.add_heading("五、模型评估方法学习", level=1)

    doc.add_heading("5.1 评估指标体系", level=2)
    doc.add_paragraph("深度学习分类模型的核心评估指标：")
    add_table(doc,
        ["指标", "公式", "含义"],
        [
            ["准确率 (Accuracy)", "(TP+TN) / Total", "整体预测正确率"],
            ["精确率 (Precision)", "TP / (TP+FP)", "预测为某类的样本中真正是该类的比例"],
            ["召回率 (Recall)", "TP / (TP+FN)", "某类的真实样本中被正确找出的比例"],
            ["F1-Score", "2×P×R / (P+R)", "精确率与召回率的调和平均，综合衡量"],
            ["混淆矩阵", "C[i][j] = 真实i被预测为j的次数", "直观展示各类间的混淆模式"],
        ]
    )
    doc.add_paragraph(
        "本项目计算了 Macro 平均（各类别等权，关注稀有类别）和 Weighted 平均"
        "（按样本量加权，关注整体性能）两种聚合方式。"
    )

    doc.add_heading("5.2 理解混淆矩阵", level=2)
    doc.add_paragraph(
        "混淆矩阵是一个 15×15 的热力图。对角线上的值（真实=预测）表示正确分类的样本数，"
        "非对角线上的值表示误分类。通过分析混淆矩阵，我们发现了几个易混淆对："
        "柠檬↔橙子（外观近似）、苹果↔桃子（颜色形状相似）、葡萄↔蓝莓（体积颜色接近）。"
    )
    doc.add_paragraph(
        "这提示我们：(1) 需要增加这些易混类别的训练样本；(2) 可以考虑引入更精细的特征提取方法；"
        "(3) 理解模型的局限性比追求 100% 准确率更重要。"
    )

    doc.add_page_break()

    # ============ 六、Grad-CAM ============
    doc.add_heading("六、Grad-CAM 可解释性学习", level=1)

    doc.add_heading("6.1 为什么需要可解释性", level=2)
    doc.add_paragraph(
        "深度学习模型常被称为'黑盒'，因为人们难以理解模型为什么做出某个预测。"
        "可解释性 (Explainability) 是 AI 领域的重要研究方向，对以下场景至关重要："
    )
    doc.add_paragraph("■ 模型调试：如果模型决策基于错误的区域（如背景而非水果），说明模型学偏了")
    doc.add_paragraph("■ 可信度建立：能展示模型'看哪里'让用户更放心使用")
    doc.add_paragraph("■ 模型改进：基于热力图分析，针对性地补充特定场景的训练数据")

    doc.add_heading("6.2 Grad-CAM 原理理解", level=2)
    doc.add_paragraph("Grad-CAM 的核心步骤：")
    gc_steps = [
        "前向传播：输入图片，获取目标类别得分和最后一层卷积层的激活图 A_k",
        "反向传播：计算目标类别得分对激活图 A_k 的梯度",
        "全局平均池化梯度：得到每个通道 k 的重要性权重 α_k",
        "加权组合：L_GradCAM = ReLU(Σ α_k · A_k)，ReLU 确保只保留对目标类别有正向贡献的区域",
        "上采样叠加：将热力图放大到原图尺寸，与原图叠加显示",
    ]
    for s in gc_steps:
        doc.add_paragraph(s, style='List Number')

    doc.add_heading("6.3 实践中的关键问题", level=2)
    doc.add_paragraph("■ 不同模型的目标层不同：", style='List Bullet')
    doc.add_paragraph(
        "MobileNetV3 使用 model.features[-1]，ResNet50 使用 model.layer4[-1]，"
        "EfficientNet 使用 model.features[-1]。需要根据模型架构自动适配。"
    )
    doc.add_paragraph("■ Hook 机制：", style='List Bullet')
    doc.add_paragraph(
        "PyTorch 的 register_forward_hook 和 register_full_backward_hook 允许在不修改模型代码的"
        "情况下捕获中间层的激活值和梯度，是实现 Grad-CAM 的关键技术。"
    )

    doc.add_page_break()

    # ============ 七、Gradio开发 ============
    doc.add_heading("七、Gradio Web 应用开发学习", level=1)

    doc.add_heading("7.1 Gradio 基础", level=2)
    doc.add_paragraph(
        "Gradio 是一个用于快速构建机器学习模型演示界面的 Python 库，"
        "几行代码即可将模型包装成交互式 Web 应用。"
    )
    add_table(doc,
        ["组件", "用途", "本项目使用场景"],
        [
            ["gr.Blocks", "灵活的布局容器，支持复杂 UI", "三标签页主界面"],
            ["gr.TabItem", "标签页组件", "图片检测/摄像头/系统信息"],
            ["gr.Image", "图片输入/输出组件", "上传图片 + 结果可视化"],
            ["gr.Markdown", "富文本渲染", "检测结果文本展示"],
            ["gr.Button", "交互按钮", "触发检测"],
            ["gr.HTML", "自定义HTML/CSS", "品牌标题 + 水果标签云"],
            [".stream()", "流式接口", "实时摄像头帧处理"],
        ]
    )

    doc.add_heading("7.2 学习要点", level=2)
    gradio_learnings = [
        "事件驱动模型：通过 .click(fn, inputs, outputs) 和 .stream(fn, inputs, outputs) 绑定交互逻辑",
        "函数签名匹配：fn 的参数顺序必须与 inputs 列表一致，返回值顺序与 outputs 列表一致",
        "自定义 CSS 注入：gr.Blocks(css=...) 支持全局样式覆盖，实现品牌化 UI",
        "中文字体处理：matplotlib 需要配置中文字体路径，否则图表中的中文会显示为方框",
        "摄像头流式处理：streaming=True + time_limit 限制单次会话时长，避免资源泄露",
    ]
    for g in gradio_learnings:
        doc.add_paragraph(g, style='List Bullet')

    doc.add_page_break()

    # ============ 八、桌面打包 ============
    doc.add_heading("八、桌面应用打包学习", level=1)

    doc.add_heading("8.1 PyInstaller 打包原理", level=2)
    doc.add_paragraph(
        "PyInstaller 是一个将 Python 程序打包为独立可执行文件的工具。"
        "它会分析 Python 脚本的依赖图，收集所有需要的 .py 文件、.dll/.so 动态库和数据文件，"
        "然后打包为一个可自解压的单文件 .exe。"
    )
    doc.add_paragraph("核心概念：")
    pyi_concepts = [
        "Analysis：分析脚本的导入关系，构建依赖图",
        "PYZ：将 .pyc 字节码打包为压缩归档",
        "PKG：将所有数据/库/代码合并为可分发的 CArchive",
        "EXE：生成最终的可执行文件（含 bootloader）",
        ".spec 文件：打包配置的核心，可精确控制包含/排除哪些模块",
        "hiddenimports：PyInstaller 无法自动检测的隐藏导入，需手动声明",
        "datas：非 .py 的数据文件（模型权重、模板、静态资源等）",
    ]
    for c in pyi_concepts:
        doc.add_paragraph(c, style='List Bullet')

    doc.add_heading("8.2 pywebview 桌面窗口", level=2)
    doc.add_paragraph(
        "pywebview 是一个轻量级的跨平台库，使用系统自带的 WebView 组件在原生窗口中显示 Web 内容。"
        "在 Windows 11 上，它使用 Edge WebView2（Chromium 内核），无需额外安装任何浏览器。"
    )
    doc.add_paragraph("核心用法：")
    doc.add_paragraph("  import webview")
    doc.add_paragraph("  webview.create_window(title='...', url='http://localhost:7862', ...)")
    doc.add_paragraph("  webview.start(gui='edgechromium')")
    doc.add_paragraph(
        "本项目采用多线程架构：后台线程运行 Gradio Web 服务器 → 主线程轮询等待服务器就绪 → "
        "创建 pywebview 原生窗口 → 关闭窗口时退出。"
    )

    doc.add_heading("8.3 Windows 图标格式 (.ico)", level=2)
    doc.add_paragraph("学习到的 ICO 文件格式知识：")
    doc.add_paragraph("■ ICO 文件可包含多种尺寸（16×16 到 256×256），Windows 在不同场景自动选用合适尺寸")
    doc.add_paragraph("■ 结构：6字节头部（保留字+类型+数量）→ 16字节×N 目录项 → N段图片数据")
    doc.add_paragraph("■ 256px 图标使用 PNG 压缩以支持真彩色 + 透明通道")
    doc.add_paragraph("■ Pillow 的 ICO 保存有局限性，手动构建更可靠")

    doc.add_page_break()

    # ============ 九、困难与收获 ============
    doc.add_heading("九、遇到的困难与解决思路", level=1)

    difficulties = [
        ("MixUp 下准确率无法计算",
         "MixUp 混合了图片和标签，传统准确率指标失效。",
         "在 MixUp 模式下跳过准确率计算（返回 0），仅用验证集准确率（不使用 MixUp）评估模型性能。"),
        ("matplotlib 中文显示为方框",
         "默认字体不支持中文，图表中的标题和标签显示为 □□□。",
         "通过 plt.rcParams['font.sans-serif'] 配置中文字体 + 运行时字体验证 + fallback 到系统默认字体。"),
        ("Gradio 自动打开浏览器",
         "Gradio 默认调用系统浏览器打开界面，桌面应用体验差。",
         "设置 inbrowser=False，改用 pywebview 在原生窗口中展示。单文件 exe 启动后看到的是独立窗口而非浏览器标签。"),
        ("PyInstaller 隐藏导入遗漏",
         "某些库（如 webview、pythonnet、clr_loader）使用动态导入，PyInstaller 无法自动检测。",
         "在 .spec 文件手动声明所有 hiddenimports，通过反复构建-测试迭代补充遗漏模块。"),
        ("CPU 训练速度慢",
         "无 NVIDIA GPU，80 轮训练耗时长。",
         "选择轻量 MobileNetV3（推理快速）+ 两阶段训练加速收敛 + 合理的早停 patience + 减小 batch size。"),
        ("图标生成技术困难",
         "PyInstaller 需要 .ico 格式，Pillow 的 ICO 保存 API 不够直观。",
         "学习 ICO 文件格式规范，手动构建二进制 ICO 文件（struct.pack 头部 + 目录 + PNG 数据块）。"),
    ]

    for i, (title, problem, solution) in enumerate(difficulties, 1):
        doc.add_heading(f"9.{i} {title}", level=2)
        doc.add_paragraph(f"问题：{problem}")
        doc.add_paragraph(f"解决：{solution}")

    doc.add_page_break()

    # ============ 十、学习心得 ============
    doc.add_heading("十、学习心得与总结", level=1)

    doc.add_heading("10.1 技术层面收获", level=2)
    tech_gains = [
        "深度学习不是调参玄学：通过 MixUp、Label Smoothing、两阶段训练等有理论支撑的技术，"
        "系统性地提升了模型性能，理解了'为什么有效'比'调哪个参数'更重要。",
        "迁移学习是利器：在数据量有限的情况下，ImageNet 预训练模型提供了极好的起点。"
        "仅 40 个 epoch 就在 15 种水果上达到 87.5% 准确率，充分说明了迁移学习的价值。",
        "可解释性让模型可信：Grad-CAM 热力图让我直观看到模型关注的是水果本身而非背景，"
        "这种可视化验证比数字准确率更令人信服。",
        "端到端能力很重要：从数据采集到模型训练再到桌面应用打包，完成完整闭环才真正理解了"
        "机器学习项目的全貌。每个环节都有其挑战和技巧。",
        "中文生态适配：matplotlib 中文字体、Gradio 中文界面、Windows GBK 编码等问题"
        "是中文本土化开发中不可忽视的环节。",
    ]
    for t in tech_gains:
        doc.add_paragraph(t, style='List Bullet')

    doc.add_heading("10.2 工程能力提升", level=2)
    eng_gains = [
        "学会了使用 PyInstaller 将 Python 项目打包为可分发的 .exe",
        "理解了 pywebview 如何利用系统 WebView2 创建原生桌面窗口",
        "掌握了 .spec 文件的配置方法和隐藏导入的手动声明",
        "学会了多尺寸 ICO 图标的制作方法",
        "积累了完整的技术文档撰写经验（工作报告+学习记录+PPT+视频脚本）",
    ]
    for e in eng_gains:
        doc.add_paragraph(e, style='List Bullet')

    doc.add_heading("10.3 课程感悟", level=2)
    doc.add_paragraph(
        "机器学习大作业是整个课程中最具挑战性也最有收获的环节。从确定选题、设计方案、"
        "编码实现到最终汇报，每一步都需要综合运用课程所学的理论知识，同时还要解决大量"
        "工程实践中的实际问题。"
    )
    doc.add_paragraph(
        "通过这个项目，我不仅掌握了 CNN、迁移学习、Grad-CAM 等核心技术，更重要的是学会了"
        "如何将一个 AI 想法从概念变成用户可以双击运行的桌面应用。这种端到端的产品化思维，"
        "是纯理论学习无法获得的宝贵经验。"
    )
    doc.add_paragraph(
        "15 种水果、2000+ 行代码、87.5% 的准确率、308MB 的 .exe——这些数字背后，"
        "是对机器学习从理论到实践的全方位理解。"
    )

    # ============ 保存 ============
    output_path = os.path.join(OUTPUT_DIR, "学习记录_FruitVision.docx")
    doc.save(output_path)
    print(f"[DONE] Learning record saved: {output_path}")

if __name__ == "__main__":
    build_learning_record()
