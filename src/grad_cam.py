"""
Grad-CAM 可视化 — 模型可解释性
"""
import os
import cv2
import numpy as np
import matplotlib.pyplot as plt

import torch
import torch.nn.functional as F
from torchvision import transforms
from PIL import Image

from model import create_model
from utils import get_device, NUM_CLASSES, FRUIT_CLASSES, IMG_SIZE

RESULTS_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "results")
os.makedirs(RESULTS_DIR, exist_ok=True)


class GradCAM:
    """
    Grad-CAM 实现 — 可视化模型关注的区域
    """
    def __init__(self, model, target_layer):
        self.model = model
        self.target_layer = target_layer
        self.gradients = None
        self.activations = None

        # 注册 hook
        target_layer.register_forward_hook(self._forward_hook)
        target_layer.register_full_backward_hook(self._backward_hook)

    def _forward_hook(self, module, input, output):
        self.activations = output.detach()

    def _backward_hook(self, module, grad_input, grad_output):
        self.gradients = grad_output[0].detach()

    def generate(self, input_tensor, target_class=None):
        """
        生成 Grad-CAM 热力图
        """
        self.model.eval()
        output = self.model(input_tensor)

        if target_class is None:
            target_class = output.argmax(dim=1).item()

        self.model.zero_grad()
        one_hot = torch.zeros_like(output)
        one_hot[0, target_class] = 1
        output.backward(gradient=one_hot, retain_graph=True)

        # 计算权重
        pooled_gradients = torch.mean(self.gradients, dim=[2, 3], keepdim=True)
        cam = torch.sum(pooled_gradients * self.activations, dim=1).squeeze().cpu().numpy()

        # ReLU
        cam = np.maximum(cam, 0)

        # 归一化
        cam = cam - cam.min()
        if cam.max() > 0:
            cam = cam / cam.max()

        # resize 到原图大小
        cam = cv2.resize(cam, (IMG_SIZE, IMG_SIZE))

        return cam, target_class


def get_target_layer(model, model_name: str):
    """根据模型类型获取最后一个卷积层"""
    if "mobilenet" in model_name:
        return model.features[-1]
    elif "resnet" in model_name:
        return model.layer4[-1]
    elif "efficientnet" in model_name:
        return model.features[-1]
    else:
        raise ValueError(f"不支持的模型: {model_name}")


def apply_grad_cam(model_path: str, image_path: str, model_name: str = "mobilenetv3"):
    """
    对单张图片应用 Grad-CAM
    """
    device = get_device()

    # 加载模型
    checkpoint = torch.load(model_path, map_location=device)
    model = create_model(model_name, NUM_CLASSES).to(device)
    model.load_state_dict(checkpoint["model_state_dict"])
    print(f"[INFO] 模型加载成功: {model_name}")

    # 预处理图片
    transform = transforms.Compose([
        transforms.Resize((IMG_SIZE, IMG_SIZE)),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406],
                             std=[0.229, 0.224, 0.225]),
    ])

    img_pil = Image.open(image_path).convert("RGB")
    img_tensor = transform(img_pil).unsqueeze(0).to(device)

    # 获取目标层
    target_layer = get_target_layer(model, model_name)

    # Grad-CAM
    grad_cam = GradCAM(model, target_layer)
    cam, pred_class = grad_cam.generate(img_tensor)

    # 可视化
    img_original = img_pil.resize((IMG_SIZE, IMG_SIZE))
    img_array = np.array(img_original)

    # 叠加热力图
    heatmap = cv2.applyColorMap(np.uint8(255 * cam), cv2.COLORMAP_JET)
    heatmap = cv2.cvtColor(heatmap, cv2.COLOR_BGR2RGB)
    superimposed = cv2.addWeighted(img_array, 0.6, heatmap, 0.4, 0)

    # 绘图
    fig, axes = plt.subplots(1, 3, figsize=(16, 5))

    axes[0].imshow(img_array)
    axes[0].set_title("原始图片", fontsize=14, fontweight="bold")
    axes[0].axis("off")

    axes[1].imshow(cam, cmap="jet")
    axes[1].set_title("Grad-CAM 热力图", fontsize=14, fontweight="bold")
    axes[1].axis("off")

    axes[2].imshow(superimposed)
    axes[2].set_title(f"叠加结果 — 预测: {FRUIT_CLASSES[pred_class]}",
                      fontsize=14, fontweight="bold")
    axes[2].axis("off")

    plt.tight_layout()
    save_name = f"gradcam_{os.path.basename(image_path).split('.')[0]}.png"
    save_path = os.path.join(RESULTS_DIR, save_name)
    plt.savefig(save_path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"[INFO] Grad-CAM 结果已保存至 {save_path}")

    return pred_class


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Grad-CAM 可视化")
    parser.add_argument("--model_path", type=str, required=True, help="模型路径")
    parser.add_argument("--image", type=str, required=True, help="测试图片路径")
    parser.add_argument("--model_name", type=str, default="mobilenetv3")
    args = parser.parse_args()

    apply_grad_cam(args.model_path, args.image, args.model_name)
