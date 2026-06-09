import numpy as np
from dataclasses import dataclass

def get_db_spectrum(spectrum: np.ndarray,oversample=127) -> np.ndarray: #获得窗函数dB谱
    linear_spectrum = np.abs(np.fft.fftshift(np.fft.fft(spectrum, len(spectrum)*oversample)))
    dB_spectrum = 20 * np.log10(np.maximum(linear_spectrum / np.max(linear_spectrum), 1e-300)) #转化为dB谱
    return dB_spectrum

@dataclass
class EstimateData:
    freq_estimated: float
    amplitude_estimated: float

def no_interp(#没有插值算法,模拟不加插值算法的情形
        spectrum: np.ndarray,
        peak_bin: int,
        fs_hz: float,
        n_pts: int,
        coherent_gain:float
        ) -> EstimateData:
    output_EstimateData = EstimateData(
            freq_estimated=peak_bin * (fs_hz / n_pts),
            amplitude_estimated=spectrum[peak_bin] / (n_pts * coherent_gain)
            )
    return output_EstimateData

def parabolic_interp(
                    spectrum: np.ndarray, #幅度谱,必须是线性幅度谱，不能是分贝谱
                     peak_bin: int, #峰值bin
                     fs_hz: float,
                     n_pts: int,
                     coherent_gain: float
                     ) -> EstimateData:
    if peak_bin < 1 or peak_bin > len(spectrum) - 2:
        print("[ERROR] peak bin is too small or too large")#简单的错误处理
        return EstimateData(freq_estimated=0,amplitude_estimated=0)
    y_minus1 = spectrum[peak_bin - 1]
    y_0 = spectrum[peak_bin]
    y_plus1 = spectrum[peak_bin + 1]
    freq_delta = 0.5 * (y_minus1 - y_plus1) / (y_minus1 - 2 * y_0 + y_plus1)
    a = (y_minus1 + y_plus1 - 2 * y_0)#抛物线方程中的a
    y_peak = y_0 - a * (freq_delta ** 2)
    freq_estimated_bin = (peak_bin + freq_delta) * (fs_hz / n_pts)
    amplitude_estimated = y_peak / (n_pts * coherent_gain)
    output_EstimateData = EstimateData(
            freq_estimated=freq_estimated_bin,
            amplitude_estimated=amplitude_estimated
            )
    
    return output_EstimateData
    
