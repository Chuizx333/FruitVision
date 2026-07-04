"""
Gradio Web 应用 — 水果检测系统交互界面
支持：图片上传检测 + 实时摄像头检测 + Top-3 置信度
"""
import os
import sys
import json
import numpy as np
import cv2

import torch
import torch.nn.functional as F
from torchvision import transforms
from PIL import Image, ImageDraw, ImageFont

# 添加 src 到路径
sys.path.insert(0, os.path.dirname(__file__))

from model import create_model
from utils import (
    get_device, FRUIT_CLASSES, FRUIT_CLASSES_EN,
    NUM_CLASSES, IMG_SIZE
)

# -------------------- 配置 --------------------
MODELS_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "models")
# 自动选择最佳模型
MODEL_PATH = None
for f in sorted(os.listdir(MODELS_DIR), reverse=True):
    if f.endswith(".pth"):
        MODEL_PATH = os.path.join(MODELS_DIR, f)
        break

if MODEL_PATH is None:
    raise FileNotFoundError(f"未在 {MODELS_DIR} 中找到模型文件！请先运行训练脚本。")

DEVICE = get_device()
MODEL_NAME = "mobilenetv3"

# 加载模型
print(f"[INFO] 加载模型: {MODEL_PATH}")
checkpoint = torch.load(MODEL_PATH, map_location=DEVICE)
if "model_name" in checkpoint:
    MODEL_NAME = checkpoint["model_name"]
model = create_model(MODEL_NAME, NUM_CLASSES).to(DEVICE)
model.load_state_dict(checkpoint["model_state_dict"])
model.eval()
print(f"[INFO] 模型加载完成 | 设备: {DEVICE} | 模型: {MODEL_NAME}")

# 图片预处理
TRANSFORM = transforms.Compose([
    transforms.Resize((IMG_SIZE, IMG_SIZE)),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406],
                         std=[0.229, 0.224, 0.225]),
])

# 颜色方案 — 现代扁平风格
COLORS = [
    "#FF6B6B", "#4ECDC4", "#45B7D1", "#96CEB4", "#FFEAA7",
    "#DDA0DD", "#98D8C8", "#F7DC6F", "#BB8FCE", "#85C1E9",
    "#F8C471", "#82E0AA", "#F1948A", "#AED6F1", "#D7BDE2"
]


def predict_image(image: np.ndarray):
    """
    对上传的图片进行预测，返回 Top-3 结果
    """
    if image is None:
        return None, None, None

    # Gradio gr.Image(type="numpy") 直接返回 RGB 格式，无需转换
    if len(image.shape) == 3 and image.shape[2] == 3:
        image_rgb = image  # 已经是 RGB，不要做 BGR→RGB！
    else:
        image_rgb = image

    pil_image = Image.fromarray(image_rgb)
    img_tensor = TRANSFORM(pil_image).unsqueeze(0).to(DEVICE)

    with torch.no_grad():
        outputs = model(img_tensor)
        probs = F.softmax(outputs, dim=1)[0]

    # Top-3
    top3_probs, top3_indices = torch.topk(probs, 3)

    results = []
    for i in range(3):
        idx = top3_indices[i].item()
        prob = top3_probs[i].item() * 100
        results.append({
            "rank": i + 1,
            "fruit": FRUIT_CLASSES[idx],
            "fruit_en": FRUIT_CLASSES_EN[idx],
            "confidence": round(prob, 2),
            "color": COLORS[idx],
        })

    # 生成结果可视化（纯对比柱状图，不含原图）
    result_img = draw_results(results)

    # 格式化文本输出
    text_output = "🍎 **水果检测结果**\n\n"
    for r in results:
        bar = "█" * int(r["confidence"] / 5) + "░" * (20 - int(r["confidence"] / 5))
        text_output += f"**{r['rank']}. {r['fruit']}** ({r['fruit_en']})\n"
        text_output += f"   `{bar}` **{r['confidence']:.1f}%**\n\n"

    return result_img, text_output, results


# -------------------- 中文字体加载 --------------------
def _get_font(size: int) -> ImageFont.FreeTypeFont:
    """加载中文字体，按优先级查找"""
    font_paths = [
        "C:/Windows/Fonts/msyh.ttc",       # 微软雅黑
        "C:/Windows/Fonts/simhei.ttf",     # 黑体
        "C:/Windows/Fonts/simsun.ttc",     # 宋体
        "C:/Windows/Fonts/msyhbd.ttc",     # 微软雅黑粗体
    ]
    for fp in font_paths:
        if os.path.exists(fp):
            try:
                return ImageFont.truetype(fp, size)
            except Exception:
                continue
    # 回退到 PIL 默认字体
    return ImageFont.load_default()


