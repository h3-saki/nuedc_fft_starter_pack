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
        spectrum: np.ndarray, #信号幅度谱
        k = 1.5, #σ裁剪系数
        ) -> float:
    #中位数估计法
    mu_init = np.median(spectrum) / np.log(2)
    #mask_init = spectrum < mu_init * k #剔除明显信号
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

def peak_dominant_filtering( #支配滤波,用于排除假峰(假局部极大值)
        peaks_index: list[int],
        spectrum_db: np.ndarray,
        dominance_radius = 10, #寻找范围
        dominance_ratio = 10 #衰减大于10dB则不算做新信号
        ) -> list[int]:
    peaks_merged = []
    current_peak_index = 0 #当前峰值索引
    peak_mask = [False for _ in range(len(peaks_index))]
    peak_mask[current_peak_index] = True
    for i in range(1,len(peaks_index)):
        if peaks_index[i] - peaks_index[current_peak_index] <= dominance_radius:
            #检测到主瓣半径内有比自己更大的值,以该值为中心进行计算
            test1 = spectrum_db[peaks_index[i]]
            test2 = spectrum_db[peaks_index[current_peak_index]]
            
            if spectrum_db[peaks_index[i]] >= spectrum_db[peaks_index[current_peak_index]]:
                peak_mask[i] = True
                #如果后面有一个幅值差距很大的峰,则记当前谱线为假峰
                if spectrum_db[peaks_index[i]] - spectrum_db[peaks_index[current_peak_index]] >= dominance_ratio:
                    peak_mask[current_peak_index] = False
                current_peak_index = i

        else:
            peak_mask[i] = True
            current_peak_index = i

    for i in range(len(peaks_index)):
        if peak_mask[i]:
            peaks_merged.append(peaks_index[i])

    return peaks_merged

def minlobe_halfwidth_merge( #主瓣半宽合并
        peaks_index: list[int],
        spectrum_db: np.ndarray,
        radius=2 #主瓣宽度,可以通过window_sidelobe的get_window_profile方法查询
        ) -> list[int]:
    return peak_dominant_filtering(
            peaks_index=peaks_index,
            spectrum_db=spectrum_db,
            dominance_radius=radius,
            dominance_ratio=0
            )
   
def merge_neighboring_peaks(
        window_type: str, #窗函数类型
        spectrum_db: np.ndarray, #幅度谱
        peaks_index: list[int], #局部极大值列表
        ) -> list[int]:
    mainlobe_halfwidth = window_sidelobe.get_window_profile(window_type).mainlobe_half
    peaks_index_meaged_mainlobe = minlobe_halfwidth_merge(
                                    peaks_index=peaks_index,
                                    spectrum_db=spectrum_db,
                                    radius=mainlobe_halfwidth
                                    )
    if len(peaks_index) <= 5:
        return peaks_index_meaged_mainlobe
    elif len(peaks_index) <= 20:
        peak_dominant_merged = peak_dominant_filtering(
                peaks_index=peaks_index_meaged_mainlobe,
                spectrum_db=spectrum_db,
                dominance_radius=15,
                dominance_ratio=10
                )
    else: #大于35dB采用宽合并
        peaks_index_meaged_mainlobe = minlobe_halfwidth_merge(
                peaks_index=peaks_index,
                spectrum_db=spectrum_db,
                radius=10
                )
        peak_dominant_merged = peak_dominant_filtering(
                peaks_index=peaks_index_meaged_mainlobe,
                spectrum_db=spectrum_db,
                dominance_radius=20,
                dominance_ratio=15
                )
    return peak_dominant_merged
