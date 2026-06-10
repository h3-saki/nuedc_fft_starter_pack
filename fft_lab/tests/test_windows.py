import numpy as np
import matplotlib.pyplot as plt
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import windows
import signals

"""窗函数特性测试脚本"""
def get_db_spectrum(window: np.ndarray,oversample=127) -> np.ndarray: #获得窗函数dB谱
    linear_spectrum = np.abs(np.fft.fftshift(np.fft.fft(window, len(window)*oversample)))
    dB_spectrum = 20 * np.log10(np.maximum(linear_spectrum / np.max(linear_spectrum), 1e-300)) #转化为dB谱
    return dB_spectrum

def measure_mainlobe_scale(db_spectrum: np.ndarray,oversample=127) -> float:#测量主瓣-3db宽度(默认之前dB谱128倍填充0)
    db_spectrum_negative = db_spectrum[:len(db_spectrum) // 2]#负频率幅度谱
    db_spectrum_positive = db_spectrum[len(db_spectrum) // 2:]#正频率幅度谱
    negative_index = 0
    positive_index = 0
    delta_min = float('inf')
    #找到dB谱正半轴和负半轴的-3dB索引
    for i in range(len(db_spectrum_positive)):
        delta_i = np.abs(db_spectrum_positive[i] + 3)  
        if delta_min > delta_i:
            delta_min = delta_i
            positive_index = i
    delta_min = float('inf')
    for j in range(len(db_spectrum_negative)):
        delta_j = np.abs(db_spectrum_negative[j] + 3)
        if delta_min > delta_j:
            delta_min = delta_j
            negative_index = j

    #计算-3dB宽度
    negative_width = len(db_spectrum_negative) - negative_index
    positive_width = positive_index
    total_width = negative_width + positive_width #求正负之和
    total_width /= oversample
    return total_width

def measure_sidelobe_scale(db_spectrum: np.ndarray,oversample=127) -> float:#测量旁瓣衰减
    mainlobe_scale = measure_mainlobe_scale(db_spectrum)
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
        if diff_positive[i] * diff_positive[i+1] <= 0 and i+1 > (mainlobe_scale * oversample * 1.5):
            sidelobe_index_positive = i + 1
            break
    for i in range(len(diff_negative) - 1, -1, -1):
        if diff_negative[i] * diff_negative[i-1] <= 0 and i < (len(diff_negative) - (mainlobe_scale * oversample * 1.5)):
            sidelobe_index_negative = i - 1
            break

    #判断旁瓣最大幅值
    sidelobe_max_amp_positive = np.max(db_spectrum_positive[sidelobe_index_positive:])
    sidelobe_max_amp_negative = np.max(db_spectrum_negative[:sidelobe_index_negative])
    return max(sidelobe_max_amp_negative, sidelobe_max_amp_positive)


def measure_amplitude_loss_curve (window: np.ndarray,#扫频法画出幅度(dB)-频偏曲线
                                  coherent_gain: float,
                                oversample=127,#过采样倍数，减小栅栏效应对频率分辨率的影响
                                n_sweep=500#扫频步长，越小越精确
                                ) -> tuple[np.ndarray, np.ndarray]:
    N = len(window)
    N_fft = N
    n = np.arange(N)
    k0 = N_fft // 4 #远离DC分量
    s = np.sin(2 * np.pi * k0 / N_fft * n)
    X = np.fft.fft(s * window,n=N_fft*oversample)
    X /= coherent_gain
    peak_ref = np.max(np.abs(X))
    amplitude_loss_table = np.zeros(n_sweep)
    amp_loss_table_index = 0
    for offset in np.linspace(0, 1.0, n_sweep):
        s = np.sin(2 * np.pi * (k0 + offset) / N_fft * n)
        X2 = np.fft.fft(s * window,n=N_fft*oversample)
        X2 /= coherent_gain
        peak = np.max(np.abs(X2))
        amplitude_loss = -20 * np.log10(peak / peak_ref)
        amplitude_loss_table[amp_loss_table_index] = amplitude_loss
        amp_loss_table_index += 1
    bin_axis = np.linspace(0, 1.0, n_sweep)
    return (bin_axis, amplitude_loss_table)

def double_tone_test(window: np.ndarray, coherent_gain: float, fs_hz:float, n_pts:int, align_bin=True) -> np.ndarray:
    bin_width = fs_hz / n_pts
    test_freq = (fs_hz // 4) // bin_width
    test_freq *= bin_width
    if not align_bin:
        test_freq += bin_width / 2
    vpr_list = []
    for offset in range(1,15):
        signal1_params = signals.ToneParams(
                freq_hz=test_freq,
                amplitude=0.4,
                waveform='sine'
                )
        signal2_params = signals.ToneParams(
                freq_hz=test_freq+ (offset * bin_width),
                amplitude=0.4,
                waveform='sine'
                )
        adc = signals.ADCParams(
                adc_scale=2,
                quantized_acc=2 ** 16,
                fs_hz=fs_hz,
                n_samples=n_pts,
                )
        channel = signals.ChannelParams(
                snr_db=10,
                seed=97
                )
        
        double_tone = signals.generate_test_signal(
                tones=[signal1_params,signal2_params],
                channel=channel,
                adc=adc
                )
        #fft后处理,通过相干增益进行幅度矫正,双边谱化为单边谱(实信号测试)
        double_tone_spectrum = np.abs(np.fft.fftshift(np.fft.fft(double_tone.signal_seq * window)))
        double_tone_spectrum /= coherent_gain
        double_tone_spectrum = double_tone_spectrum[n_pts // 2:]
        double_tone_spectrum *= 2
        #返回峰谷值
        max1_bin = np.argmax(double_tone_spectrum)
        tmp = double_tone_spectrum[max1_bin]
        double_tone_spectrum[max1_bin] = 0
        max2_bin = np.argmax(double_tone_spectrum)
        double_tone_spectrum[max1_bin] = tmp
        if max1_bin > max2_bin:
            tmp = max2_bin
            max2_bin = max1_bin
            max1_bin = tmp
        valley_value = np.min(double_tone_spectrum[max1_bin:max2_bin])
        peak_value = min(double_tone_spectrum[max1_bin], double_tone_spectrum[max2_bin])
        vpr_list.append(valley_value / peak_value)
    return np.array(vpr_list)

def window_benchmark(windows_list:list[str], fs_hz=1e6, n_pts=1024):#综合测试不同窗函数的性能 
    for i in windows_list:
        window = windows.generate_window(i, n_pts)
        print("=================================")
        print("window type:",i)
        print("window coherent gain", window.coherent_gain)#测相干增益
        print("window scalloping loss", window.scalloping_loss)#测扇贝损失
        window_db_spectrum = get_db_spectrum(window.window_array)
        mainlobe_scale = measure_mainlobe_scale(window_db_spectrum)
        sidelobe_scale = measure_sidelobe_scale(window_db_spectrum)
        print("mainlobe width", mainlobe_scale)#测mainlobe宽度
        print("sidelobe scale", sidelobe_scale)#测mainlobe宽度
        amp_decrease_figure = measure_amplitude_loss_curve(window.window_array, window.coherent_gain)
        plt.plot(amp_decrease_figure[0],amp_decrease_figure[1])#画频偏-幅值曲线
        plt.xlabel('freq bias(bins)')
        plt.ylabel('amplitude loss(dB)')
        plt.show()
        double_tone_test_result_aligned = double_tone_test(window.window_array, window.coherent_gain,fs_hz, n_pts)#bin对齐的双音测试
        plt.plot(range(1,15), double_tone_test_result_aligned)
        plt.xlabel('freq interval(bins)')
        plt.ylabel('VPR')
        plt.show()
        double_tone_test_result_unaligned = double_tone_test(window.window_array,window.coherent_gain,fs_hz,n_pts,align_bin=False)
        plt.plot(range(1,15), double_tone_test_result_unaligned)
        plt.xlabel('freq interval(bins)')
        plt.ylabel('VPR')
        plt.show()


windows_list = [
        "rect",
        "hann",
        "hamming",
        "blackmanharris",
        "flattop"
        ]
window_benchmark(windows_list)