def _setup_matplotlib_chinese():
    """配置 matplotlib 中文支持"""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    # 尝试加载系统中文字体
    for font_name in ["Microsoft YaHei", "SimHei", "WenQuanYi Micro Hei", "Noto Sans SC"]:
        try:
            plt.rcParams["font.sans-serif"] = [font_name, "DejaVu Sans"]
            plt.rcParams["axes.unicode_minus"] = False
            # 验证字体是否可用
            fig, _ = plt.subplots(figsize=(1, 1))
            fig.text(0.5, 0.5, "中文测试", fontfamily=font_name)
            plt.close(fig)
            return
        except Exception:
            continue


def draw_results(results: list) -> np.ndarray:
    """生成纯 Top-3 对比柱状图（含中文）"""
    import matplotlib.pyplot as plt

    _setup_matplotlib_chinese()

    names = [f"{r['fruit']} ({r['fruit_en']})" for r in results]
    confs = [r["confidence"] for r in results]
    colors = [r["color"] for r in results]

    fig, ax = plt.subplots(figsize=(10, 5), facecolor="white")
    bars = ax.barh(names[::-1], confs[::-1], height=0.5,
                   color=colors[::-1], edgecolor="white", linewidth=1.5)

    # 在柱末端标注百分比
    for bar, conf in zip(bars, confs[::-1]):
        ax.text(bar.get_width() + 1, bar.get_y() + bar.get_height() / 2,
                f"{conf:.1f}%", va="center", fontsize=18, fontweight="bold",
                color="#333")

    ax.set_xlim(0, max(confs) + 15)
    ax.set_xlabel("Confidence (%)", fontsize=14, fontweight="bold", color="#555")
    ax.set_title("FruitVision 检测结果 Top-3", fontsize=22, fontweight="bold",
                 color="#222", pad=16)
    ax.tick_params(axis="y", labelsize=16, colors="#333")
    ax.tick_params(axis="x", labelsize=12, colors="#888")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#ddd")
    ax.spines["bottom"].set_color("#ddd")
    ax.set_facecolor("#fafafa")
    fig.tight_layout()

    # 转为 RGB numpy 数组
    fig.canvas.draw()
    buf = fig.canvas.buffer_rgba()
    img = np.asarray(buf)[:, :, :3]
    plt.close(fig)
    return img


def webcam_predict(frame: np.ndarray):
    """实时摄像头预测"""
    if frame is None:
        return frame

    image_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    pil_image = Image.fromarray(image_rgb)
    img_tensor = TRANSFORM(pil_image).unsqueeze(0).to(DEVICE)

    with torch.no_grad():
        outputs = model(img_tensor)
        probs = F.softmax(outputs, dim=1)[0]

    top_prob, top_idx = torch.max(probs, dim=0)
    fruit_name = FRUIT_CLASSES[top_idx.item()]
    conf = top_prob.item() * 100

    # 在画面上叠加预测信息
    h, w = frame.shape[:2]
    overlay = frame.copy()

    # 顶部半透明条
    cv2.rectangle(overlay, (0, 0), (w, 70), (26, 26, 46), -1)
    frame = cv2.addWeighted(overlay, 0.7, frame, 0.3, 0)

    # 文字
    text = f"{fruit_name} ({conf:.1f}%)"
    cv2.putText(frame, text, (20, 48), cv2.FONT_HERSHEY_DUPLEX,
                1.2, (255, 255, 255), 2, cv2.LINE_AA)

    return frame


# -------------------- Gradio 界面 --------------------
import gradio as gr


