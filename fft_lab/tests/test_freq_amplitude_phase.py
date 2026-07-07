import numpy as np
import matplotlib.pyplot as plt
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import windows
import metrics
import signals
import estimaters
from dataclasses import dataclass
import random

@dataclass
class EstimateErrors:
    bias_axis: np.ndarray #实际频偏数组
    freq_rmse: np.ndarray #频率估计偏差rmse数组
    amplitude_rmse: np.ndarray #幅度估计偏差rmse数组
    phase_rmse: np.ndarray #相位估计偏差rmse数组

def freq_sweep_test (#单音扫频测试,用于测试算法修正后的频差和幅差
        algorithm: str, #插值算法 no_interp | parabolic | auto | 更多详情见文档
        window_func: str, #窗函数 rect | hann | hamming| blackman | balckmanharris | flattop
        fs_hz: float, 
        n_pts: int,
        test_mode='freq' #测试模式 freq | snr,默认进行频偏测试,设置snr进行信噪比响应测试
        ) -> EstimateErrors: #扫频幅值测试
    bin_width = fs_hz / n_pts
    test_freq = (fs_hz // 4) // bin_width
    test_freq *= bin_width
    freq_rmse_list = []
    amplitude_rmse_list = []
    phase_rmse_list = []
    bias_axis = np.arange(0, 0.5, 0.01)
    snr = 10
    amplitude_origin = 0
    phase_origin = 0.25 * np.pi #相位固定 pi/4
    if test_mode == 'snr':
        bias_axis = np.arange(0, 60, 5)
    for offset in bias_axis:
        freq_estimated_list = []
        amplitude_estimated_list = []
        phase_estimated_list = []
        if test_mode == 'snr':
            snr = offset
            offset = 0.3
        test_freq_offset = test_freq + (offset * bin_width) #生成偏移频谱信号
        for _ in range(50): #50次蒙特卡洛
            #生成扫频测试信号
            signal_params = signals.ToneParams(
                    freq_hz=test_freq_offset,
                    amplitude=0.8,
                    waveform='sine',
                    phase=phase_origin #(0,2pi)的近似
                    )
            adc = signals.ADCParams(
                    adc_scale=2,
                    quantized_acc=2 ** 16,
                    fs_hz=fs_hz,
                    n_samples=n_pts,
                    )
            channel = signals.ChannelParams(
                    snr_db=int(snr),
                    seed=random.randint(1,10000)
                    )

            test_signal = signals.generate_test_signal(
                    tones=[signal_params],
                    channel=channel,
                    adc=adc
                    )
            amplitude_origin = adc.quantized_acc * signal_params.amplitude / 2 #物理幅值
            window_function = windows.generate_window(window_func, n_pts)
            test_signal_seq = test_signal.signal_seq
            test_signal_seq *= window_function.window_array
            test_signal_spectrum = np.fft.fft(test_signal_seq, n_pts)
            test_signal_spectrum_abs = np.abs(test_signal_spectrum)
            test_signal_spectrum_abs = test_signal_spectrum_abs[:(n_pts // 2) + 1]
            test_signal_peak_bin = int(np.argmax(test_signal_spectrum_abs))
            #使用插值算法估计频差
            data_estimated = estimaters.estimate_freq_amplitude_phase(
                    spectrum_complex=test_signal_spectrum,
                    peak_bin=test_signal_peak_bin,
                    fs_hz=fs_hz,
                    window_type=window_func,
                    algorithm_type=algorithm
                    )
            freq_estimated_list.append(data_estimated.freq_estimated)#传入物理幅值而非adc量化幅值,更直观
            amplitude_estimated_list.append(2 * data_estimated.amplitude_estimated)
            data_estimated.phase_estimated += 0.5 * np.pi
            if data_estimated.phase_estimated > np.pi:
                data_estimated.phase_estimated -= np.pi
            phase_estimated_list.append(data_estimated.phase_estimated)
        #计算估计频率与估计幅度的rmse
        freq_estimated_list = np.array(freq_estimated_list)
        amplitude_estimated_list = np.array(amplitude_estimated_list)
        phase_estimated_list = np.array(phase_estimated_list)
        freq_rmse= metrics.rmse(freq_estimated_list, test_freq_offset)
        freq_rmse_list.append(freq_rmse)
        amplitude_rmse = metrics.rmse(amplitude_estimated_list, amplitude_origin)
        amplitude_rmse_list.append(amplitude_rmse)
        phase_rmse = metrics.rmse(phase_estimated_list, phase_origin)
        phase_rmse_list.append(phase_rmse)
    
    output_EstimateErrors = EstimateErrors(
            bias_axis=bias_axis,
            freq_rmse=np.array(freq_rmse_list),
            amplitude_rmse=np.array(amplitude_rmse_list),
            phase_rmse=np.array(phase_rmse_list)
            )
    return output_EstimateErrors

def freqsweep_and_snr_test(algorithm: str, window: str, fs_hz: float, n_pts: int):
    freqbias_test_result = freq_sweep_test(#频偏测试结果
            algorithm=algorithm,
            window_func=window,
            fs_hz=fs_hz,
            n_pts=n_pts,
            test_mode='freq'
            )

    snr_test_result = freq_sweep_test(
            algorithm=algorithm,
            window_func=window,
            fs_hz=fs_hz,
            n_pts=n_pts,
            test_mode='snr'
            )
    
    plt.plot(freqbias_test_result.bias_axis, freqbias_test_result.freq_rmse)
    plt.xlabel('freq bias(bins)')
    plt.ylabel('freq rmse(Hz)')
    plt.show()
    plt.plot(freqbias_test_result.bias_axis, freqbias_test_result.amplitude_rmse / (2 ** 16)) #这里的 2 ** 16为adc的量化精度,暂时没有想到好方法修改,先写死了
    plt.xlabel('freq bias(Hz)')
    plt.ylabel('amplitude rmse(normalized)')
    plt.show()
    plt.plot(freqbias_test_result.bias_axis, freqbias_test_result.phase_rmse)
    plt.xlabel('freq bias(Hz)')
    plt.ylabel('phase rmse')
    plt.show()

    plt.plot(snr_test_result.bias_axis, snr_test_result.freq_rmse)
    plt.xlabel('SNR(dB)')
    plt.ylabel('freq rmse(Hz)')
    plt.show()
    plt.plot(snr_test_result.bias_axis, snr_test_result.amplitude_rmse / (2 ** 16))
    plt.xlabel('SNR(dB)')
    plt.ylabel('amplitude rmse(normalized)')
    plt.show()
    plt.plot(snr_test_result.bias_axis, snr_test_result.phase_rmse)
    plt.xlabel('SNR(dB)')
    plt.ylabel('phase rmse(Hz)')
    plt.show()
    


freqsweep_and_snr_test(
        algorithm='parabolic',
        window='blackman',
        fs_hz=1.024e6,
        n_pts=1024
        )


