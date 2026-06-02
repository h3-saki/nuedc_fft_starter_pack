import numpy as np
#1.标量估计误差统计
def rmse( #均方根误差
    estimates: np.ndarray,
    truth: float | np.ndarray 
) -> float:
    return float(np.sqrt(np.mean((estimates - truth) ** 2)))

def mae( #平均绝对误差
    estimates: np.ndarray,
    truth: float | np.ndarray
) -> float:
    return float(np.mean(np.abs(estimates - truth)))

def bias(
    estimates: np.ndarray,
    truth: float | np.ndarray
) -> float:
    return float(np.mean(estimates - truth))

def std_dev(#标准差
    estimates: np.ndarray
) -> float:
    return float(np.std(estimates, ddof=1))

def reltave_error_pct(#相对误差百分比
    estimates: np.ndarray,
    truth: float
) -> np.ndarray:
    return np.abs(estimates - truth) / np.abs(truth) * 100.0

def max_abs_error(#最大绝对误差
    estimates: np.ndarray,
    truth: float
) -> float:
    return np.max(np.abs(estimates - truth))


#2.波形误差估计统计
def signal_rmse(#两路信号的均方根误差
    sig_est: np.ndarray,
    sig_true: np.ndarray
) -> float:
    return np.sqrt(np.mean((sig_est - sig_true) ** 2))

def signal_correlation(#信号的皮尔逊相关系数
    sig_est: np.ndarray,
    sig_true: np.ndarray
) -> float:
    return np.corrcoef(sig_est, sig_true)[0, 1]

def signal_nmse_db(#归一化均方误差(dB)
    sig_est: np.ndarray,
    sig_true: np.ndarray
) -> float:
    mse = np.mean((sig_est - sig_true) ** 2)
    power = np.mean(sig_true ** 2)
    return 10.0 * np.log10(mse / power) if power > 0 else -np.inf

#3.辅助工具函数
def compute_snr(#计算信噪比
    sig_est: np.ndarray,
    sig_clean: np.ndarray
) -> float:
    noise = sig_est - sig_clean
    p_noise = np.mean(noise ** 2)
    p_signal = np.mean(sig_clean ** 2)
    return 10 * np.log10(p_signal / p_noise) if p_noise > 0 else np.inf

def estimate_noise_floor(#计算噪声底
    spectrum: np.ndarray,
    signal_bins: list[int]
) -> float:
    mask = np.ones(len(spectrum), dtype=bool)
    for b in signal_bins:
        mask[max(0, b-3): min(len(spectrum), b+4)] = False
    return float(np.mean(spectrum[mask])) if np.any(mask) else 0.0
