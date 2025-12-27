import os
import sys
import subprocess
import ctypes

def run_cmd(cmd):
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        return result.stdout.strip(), result.stderr.strip(), result.returncode
    except Exception as e:
        return "", str(e), -1

print("================= 深度服务器环境诊断 =================\n")

# 1. 检查环境变量 (Env Check)
print("[1/5] 检查关键环境变量...")
envs = ["NVIDIA_VISIBLE_DEVICES", "NVIDIA_DRIVER_CAPABILITIES", "VK_ICD_FILENAMES", "DISPLAY"]
for key in envs:
    val = os.environ.get(key, "❌ 未设置")
    print(f"  - {key}: {val}")

if "all" not in os.environ.get("NVIDIA_DRIVER_CAPABILITIES", ""):
    print("  ⚠️ 警告: 缺少图形能力，请执行 export NVIDIA_DRIVER_CAPABILITIES=all")

# 2. 检查 NVIDIA 驱动 (SMI Check)
print("\n[2/5] 检查 GPU 驱动状态...")
out, err, code = run_cmd("nvidia-smi -L")
if code == 0:
    print(f"  ✅ 发现 GPU:\n{out}")
else:
    print(f"  ❌ nvidia-smi 失败: {err}")

# 3. 检查 Vulkan 支持 (Vulkan Check)
print("\n[3/5] 检查 Vulkan 图形驱动...")
out, err, code = run_cmd("vulkaninfo --summary")
if code == 0:
    print("  ✅ Vulkan 基础信息获取成功")
    # 检查是否有 llvmpipe (这是 CPU 软渲染，意味着 GPU 没挂上)
    if "llvmpipe" in out:
        print("  ❌ 致命错误: 检测到 'llvmpipe' (CPU渲染)！Isaac Sim 无法使用显卡运行 Vulkan。")
        print("     -> 你的容器可能缺少 libnvidia-gl 库，或者 NVIDIA_DRIVER_CAPABILITIES 没生效。")
    elif "NVIDIA" in out:
        print("  ✅ 检测到 NVIDIA Vulkan 设备")
    else:
        print(f"  ⚠️ 未知 Vulkan 设备:\n{out}")
else:
    print("  ❌ 无法运行 vulkaninfo。如果是 'not found'，请运行: apt-get update && apt-get install -y vulkan-tools")
    print(f"  错误详情: {err}")

# 4. 检查 CUDA-OpenGL/Vulkan 互操作性
print("\n[4/5] 模拟加载图形库...")
try:
    # 尝试加载 EGL (Headless 渲染的核心)
    ctypes.CDLL("libEGL.so.1")
    print("  ✅ libEGL.so.1 加载成功")
except Exception as e:
    print(f"  ❌ libEGL 加载失败: {e}")

# 5. 检查 Isaac Sim 缓存锁
print("\n[5/5] 检查潜在的死锁文件...")
cache_lock = os.path.expanduser("~/.nvidia-omniverse/logs/Kit/Isaac-Sim/4.1/kit.lock")
if os.path.exists(cache_lock):
    print(f"  ⚠️ 发现锁文件: {cache_lock}")
    print("     这可能会导致 'Disabling key-value database' 警告。建议删除它。")
else:
    print("  ✅ 未发现残留锁文件")

print("\n================= 诊断结束 =================")