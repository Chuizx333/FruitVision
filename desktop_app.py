"""
FruitVision 桌面应用 — 独立原生窗口启动器
- 后台启动 Gradio 服务器
- 使用 pywebview 创建原生 Windows 窗口嵌入界面
- 不依赖系统浏览器，完全独立的桌面应用体验
"""
import os
import sys
import time
import threading

# 确保能找到 src 模块
SRC_DIR = os.path.join(os.path.dirname(__file__), "src")
sys.path.insert(0, SRC_DIR)


# ---------- PyInstaller 资源路径兼容 ----------
def resource_path(relative_path):
    """获取资源绝对路径（兼容 PyInstaller 打包后的 _MEIPASS 路径）"""
    if hasattr(sys, '_MEIPASS'):
        return os.path.join(sys._MEIPASS, relative_path)
    return os.path.join(os.path.dirname(__file__), relative_path)


# ---------- 窗口配置 ----------
WINDOW_TITLE = "🍎 FruitVision — 智能水果检测系统"
WINDOW_WIDTH = 1280
WINDOW_HEIGHT = 860
SERVER_PORT = 7862
SERVER_URL = f"http://127.0.0.1:{SERVER_PORT}"


def start_gradio_server():
    """后台线程：启动 Gradio Web 服务器"""
    from app import build_interface
    demo = build_interface()
    demo.launch(
        server_name="127.0.0.1",
        server_port=SERVER_PORT,
        share=False,
        inbrowser=False,      # 不打开浏览器，我们用原生窗口
        show_error=True,
        quiet=True,
    )


def wait_for_server(url: str, timeout: int = 60):
    """
    轮询等待服务器就绪
    返回 True 表示成功连接，False 表示超时
    """
    import urllib.request

    print("  ⏳ 等待 AI 模型加载与服务器启动...")
    for i in range(timeout * 2):  # 每 0.5 秒检查一次
        try:
            urllib.request.urlopen(url, timeout=1)
            print(f"  ✅ 服务器已就绪 → {url}")
            return True
        except Exception:
            if i == 0:
                pass  # 第一次失败是正常的，模型正在加载
            elif i % 4 == 0:
                print(f"  ... 仍在加载中 ({i * 0.5:.0f}s)")
            time.sleep(0.5)

    print(f"  ❌ 服务器启动超时（等待了 {timeout} 秒）！")
    return False


def main():
    """主入口：启动服务器 → 创建原生窗口"""
    print("=" * 58)
    print("  🍎  FruitVision — 智能水果检测系统")
    print("  基于深度学习 · MobileNetV3 · 15 种水果实时识别")
    print("=" * 58)
    print()
    print("  📦 正在初始化桌面应用...")
    print()

    # ---- 第 1 步：后台启动 Gradio 服务器 ----
    server_thread = threading.Thread(target=start_gradio_server, daemon=True)
    server_thread.start()

    # ---- 第 2 步：等待服务器就绪 ----
    if not wait_for_server(SERVER_URL, timeout=90):
        print()
        print("  请检查以下问题：")
        print("    1. models/ 目录下是否有 .pth 模型文件")
        print("    2. 端口 7862 是否被其他程序占用")
        print("    3. PyTorch 及相关依赖是否完整安装")
        sys.exit(1)

    # ---- 第 3 步：创建原生桌面窗口 ----
    print()
    print("  🪟 正在创建桌面窗口...")
    print()

    import webview

    # 创建独立原生窗口（Windows 11 使用 Edge WebView2 引擎）
    window = webview.create_window(
        title=WINDOW_TITLE,
        url=SERVER_URL,
        width=WINDOW_WIDTH,
        height=WINDOW_HEIGHT,
        min_size=(900, 600),
        resizable=True,
        fullscreen=False,
        confirm_close=True,       # 关闭前弹出确认对话框
        text_select=True,         # 允许选中文字
    )

    # 启动窗口事件循环（阻塞直到用户关闭窗口）
    # edgechromium: 使用系统自带的 Edge WebView2，无需额外安装
    webview.start(gui='edgechromium')

    print()
    print("  👋 应用已关闭，感谢使用 FruitVision！")
    sys.exit(0)


if __name__ == "__main__":
    main()
