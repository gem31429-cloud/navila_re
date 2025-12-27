import os
import sys
import ctypes
import site

print("========== 开始 DLL 诊断与修复 ==========")

# 1. 锁定 Conda 的 Library/bin 目录 (存放 OpenMP/MKL 的地方)
# 根据你的路径 F:\conda_env\workspace...
conda_prefix = sys.prefix
library_bin = os.path.join(conda_prefix, "Library", "bin")

print(f"Conda 库路径: {library_bin}")

if not os.path.exists(library_bin):
    print("❌ 错误: 找不到 Conda Library/bin 目录！")
else:
    # 2. 暴力方案 A: 将其加入系统 PATH (最底层修复)
    os.environ['PATH'] = library_bin + os.pathsep + os.environ['PATH']
    print("✅ 已将 Conda bin 加入临时环境变量 PATH")

    # 3. 暴力方案 B: 使用 Python 3.8+ 的 add_dll_directory
    try:
        os.add_dll_directory(library_bin)
        print("✅ 已添加 DLL 搜索目录 (add_dll_directory)")
    except Exception as e:
        print(f"⚠️ 添加 DLL 目录失败: {e}")

    # 4. 暴力方案 C: 直接预加载关键 DLL
    # 这是解决 WinError 126 的终极杀手锏
    dlls_to_inject = [
        "libiomp5md.dll",  # OpenMP 核心
        "mkl_core.dll",  # MKL 核心
        "mkl_intel_thread.dll",
        "mkl_def.dll"
    ]

    for dll_name in dlls_to_inject:
        dll_path = os.path.join(library_bin, dll_name)
        if os.path.exists(dll_path):
            try:
                ctypes.CDLL(dll_path)
                print(f"💉 强制注入成功: {dll_name}")
            except Exception as e:
                print(f"⚠️ 注入尝试失败 {dll_name}: {e}")
        else:
            print(f"⚠️ 文件缺失 (可能不影响): {dll_name}")

print("\n========== 尝试加载 Torch ==========")
try:
    import torch

    print(f"🎉🎉🎉 Torch 加载成功！版本: {torch.__version__}")
    print(f"CUDA 可用性: {torch.cuda.is_available()}")
except Exception as e:
    print(f"❌ 依然失败: {e}")
    # 打印 fbgemm 的真实位置，帮助排查
    try:
        import torch

        fbgemm_path = os.path.join(os.path.dirname(torch.__file__), 'lib', 'fbgemm.dll')
        print(f"fbgemm.dll 应该在这里: {fbgemm_path}")
        print(f"文件是否存在: {os.path.exists(fbgemm_path)}")
    except:
        pass

print("========================================")