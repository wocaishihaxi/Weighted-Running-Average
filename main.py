import random
import matplotlib.pyplot as plt

# ---------- 参数 ----------
alpha_min = 0.00025 # 0.001 三个月正常 # 0.00025
total_steps = 1000*4*6 # 8000
error_rate_max = 5    # 误差率

# 存储
data = []
avg_direct = []
avg_weighted_running = []
Error_abs = []

cum_sum = 0.0
M = None

WINDOW = 30   # 只看最近 60 个采样点

spike_len = 0

plt.figure()

# ---------- 逐点生成 + 逐点更新 ----------
for i in range(1, total_steps + 1):

    # 模拟数据（你之后可以换成阶跃 / 漂移）
    #x = random.uniform(0.14, 0.34)

    if spike_len > 0:
        x = random.uniform(3, 5)
        spike_len -= 1
    else:
        if random.random() < 0.01:
            spike_len = random.randint(3, 6)  # 连续 30~60 分钟
            x = random.uniform(3, 5)
        else:
            x = random.uniform(0.7, 1.5)

    data.append(x)

    # 直接累计平均
    cum_sum += x
    avg_d = cum_sum / i
    avg_direct.append(avg_d)

    # 动态 alpha 加权运行平均
    alpha = max(1 / i, alpha_min)
    if i == 1:
        M = x
    else:
        M = alpha * x + (1 - alpha) * M
    avg_weighted_running.append(M)

    # 每 10 个点刷新一次图（方便观察“变化过程”）
    if i % 10 == 0:
        #plt.clf()
        plt.cla()

        window_data = data[-WINDOW:]
        window_direct = avg_direct[-WINDOW:]
        window_weighted = avg_weighted_running[-WINDOW:]
        
        x_axis = range(len(window_data))

        plt.plot(x_axis, window_data, label="Raw (10-min)")
        plt.plot(x_axis, window_direct, label="Direct cumulative avg")
        plt.plot(x_axis, window_weighted, label="Weighted running avg")

        latest_raw = window_data[-1]
        latest_direct = window_direct[-1]
        latest_weighted = window_weighted[-1]
        latest_errorads = abs(latest_weighted-latest_direct)
        latest_errorads_rate = latest_errorads / latest_direct * 100

        warn = " ⚠️" if latest_errorads_rate > error_rate_max else ""

        status_str = (
            f"Latest:   {latest_raw:.3f} pCi/L\n"
            f"Direct:   {latest_direct:.3f}\n"
            f"Weighted: {latest_weighted:.3f}\n"
            f"ErrorAbs: {latest_errorads:.3f} "
            f"({latest_errorads_rate:.2f}%){warn}"
        )

        status_text = plt.text(
            0.98, 0.95,
            status_str,
            transform=plt.gca().transAxes,
            ha="right",
            va="top",
            fontsize=10,
            bbox=dict(facecolor="white", alpha=0.7, edgecolor="none")
        )

        y_max = max(window_data + window_direct + window_weighted)
        #plt.ylim(0.0, max(0.8, y_max * 1.2))
        plt.ylim(0.0, max(0.8, y_max * 1.5))

        #plt.ylim(0.0, 1)
        plt.legend(loc="upper left")

        plt.title(f"Step {i} | α={alpha:.6f}")
        plt.xlabel("Recent samples (10 min each)")
        plt.ylabel("Radon value (pCi/L)")
        plt.legend()
        plt.grid(True)
        plt.pause(0.2)

        if latest_errorads_rate > error_rate_max:
            print(f"⚠️ Error rate exceeded {error_rate_max:.1f}%, paused for inspection")
            plt.pause(0.1)            # 刷新图
            input("Paused. Press Enter to continue...")




plt.show()
