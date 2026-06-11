import numpy as np
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import window_sidelobe

"""频谱bin检索模块"""

def get_db_spectrum(spectrum: np.ndarray) -> np.ndarray: #获得窗函数dB谱
    dB_spectrum = 20 * np.log10(np.maximum(np.abs(spectrum) / np.max(spectrum), 1e-300)) #转化为dB谱
    return dB_spectrum

def estimate_noise_floor(
        spectrum: np.ndarray, #信号功率谱
        k = 2.0, #σ裁剪系数
        ) -> float:
    #中位数估计法
    mu_init = np.median(spectrum) / np.log(2)
    #noice_floor = np.mean(spectrum[mask_init])
    noice_floor = mu_init
    noice_floor_db = 20 * np.log10(np.abs(np.maximum(noice_floor / np.max(spectrum), 1e-300)))
    return float(noice_floor_db)


def find_peaks_above_noise(
        spectrum: np.ndarray,  #过滤频谱峰值,要求线性谱
        margin_dB=6.0 #大于噪声底x dB才会判定为有效峰值
                           ) -> list[int]:
    peaks_index = []
    noice_floor = estimate_noise_floor(spectrum)
    spectrum_db = get_db_spectrum(spectrum)
    for i in range(len(spectrum_db)-1):
        if (
        spectrum_db[i-1] <= spectrum_db[i] #找局部极大值
        and spectrum_db[i+1] <= spectrum_db[i]
        and spectrum_db[i] >= noice_floor + margin_dB #防止筛选噪声
        ):
            peaks_index.append(i)

    return peaks_index

def merge_neighboring_peaks(
        window_type: str, #窗函数类型
        spectrum_db: np.ndarray, #幅度谱
        peaks_index: list[int], #局部极大值列表
        threshold=6.0, #增益,默认超过包络线多少的会被认为是有效信号
        ) -> list[int]:
    
    #寻找最大频谱峰值
    max_peak_index = 0
    for i in range(len(peaks_index)):
        if spectrum_db[peaks_index[max_peak_index]] < spectrum_db[peaks_index[i]]:
            max_peak_index = i
    peak_mask = [False for _ in range(len(peaks_index))]
    #寻找左侧有效信号
    max_sidelobe_index = peaks_index[max_peak_index]
    max_sidelobe_amplitude = spectrum_db[max_sidelobe_index] 
    peak_mask[max_peak_index] = True
    for i in range(max_peak_index, -1 , -1):
        delta = max_sidelobe_index - peaks_index[i]
        window_envlope = window_sidelobe.get_envelope(window_type=window_type,delta=delta)
        if spectrum_db[peaks_index[i]] > window_envlope + max_sidelobe_amplitude + threshold:
            peak_mask[i] = True
            if i-1 >= 0:
                for j in range(i-1, np.maximum(i-10, -1), -1):
                    delta_candidate = peaks_index[i] - peaks_index[j]
                    window_envlope_candidate = window_sidelobe.get_envelope(window_type=window_type,delta=delta_candidate)
                    if spectrum_db[peaks_index[i]] <= spectrum_db[peaks_index[j]] + window_envlope_candidate + threshold:
                        peak_mask[i] = False
                        break
            window_envlope_candidate = window_sidelobe.get_envelope(window_type=window_type,delta=2)

            #原来窗函数的旁瓣衰减小于新窗函数的旁瓣衰减,更换指标为新窗函数
            if spectrum_db[peaks_index[i]] + window_envlope_candidate > max_sidelobe_amplitude + window_envlope:
                max_sidelobe_index = peaks_index[i]
                max_sidelobe_amplitude = spectrum_db[max_sidelobe_index]
    
    #寻找右侧有效信号
    max_sidelobe_index = peaks_index[max_peak_index]
    max_sidelobe_amplitude = spectrum_db[max_sidelobe_index]  
    for i in range(max_peak_index, len(peaks_index)):
        delta = peaks_index[i] - max_sidelobe_index
        window_envlope = window_sidelobe.get_envelope(window_type=window_type,delta=delta)
        if spectrum_db[peaks_index[i]] > window_envlope + max_sidelobe_amplitude + threshold:
            peak_mask[i] = True
            if i+1 < len(peaks_index):
                for j in range(i+1, np.minimum(i+10, len(peaks_index))):
                    delta_candidate = peaks_index[j] - peaks_index[i]
                    window_envlope_candidate = window_sidelobe.get_envelope(window_type=window_type,delta=delta_candidate)
                    test1 = spectrum_db[peaks_index[j]]
                    test2 = spectrum_db[peaks_index[i]]
                    if spectrum_db[peaks_index[i]] <= spectrum_db[peaks_index[j]] + window_envlope_candidate + threshold:
                        peak_mask[i] = False
                        break
            window_envlope_candidate = window_sidelobe.get_envelope(window_type=window_type,delta=2)

            #原来窗函数的旁瓣衰减小于新窗函数的旁瓣衰减,更换指标为新窗函数
            window_envlope_compare = window_sidelobe.get_envelope(window_type=window_type,delta=delta+2)
            if spectrum_db[peaks_index[i]] + window_envlope_candidate > max_sidelobe_amplitude + window_envlope_compare:
                max_sidelobe_index = peaks_index[i]
                max_sidelobe_amplitude = spectrum_db[max_sidelobe_index]

    peaks_index_merged = []
    for i in range(len(peaks_index)):
        if peak_mask[i]:
            peaks_index_merged.append(peaks_index[i])
    return peaks_index_merged