def build_interface():
    """构建 Gradio 高级界面"""

    custom_css = """
    :root {
        --primary: #4ECDC4;
        --bg: #ffffff;
        --card: #f8f9fa;
        --text: #222222;
        --accent: #FF6B6B;
    }
    body, .gradio-container {
        background: #f5f6f8 !important;
        font-family: 'Inter', 'Segoe UI', 'PingFang SC', 'Microsoft YaHei', sans-serif !important;
    }
    .main-header {
        text-align: center;
        padding: 2rem 0 0.5rem 0;
    }
    .main-header h1 {
        font-size: 2.8rem;
        font-weight: 800;
        background: linear-gradient(135deg, #4ECDC4, #45B7D1, #96CEB4);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.3rem;
    }
    .main-header p {
        color: #555;
        font-size: 1.1rem;
    }
    .fruit-tag {
        display: inline-block;
        padding: 4px 12px;
        margin: 3px;
        border-radius: 20px;
        font-size: 0.85rem;
        font-weight: 500;
    }
    footer {
        text-align: center;
        padding: 1.5rem;
        color: #999;
        font-size: 0.85rem;
    }
    /* 确保 Markdown 文字清晰可见 */
    .prose, .md, [data-testid="markdown"] {
        color: #222 !important;
    }
    /* 输入标签清晰 */
    label, .label-text {
        color: #333 !important;
        font-weight: 500 !important;
    }
    """

    # 水果对应 emoji（与 FRUIT_CLASSES 字母序对齐）
    FRUIT_EMOJI = ["🍎","🍌","🫐","🍒","🐉","🍇","🥝","🍋","🥭","🍊","🍑","🍐","🍍","🍓","🍉"]

    fruit_tags_html = '<div style="text-align:center;padding:0.5rem 0 1.5rem;">'
    for i, (name, color) in enumerate(zip(FRUIT_CLASSES, COLORS)):
        emoji = FRUIT_EMOJI[i] if i < len(FRUIT_EMOJI) else "🍎"
        fruit_tags_html += f'<span class="fruit-tag" style="background:{color}22;color:{color};border:1px solid {color}44;">{emoji} {name}</span>'
    fruit_tags_html += '</div>'

    with gr.Blocks(
        css=custom_css,
        theme=gr.themes.Soft(
            primary_hue="emerald",
            secondary_hue="teal",
            neutral_hue="gray",
        ),
        title="🍎 FruitVision — 智能水果检测系统",
    ) as demo:

        # Header
        gr.HTML(f"""
        <div class="main-header">
            <h1>🍎 FruitVision</h1>
            <p>基于深度学习的智能水果检测系统 · 支持 15 种日常水果实时识别</p>
            {fruit_tags_html}
        </div>
        """)

        with gr.Tabs():
            # Tab 1: 图片检测
            with gr.TabItem("📷 图片检测"):
                with gr.Row():
                    with gr.Column(scale=3):
                        input_image = gr.Image(
                            label="上传水果图片",
                            type="numpy",
                            image_mode="RGB",
                            height=400,
                        )
                        gr.Examples(
                            examples=[],
                            inputs=input_image,
                            label="示例图片",
                        )
                    with gr.Column(scale=2):
                        output_image = gr.Image(
                            label="检测结果可视化",
                            type="numpy",
                            height=400,
                        )
                        output_text = gr.Markdown(
                            "👆 请上传一张水果图片开始检测",
                            label="检测结果",
                        )

                detect_btn = gr.Button(
                    "🔍 开始检测",
                    variant="primary",
                    size="lg",
                )
                detect_btn.click(
                    fn=predict_image,
                    inputs=[input_image],
                    outputs=[output_image, output_text],
                )

            # Tab 2: 实时摄像头
            with gr.TabItem("🎥 实时摄像头检测"):
                gr.Markdown("""
                ### 🎥 实时水果检测
                点击下方按钮启动摄像头，将水果置于镜头前即可实时识别。
                系统会实时显示预测结果和置信度。
                """)
                webcam_input = gr.Image(
                    label="摄像头画面",
                    type="numpy",
                    sources=["webcam"],
                    streaming=True,
                    height=480,
                )
                webcam_input.stream(
                    fn=webcam_predict,
                    inputs=[webcam_input],
                    outputs=[webcam_input],
                    time_limit=60,
                )

            # Tab 3: 系统信息
            with gr.TabItem("ℹ️ 系统信息"):
                model_info = f"""
                ### 🤖 模型信息

                | 属性 | 值 |
                |------|-----|
                | **模型架构** | `{MODEL_NAME.upper()}` |
                | **分类类别** | {NUM_CLASSES} 种水果 |
                | **输入尺寸** | {IMG_SIZE}×{IMG_SIZE} |
                | **运行设备** | `{DEVICE}` |
                | **框架** | PyTorch + Gradio |

                ### 🍎 支持的 15 种水果
                """
                for i, (cn, en) in enumerate(zip(FRUIT_CLASSES, FRUIT_CLASSES_EN)):
                    model_info += f"- **{cn}** ({en})\n"

                model_info += f"""
                ### 📊 技术特点

                - ✅ 迁移学习 (ImageNet 预训练)
                - ✅ 多模型对比 (MobileNetV3 / ResNet50 / EfficientNet)
                - ✅ 数据增强 Pipeline
                - ✅ Grad-CAM 可解释性
                - ✅ 实时摄像头检测
                - ✅ Top-3 置信度输出

                ### 🛠️ 技术栈

                `PyTorch` `Gradio` `OpenCV` `MobileNetV3` `ResNet50` `EfficientNet` `Grad-CAM`
                """

                gr.Markdown(model_info)

        # Footer
        gr.HTML("""
        <footer>
            <p>🍎 FruitVision — 机器学习大作业 · 水果检测系统 · 2026</p>
            <p>Built with PyTorch · Gradio · Transfer Learning</p>
        </footer>
        """)

    return demo


if __name__ == "__main__":
    demo = build_interface()
    demo.launch(
        server_name="0.0.0.0",
        server_port=7862,
        share=False,
        show_error=True,
    )
