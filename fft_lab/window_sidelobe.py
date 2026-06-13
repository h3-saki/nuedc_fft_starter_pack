import numpy as np
from dataclasses import dataclass

"""计算窗函数的旁瓣包络曲线"""

#主瓣零-零半宽
_MAINLOBE_HALF = {
        'rect': 1,
        'hann': 2,
        'hamming': 2,
        'blackman': 3,
        'blackmanharris': 4,
        'flattop': 5
        }

# 旁瓣峰值 LUT（dBc @ delta_bin），用于泄漏判别
_SIDELOBE_PEAKS = {
    "rect": [(1.5, -13.3), (2.5, -17.8), (3.5, -20.8),
                    (4.5, -22.9), (6, -26.0), (8, -28.2),
                    (10, -30.0), (15, -33.5)],
    "hann":        [(2, -31.5), (4, -39.0), (6, -45.0),
                    (9, -50.0), (12, -54.0), (16, -57.5),
                    (20, -60.0), (30, -64.0)],
    "hamming":     [(2, -42.6), (4, -35.0), (5, -38.0),
                    (7, -40.5), (10, -43.0), (15, -46.0),
                    (20, -48.0), (30, -50.0)],
    "blackman":    [(3, -58.1), (5, -62.0), (7, -67.0),
                    (10, -71.0), (14, -75.0), (20, -79.0),
                    (30, -83.0)],
    "blackmanharris": [(4, -92.0), (6, -85.0), (8, -88.0),
                        (12, -92.0), (20, -96.0), (30, -100.0)],
    "flattop":    [(5, -44.0), (8, -52.0), (12, -58.0),
                    (18, -64.0), (30, -70.0)],
}

# 渐近衰减参数（dB/octave, 锚点 delta, 锚点 dBc）
_ASYMPTOTIC = {
    "rect":       (6.0,  1.5, -13.3),
    "hann":              (18.0, 2,   -31.5),
    "hamming":           (6.0,  2,   -42.6),
    "blackman":          (18.0, 3,   -58.1),
    "blackmanharris":   (6.0,  4,   -92.0),
    "flattop":          (12.0, 5,   -44.0),
}

@dataclass #返回窗函数的主瓣宽度,旁瓣LUT和渐进衰减参数
class WindowProfile:
    mainlobe_half: int #主瓣零-零半宽
    sidelobe_peaks: list[tuple[float,float]] #旁瓣峰值LUT
    asymptotic: tuple[float,float,float]

#rect | hann | hamming | blackman | blackmanharris | flattop
def get_window_profile(window_type:str) -> WindowProfile:
    return WindowProfile(
            mainlobe_half=_MAINLOBE_HALF[window_type],
            sidelobe_peaks=_SIDELOBE_PEAKS[window_type],
            asymptotic=_ASYMPTOTIC[window_type]
            )

def get_envelope(
        window_type:str,#窗函数类型
        delta:int #与主瓣的距离,正数
        ) -> float:
    if delta <= 0:
        delta = np.abs(delta) #对小于零的delta做处理
    window_profile = get_window_profile(window_type)
    if delta <= window_profile.mainlobe_half: #主瓣内增益算作0
        return 0.0
    else: 
        if delta >= window_profile.sidelobe_peaks[-1][0]:
            #delta超过LUT范围,使用衰减参数拟合
            envelope_scope = window_profile.asymptotic[0]
            anchor_delta = window_profile.asymptotic[1]
            anchor_dbc = window_profile.asymptotic[2]
            return -1.0 * (envelope_scope * np.log2(delta / anchor_delta) - anchor_dbc)
        else:
            #检测delta在lut的哪两个值之间
            left_sidelobe_peak = 0.0
            left_sidelobe_db = 0.0
            db_delta = 0.0
            for i in range(len(window_profile.sidelobe_peaks)):
                if window_profile.sidelobe_peaks[i][0] == delta: #如果在lut中找到对应数据就不进行线性插值
                    return window_profile.sidelobe_peaks[i][1]

                elif window_profile.sidelobe_peaks[i][0] > delta:
                    right_sidelobe_peak = window_profile.sidelobe_peaks[i][0]
                    right_sidelobe_db = window_profile.sidelobe_peaks[i][1]
                    left_sidelobe_peak = window_profile.sidelobe_peaks[i-1][0]
                    left_sidelobe_db = window_profile.sidelobe_peaks[i-1][1]
                    delta_sidelobe_bins = right_sidelobe_peak - left_sidelobe_peak
                    delta_sidelobe_db = right_sidelobe_db - left_sidelobe_db
                    db_delta = delta_sidelobe_db / delta_sidelobe_bins
                    #返回LUT+线性插值后的结果
                    return (delta - left_sidelobe_peak) * db_delta + left_sidelobe_db
    return 0.0 #fallback
