# 🍎 FruitVision — 智能水果检测系统

基于深度学习的实时水果检测系统，支持 **15 种日常水果**的精准识别与分类。

---

## 🎯 项目概述

本项目为 **合肥工业大学 2026 年机器学习大作业**（课题 15：水果检测），实现了一个完整的深度学习图像分类系统：

- 📷 **图片检测** — 上传水果照片即可识别，Top-3 置信度输出
- 🎥 **实时摄像头检测** — 摄像头实时分类，毫秒级推理
- 🤖 **3 种 CNN 架构对比** — MobileNetV3 / ResNet50 / EfficientNet
- 📊 **完整评估体系** — 混淆矩阵 / Grad-CAM / 多指标对比
- 🌐 **美观的 Web 界面** — Gradio 暗色主题高级 UI
- 📝 **实验日志** — 3 次实验迭代完整记录，从 23% 到 89.83%

## 📊 核心结果

| 指标 | 值 |
|------|-----|
| **验证准确率** | **89.83%** |
| **测试准确率** | **87.50%** |
| **Macro F1** | **87.45%** |
| 模型参数量 | 4.2M (MobileNetV3-Large) |
| 数据集规模 | 792 张 (15 类 × ~53 张) |
| 训练时间 (CPU) | ~13 分钟 |

### 实验迭代

| 实验 | 关键改进 | Val Acc |
|------|---------|---------|
| #1 Baseline | 无正则化、单阶段训练 | 23.2% |
| #2 强力正则化 | 7 种增强、两阶段训练 | 22.3% |
| **#3 MixUp+优化** | **MixUp α=0.2、3轮冻结、Plateau LR** | **89.83%** ✅ |

## 📁 项目结构

```
fruit-detection-system/
├── dataset/fruits/               # 15 类水果图片 (792 张)
├── src/                          # 核心源代码
│   ├── model.py                  # 模型定义 (工厂模式)
│   ├── train.py                  # 训练脚本 (两阶段+MixUp+早停)
│   ├── evaluate.py               # 模型评估与对比
│   ├── grad_cam.py               # Grad-CAM 可解释性
│   ├── app.py                    # Gradio Web 应用
│   └── utils.py                  # 工具函数 (含 MixUp)
├── models/                       # 训练好的模型权重
│   └── mobilenetv3_20260704_112813.pth  (16.3 MB)
├── results/                      # 评估结果
│   ├── *_training_curves.png     # 训练曲线
│   ├── mobilenetv3_confusion_matrix.png  # 混淆矩阵
│   ├── mobilenetv3_evaluation.json      # 详细指标
│   └── gradcam_*.png             # Grad-CAM 热力图
├── report/                       # 工程报告 + 视频脚本
│   ├── 工程报告.md
│   └── 讲解视频脚本.md
├── ppt/
│   └── index.html                # 答辩 PPT (瑞士国际主义 IKB 蓝)
├── experiments/
│   └── 实验日志.md               # 完整学习记录
├── requirements.txt
└── README.md
```

## 🍎 支持的 15 种水果

| 苹果 🍎 | 香蕉 🍌 | 橙子 🍊 | 葡萄 🍇 | 西瓜 🍉 |
|草莓 🍓 | 芒果 🥭 | 菠萝 🍍 | 蓝莓 🫐 | 桃子 🍑 |
| 樱桃 🍒 | 柠檬 🍋 | 梨 🍐 | 猕猴桃 🥝 | 火龙果 🐉 |

## 🚀 快速开始

### 1. 环境准备

```bash
pip install -r requirements.txt
```

### 2. 启动 Web 应用

```bash
cd fruit-detection-system
python src/app.py
# 浏览器访问 http://localhost:7860
```

### 3. 训练模型

```bash
# 使用现有数据集训练
python src/train.py --model mobilenetv3 --epochs 40

# 训练其他模型对比
python src/train.py --model resnet50 --epochs 40
python src/train.py --model efficientnet --epochs 40
```

### 4. 评估模型

```bash
python src/evaluate.py --model_path models/mobilenetv3_20260704_112813.pth
```

## 🛠️ 技术栈

| 组件 | 技术 |
|------|------|
| 深度学习框架 | PyTorch 2.12 |
| 模型架构 | MobileNetV3 / ResNet50 / EfficientNet |
| 迁移学习 | ImageNet 预训练 → 两阶段微调 |
| 数据增强 | 8 种增强 + MixUp (α=0.2) |
| Web 界面 | Gradio 4.x |
| 可视化 | Matplotlib / Seaborn / Grad-CAM |
| 图像处理 | OpenCV / Pillow |

## 📝 交付物

- ✅ 工程报告 (`report/工程报告.md`)
- ✅ 答辩 PPT (`ppt/index.html` — 瑞士国际主义风格，IKB 蓝)
- ✅ 讲解视频脚本 (`report/讲解视频脚本.md` — 8 幕 + 提词卡)
- ✅ 完整源代码 (`src/`)
- ✅ 训练好的模型 (`models/`)
- ✅ 评估图表 (`results/`)
- ✅ 实验日志 (`experiments/实验日志.md`)

## ⚙️ 系统要求

- Python 3.9+
- 8GB+ RAM
- (可选) NVIDIA GPU + CUDA 用于加速训练

---

*Built with PyTorch · Gradio · Transfer Learning · 2026*
