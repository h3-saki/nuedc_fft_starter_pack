import numpy as np
from dataclasses import dataclass
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import windows


@dataclass
class EstimateData:
    freq_estimated: float
    amplitude_estimated: float
    phase_estimated: float = 0.0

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

def parabolic_interp( #抛物线插值法
                    spectrum: np.ndarray, #幅度谱,必须是线性幅度谱，不能是分贝谱
                     peak_bin: int, #峰值bin
                     fs_hz: float,
                     n_pts: int,
                     window_type: str='hann' #窗函数类型，用于计算相干增益
                     ) -> EstimateData:
    window = windows.generate_window(type=window_type, n_pts=n_pts)
    coherent_gain = window.coherent_gain
    if peak_bin < 1 or peak_bin > len(spectrum) - 2:
        print("[ERROR] peak bin is too small or too large")#简单的错误处理
        return EstimateData(freq_estimated=0,amplitude_estimated=0)
    y_minus1 = spectrum[peak_bin - 1]
    y_0 = spectrum[peak_bin]
    y_plus1 = spectrum[peak_bin + 1]
    freq_delta = 0.5 * (y_minus1 - y_plus1) / (y_minus1 - 2 * y_0 + y_plus1)
    a = (y_minus1 + y_plus1 - 2 * y_0)#抛物线方程中的a
    y_peak = y_0 - a * (freq_delta ** 2)
    freq_estimated= (peak_bin + freq_delta) * (fs_hz / n_pts)
    amplitude_estimated = y_peak / (n_pts * coherent_gain)
    output_EstimateData = EstimateData(
            freq_estimated=freq_estimated,
            amplitude_estimated=amplitude_estimated
            )
    
    return output_EstimateData
    
def candan_interp( #candan插值算法
        spectrum_complex: np.ndarray, #candan插值算法需要复数谱
        peak_bin: int, #峰值bin
        fs_hz: float,
        n_pts: int,
        window_type: str='hann' #窗函数类型，用于计算相干增益和使用对应矫正公式
        ) -> EstimateData:
    window = windows.generate_window(type=window_type, n_pts=n_pts)
    coherent_gain = window.coherent_gain
    if peak_bin < 1 or peak_bin > len(spectrum_complex) - 2:
        print("[ERROR] peak bin is too small or too large") #简单的错误处理
        return EstimateData(freq_estimated=0, amplitude_estimated=0, phase_estimated=0)
    y_minus1 = spectrum_complex[peak_bin - 1]
    y_0 = spectrum_complex[peak_bin]
    y_plus1 = spectrum_complex[peak_bin + 1]
    freq_delta = np.real((y_minus1 - y_plus1) / (2 * y_0 - y_minus1 -y_plus1))
    freq_estimated = (peak_bin + freq_delta) * (fs_hz / n_pts)

