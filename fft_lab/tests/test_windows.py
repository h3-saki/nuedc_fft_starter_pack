import numpy as np
import matplotlib
matplotlib.use("Qt5Agg")
import matplotlib.pyplot as plt
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import metrics
import windows
import signals

def get_db_spectrum(windows: np.ndarray,oversample=128) -> np.ndarray: #获得窗函数dB谱
    linear_spectrum = np.fft.fftshift(np.fft.fft(windows, len(windows)*oversample))
    dB_spectrum = 20 * np.log10(np.maximum(linear_spectrum / np.max(linear_spectrum), 1e-300)) #转化为dB谱
    return dB_spectrum

def measure_mainlobe_scale(db_spectrum: np.ndarray) -> float:#测量主瓣-3db宽度
    db_spectrum_negative = db_spectrum[:len(db_spectrum) // 2]#负频率幅度谱
    db_spectrum_positive = db_spectrum[len(db_spectrum) // 2:]#正频率幅度谱
    negative_index = 0
    positive_index = 0
    delta_min = 0
    #找到dB谱正半轴和负半轴的-3dB索引
    for i in range(db_spectrum_positive):
        delta_i = np.abs(db_spectrum_positive[i] + 3)  
        if delta_min > delta_i:
            delta_min = delta_i
            positive_index = i
    delta_min = 0
    for j in range(db_spectrum_negative):
        delta_j = np.abs(db_spectrum_negative[j] + 3)
        if delta_min > delta_j:
            delta_min = delta_j
            negative_index = j

    #计算-3dB宽度
    negative_width = len(db_spectrum_negative) - negative_index
    positive_width = positive_index
    total_width = negative_width + positive_width #求正负平均
    return total_width

def measure_sidelobe_scale(db_spectrum: np.ndarray) -> float:#测量旁瓣衰减
    #分成正负频率幅度谱
    db_spectrum_negative = db_spectrum[:len(db_spectrum) // 2]
    db_spectrum_positive = db_spectrum[len(db_spectrum) // 2:]
    diff_positive = np.zeros(len(db_spectrum_positive) - 1)
    diff_negative = np.zeros(len(db_spectrum_negative) - 1)
    #计算一阶差分
    for i in range(len(db_spectrum_positive) - 1):
        diff_positive[i] = db_spectrum_positive[i+1] - db_spectrum_positive[i]
    
    for i in range(len(db_spectrum_negative) - 1):
        diff_negative[i] = db_spectrum_negative[i+1] - db_spectrum_negative[i]

    sidelobe_index_positive = 0
    sidelobe_index_negative = 0
    #找到差分变号点（第一零点)
    for i in range(len(diff_positive)):
        if diff_positive[i] * diff_positive[i+1] <= 0:
            sidelobe_index_positive = i + 1
            break
    for i in range(len(diff_negative) - 1, 0, -1):
        if diff_negative[i] * diff_negative[i-1] <= 0:
            sidelobe_index_negative = i - 1

    #判断旁瓣最大幅值
    sidelobe_max_amp_positive = np.max(db_spectrum_positive[sidelobe_index_positive:])
    sidelobe_max_amp_negative = np.max(db_spectrum_negative[sidelobe_index_negative])



