import numpy as np
import matplotlib.pyplot as plt
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import signals
import windows
import peak_search

def test_peak_search(
        fs_hz=1e6, #采样率
        n_pts=1024 #采样点数
        ):
    single_tone = signals.ToneParams(
        freq_hz= (fs_hz / n_pts) * (n_pts // 20) + 0.5 * (fs_hz / n_pts), #模拟频谱泄漏
        amplitude=0.8, #归一化幅值,1.V
        waveform='square',
        phase=0
        )

    channel = signals.ChannelParams(
            snr_db=30,
            seed=114514
            )

    adc_params = signals.ADCParams(
            adc_scale=2, #adc测量峰值2V
            quantized_acc=65536,#16bit adc
            fs_hz=fs_hz,#采样率1Mhz
            n_samples=n_pts,
            sampled_time=1000
            )

    result_signal = signals.generate_test_signal(
            tones=[single_tone],
            channel=channel,
            adc=adc_params
            )
    hann_window = windows.generate_window(type='hann', pts=n_pts) #加窗抑制泄漏
    signal_windowed = result_signal.signal_seq * hann_window.window_array
    spectrum = np.abs(np.fft.fft(signal_windowed, n_pts))
    spectrum = spectrum[:(len(spectrum) // 2) + 1]
    spectrum *= 2 #拿到单边幅度谱
    spectrum_db = peak_search.get_db_spectrum(spectrum)
    peak_bins = peak_search.find_peaks_above_noise(spectrum=spectrum,margin_dB=10)
    peak_bins_merged = peak_search.merge_neighboring_peaks(window_type='hann', 
                                                           spectrum_db=spectrum_db, 
                                                           peaks_index=peak_bins)
    freq_axis = np.arange(0, (fs_hz / 2) + fs_hz/n_pts , fs_hz / n_pts)
    result_bins = [0 for _ in range(len(spectrum))]
    for i in peak_bins_merged:
        result_bins[i] = spectrum[i]

    plt.plot(freq_axis, result_bins)
    plt.xlabel("freq (Hz)")
    plt.ylabel("amplitude")
    plt.show()
test_peak_search(1e6, 1024)

