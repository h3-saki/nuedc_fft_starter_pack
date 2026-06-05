import numpy as np
from dataclasses import dataclass

_WAVEFORM_GENERATORS = {
    "sine":    lambda t, f, A, phi: A * np.sin(2 * np.pi * f * t + phi),
    "triangle": lambda t, f, A, phi: A * (2/np.pi) * np.arcsin(np.sin(2*np.pi*f*t + phi)),
    "square":  lambda t, f, A, phi: A * np.sign(np.sin(2*np.pi*f*t + phi)),
}

@dataclass
class ToneParams:
#单路信号参数
    freq_hz: float
    amplitude : float #归一化幅度
    waveform : str = "sine" #波形, sine | traiangle | square,默认sine
    phase: float = 0 #相位

@dataclass
class ChannelParams:
#信道参数
    snr_db: float | None = None
    seed: int = 42

@dataclass
class ADCParams:
    adc_scale: float #adc量程最大值
    quantized_acc: int #量化精度
    fs_hz: float = 1e6 #采样率
    n_samples: int = 1024 #采样点数
    sampled_time: int = 1000 #采样时间,单位ms,默认1s

@dataclass
class SignalData:
    signal_seq: np.ndarray
    tone_params: list[ToneParams]
    channel_params: ChannelParams
    adc_params: ADCParams

def generate_test_signal(
    tones: list[ToneParams],
    channel: ChannelParams,
    adc: ADCParams 
) -> SignalData:
#返回(信号数组,元信息字典)
    Ts = 1 / adc.fs_hz
    samp_time = adc.sampled_time / 1000
    t_seq = np.arange(0,samp_time,Ts)
    sumed_signal = np.zeros(len(t_seq))
    for i in tones: #返回信号加和
        sumed_signal += _WAVEFORM_GENERATORS[i.waveform](
            t = t_seq,
            f = i.freq_hz,
            A = i.amplitude,
            phi = i.phase
        )
    #添加信道噪声
    rng = np.random.default_rng(channel.seed)
    P_signal = np.mean(sumed_signal ** 2)
    if channel.snr_db:
        P_noise = P_signal / (10 ** (channel.snr_db / 10))
        noise = np.sqrt(P_noise) * rng.standard_normal(len(sumed_signal))
        sumed_signal += noise
    #ADC采样部分
    #数据切片
    if len(sumed_signal) < adc.n_samples:
        for i in range(adc.n_samples - len(sumed_signal)):
            np.append(sumed_signal,0) #如果信号数小于采样点数,默认填充0
    sumed_signal = sumed_signal[0:adc.n_samples]
    #处理超过采样范围的幅值,超过采样范围的复制设定为峰值(模拟削顶削底效应)
    for i in range(len(sumed_signal)):
        if sumed_signal[i] >= 1:
            sumed_signal[i] = 1
        elif sumed_signal[i] <= -1:
            sumed_signal[i] = -1
    
    #ADC量化采样
    quantized_signal = np.zeros(len(sumed_signal))
    for i in range(len(sumed_signal)):
        quantized_signal[i] = int(sumed_signal[i] * ((adc.quantized_acc - 1) // 2))
    #信号输出结构体
    output_signal_data = SignalData(
            signal_seq=quantized_signal,
            tone_params=tones,
            channel_params=channel,
            adc_params=adc
            )
    return output_signal_data
    
