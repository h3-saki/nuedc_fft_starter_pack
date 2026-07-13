import numpy as np
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import signals
import windows

fs_hz = 1e6
n_pts = 1024
single_tone = signals.ToneParams(
    freq_hz=(fs_hz / n_pts) * (n_pts // 20) + 0.5 * (fs_hz / n_pts),  # 模拟频谱泄漏
    amplitude=0.8,  # 归一化幅值,1.V
    waveform="sine",
    phase=0,
)

channel = signals.ChannelParams(snr_db=20, seed=114514)

adc_params = signals.ADCParams(
    adc_scale=2,  # adc测量峰值2V
    quantized_acc=65536,  # 16bit adc
    fs_hz=fs_hz,  # 采样率1Mhz
    n_samples=n_pts,
    sampled_time=1000,
)

result_signal = signals.generate_test_signal(
    tones=[single_tone], channel=channel, adc=adc_params
)
hann_window = windows.generate_window(type="hann", pts=n_pts)
print("signal_freq:" + str(result_signal.tone_params[0].freq_hz))
print("signal_amp:" + str(result_signal.tone_params[0].amplitude))
print("singal_phase:" + str(result_signal.tone_params[0].phase))
signal_windowed = result_signal.signal_seq * hann_window.window_array
signal_spectrum = np.fft.fft(signal_windowed, n_pts)
f = open("data0.txt", "w", encoding="utf-8")
for i in signal_spectrum:
    f.write(str(i.real) + "\n")
    f.write(str(i.imag) + "\n")
f.close()
