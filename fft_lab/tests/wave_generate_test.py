import numpy as np
import matplotlib.pyplot as plt
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import signals
import metrics

"""波形生成测试"""

def show_spectrum(generated_signal):
    sample_pts = generated_signal.adc_params.n_samples
    result_signal_seq = generated_signal.signal_seq
    fs = generated_signal.adc_params.fs_hz
    freq_axis = np.arange(0, (fs / 2) + (fs / sample_pts), (fs / sample_pts))
    sig_spectrum = np.fft.fft(result_signal_seq, sample_pts)
    power_spectrum = np.abs(sig_spectrum)
    #final_spectrum = np.abs(power_spectrum[0:sample_pts // 2]) + np.abs(sig_spectrum[sample_pts // 2:sample_pts])
    final_spectrum = power_spectrum[:(sample_pts // 2) + 1] * 2
    final_spectrum[0] /= 2
    if sample_pts % 2 == 0:
        final_spectrum[-1] /= 2
    plt.plot(freq_axis,final_spectrum)
    plt.show()

#生成一个100Khz的单音测试信号
single_tone = signals.ToneParams(
        freq_hz=50e3,
        amplitude=0.5, #归一化幅值,1V
        waveform='triangle',
        phase=0
        )

channel = signals.ChannelParams(
        snr_db=10,
        seed=42
        )

adc_params = signals.ADCParams(
        adc_scale=2, #adc测量峰值2V
        quantized_acc=65536,#16bit adc
        fs_hz=1e6,#采样率1Mhz
        n_samples=1024,
        sampled_time=1000
        )

result_signal = signals.generate_test_signal(
        tones=[single_tone],
        channel=channel,
        adc=adc_params
        )

result_signal_copy = signals.generate_test_signal(
        tones=[single_tone],
        channel=channel,
        adc=adc_params
        )

channel_clean = signals.ChannelParams(
        snr_db=None
        )

result_signal_clean = signals.generate_test_signal(
        tones=[single_tone],
        channel=channel_clean,
        adc=adc_params
        )
time_seq = np.arange(0, result_signal.adc_params.n_samples, 1)
plt.plot(time_seq,result_signal.signal_seq)
plt.show()
result_sig_snr = metrics.compute_snr(result_signal.signal_seq, result_signal_clean.signal_seq)
result_sig_copy_snr = metrics.compute_snr(result_signal_copy.signal_seq, result_signal_clean.signal_seq)
rev = metrics.signal_correlation(result_signal.signal_seq,result_signal_copy.signal_seq)
print("signal correlation = ", rev)
print("sig_snr = ", result_sig_snr)
print("sig_copy_snr = ", result_sig_copy_snr)
show_spectrum(result_signal)
