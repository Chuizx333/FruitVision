# 🍎 FruitVision — 智能水果检测系统

基于深度学习迁移学习的 15 种水果实时识别系统。

**机器学习大作业 · 2024 级 · 2026 年 7 月**

---

## 📋 项目简介

FruitVision 是一个端到端的智能水果检测系统，支持对 **15 种常见水果** 进行自动分类识别。项目覆盖了从数据采集、模型训练、评估可视化到桌面应用打包的完整流程。

### 支持的水果类别

🍎 苹果 · 🍌 香蕉 · 🫐 蓝莓 · 🍒 樱桃 · 🐉 火龙果 · 🍇 葡萄 · 🥝 猕猴桃 · 🍋 柠檬 · 🥭 芒果 · 🍊 橙子 · 🍑 桃子 · 🍐 梨 · 🍍 菠萝 · 🍓 草莓 · 🍉 西瓜

---

## 🏗️ 项目结构

```
fruit-detection-system/
├── src/                          # 核心源码
│   ├── model.py                  # 模型定义 (MobileNetV3/ResNet50/EfficientNet)
│   ├── train.py                  # 训练脚本 (两阶段训练/早停/超参搜索)
│   ├── evaluate.py               # 模型评估 (混淆矩阵/分类报告)
│   ├── grad_cam.py               # Grad-CAM 可解释性可视化
│   ├── app.py                    # Gradio Web 交互界面
│   └── utils.py                  # 工具函数 (数据加载/增强/MixUp)
├── dataset/                      # 数据集
│   ├── fruits/                   # 15 类水果图片 (~1000 张)
│   ├── download_fruits360.py     # Kaggle 数据集下载
│   ├── scrape_web_images.py      # 搜索引擎图片爬虫
│   ├── quick_download.py         # Bing 快速下载
│   └── organize_data.py          # 数据清洗/去重/均衡
├── models/                       # 训练好的模型权重
│   └── mobilenetv3_*.pth         # MobileNetV3 (87.5% 测试准确率)
├── desktop_app.py                # 桌面应用启动器 (pywebview)
├── FruitVision.spec              # PyInstaller 打包配置
├── requirements.txt              # Python 依赖
└── README.md
```

---

## 🚀 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 启动 Web 应用

```bash
python src/app.py
```

浏览器访问 `http://127.0.0.1:7862`，支持图片上传检测和实时摄像头检测。

### 3. 启动桌面应用

```bash
python desktop_app.py
```

以独立原生窗口运行（Windows 11 Edge WebView2）。

### 4. 打包为 .exe

```bash
pyinstaller FruitVision.spec --clean --noconfirm
```

生成的 `dist/FruitVision.exe` 可独立运行，无需安装 Python。

---

## 🧠 技术方案

| 层级 | 技术栈 |
|------|--------|
| **数据层** | Kaggle Fruits-360 + Bing + DuckDuckGo 多源采集，Pillow/OpenCV 清洗 |
| **模型层** | PyTorch + torchvision，MobileNetV3 迁移学习 (ImageNet 预训练) |
| **训练优化** | MixUp + Label Smoothing + 两阶段训练 + ReduceLROnPlateau + 早停 |
| **应用层** | Gradio 4.x Web 服务 + pywebview 6.x 原生窗口 + PyInstaller 打包 |

---

## 📊 模型性能

| 指标 | 值 |
|------|-----|
| 模型架构 | MobileNetV3-Large |
| 参数量 | 4.2M |
| 测试准确率 | **87.5%** |
| Macro F1-Score | **0.8745** |
| 输入尺寸 | 224×224 |

---

## 🛠️ 环境要求

- Python >= 3.10
- PyTorch >= 2.0
- Gradio >= 4.0
- 详见 `requirements.txt`

---

## 📄 License

MIT License · 仅供学习交流使用
