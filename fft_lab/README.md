# 电赛fft新手包-仿真库

一个能覆盖电赛(NUEDC)需求的FFT分析新手包的仿真部分,包含了频率,幅值,相位估计算法。旁瓣衰减计算,窗函数生成与基础特性分析,也可以根据代码的实现部分移植为嵌入式C代码。

# Features
- 生成方波,正弦波,三角波,可以自定义频率,幅值,相位。支持设置SNR与噪声信号随机种子。输出信号模拟ADC采样后结果,可自定义采样率,采样点数,采样时间与量化精度。
- 生成窗函数并返回窗函数的相干增益,主瓣宽度,扇贝损失等特性
- 计算窗函数的旁瓣包络曲线
- 寻找频谱峰值,滤出有效的频谱峰
- 频率插值算法,使用不同的插值算法提升频率,幅值,相位估计精度
- 信号统计,支持对单路信号(频率估计等)使用多种统计学方法计算误差,支持计算两路信号相关性。
- 测试以上功能有效性的测试脚本
# Usage
本模块输入输出
## 信号生成
### signals.generate_test_signal
```python
def generate_test_signal(
    tones: list[ToneParams],
    channel: ChannelParams,
    adc: ADCParams 
) -> SignalData:
```
生成测试信号
#### 参数
 - tones: `list[ToneParams]`
 - 输入信号类型数组,支持多路信号叠加输出,每一路可以单独定义。
 - channel: `ChannelParams`,
 - 信道参数,用于定义SNR,噪声信号的随机种子
 - adc: `ADCParams`,
 - ADC参数,用于设定量化精度,采样率,采样点数,采样时间等
#### Dataclass 解析
以上参数使用了自定义Dataclass,以下利用一个使用示例来展示自定义Dataclass中可以设定的参数。
##### ToneParams
信号参数,包含了波形,频率,幅值,相位等信号的基础信息
```python
class ToneParams:
#单路信号参数
    freq_hz: float
    amplitude : float #归一化幅度
    waveform : str = "sine" #波形, sine | traiangle | square,默认sine
    phase: float = 0 #相位
```
**freq_hz**: `float`, 信号频率
**amplitude**: `float` ,归一化幅值,计算公式为:真实幅值除以ADC量程
**waveform**: `str`, 信号波形,留空默认sine

| 关键词      | 波形  |
| -------- | --- |
| sine     | 正弦波 |
| triangle | 三角波 |
| square   | 方波  |

**phase**: `float`, 信号相位, 默认初相为0
##### ChannelParams
信道参数,包含了SNR和随机种子
```python
class ChannelParams:
#信道参数
    snr_db: float | None = None
    seed: int = 42
```
**snr_db**:  `float | None`, 信道的snr, 当设置为None时生成理想信号,后一个参数无效
**seed**: 随机种子,当发现在特定噪声环境下出现问题时可固定种子进行测试

##### ADCParams
```python
class ADCParams:
    adc_scale: float #adc量程最大值
    quantized_acc: int #量化精度
    fs_hz: float = 1e6 #采样率
    n_samples: int = 1024 #采样点数
    sampled_time: int = 1000 #采样时间,单位ms,默认1s
```
**adc_scale**: adc量程最大值,只能计算对称量程采样(如-2V-2V)
**quantized_acc**: 量化级数,填入2^x,如16bit量化这里填入:`quantized_acc = 2 ** 16`。
**fs_hz**: 采样率,默认1Mhz
**n_samples**: 采样点数,默认1024点
**sampled_time**: 采样时间,单位ms,默认1s

#### 返回
返回一个dataclass,类型为`SignalData`
```python
class SignalData:
    signal_seq: np.ndarray
    tone_params: list[ToneParams]
    channel_params: ChannelParams
    adc_params: ADCParams
```
**signal_seq**: 生成的测试信号序列
**tone_params**: 输入的信号参数数组
**channel_params**: 信道参数
**adc_params**: ADC采样参数
#### 生成信号示例
生成一个频率50Khz,归一化幅值0.5,SNR=10,噪声信号随机种子=42,ADC量程2V,量化精度16bit, 采样率1Mhz, 采样点数1024点,采样时间1s的正弦波
```python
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
```

## 窗函数
### windows.generate_window(type, pts)
生成用于信号处理的非对称窗,注意不是常用于滤波器设计的对称窗
#### 参数
**type**: `str`,窗函数类型,支持
rect | hann | hamming | blackman | blackmanharris | flattop
**pts**: `int`, 生成窗函数的点数

#### 返回值
dataclass WindowData
```python
class WindowData:
    window_array: np.ndarray
    coherent_gain: float
    scalloping_loss: float
```
**window_array**: 窗函数数组
**coherent_gain**: 窗函数的相干增益,可用于矫正窗函数带来的幅值衰减
**scalloping_loss**: 窗函数的最大扇贝损失,用于衡量频谱泄漏对窗函数的影响情况

#### 窗函数基本参数测试情况

| 窗函数            |  相干增益   | 扇贝损失(dB) | 主瓣宽度(bins) | 最大旁瓣高度(dB) | 分量间隔 |
| -------------- | :-----: | -------- | ---------- | ---------- | ---- |
| rect(矩形窗)      |   1.0   | 3.905    | 0.88       | -13.2      | 2    |
| hann           |   0.5   | 1.417    | 1.43       | -31.5      | 4    |
| hamming        |  0.54   | 1.744    | 1.30       | -42.7      | 4    |
| blackmanharris | 0.35875 | 0.822    | 1.88       | -92.0      | 6    |
| flattop        | 0.2155  | 0.0096   | 3.72       | -93.0      | 无法进入 |

个人推荐:一般情况下使用hann窗达到最佳效果。
>注:主瓣宽度测量参数为3dB宽度,窄于常用的零-零宽度,频率分量间隔的测试条件是在频率对齐(无频谱泄漏)的条件下,直接在原始频谱中选出最大bin和次大bin,并计算其峰谷值(VPR)的操作
>
>注2:blackman未经测试,可以自行查询文献

### window_sidelobe.get_window_profile(window_type)
用于获取窗函数的一些参数(LUT),包括主瓣零-零半宽,第n旁瓣峰值,渐进衰减参数
#### 参数
**window_type** : `str`, 窗函数类型
rect | hann | hamming | blackman | blackmanharris | flattop

返回
dataclass WindowProfile
```python
class WindowProfile:
    mainlobe_half: int #主瓣零-零半宽
    sidelobe_peaks: list[tuple[float,float]] #旁瓣峰值LUT
    asymptotic: tuple[float,float,float]

```
**mainlobe_half**: 主瓣零-零半宽
**sidelobe_peaks**: 第n旁瓣峰值LUT,支持到第30bin的查询
**asymptotic**: 渐进衰减参数,用于在超出lut的位置计算旁瓣衰减量

### window_sidelobe.get_envelope(window_type, delta)
得到距离主瓣中心x bin点处的旁瓣衰减量
#### 参数
**window_type**: `str` 窗函数类型,支持的窗函数为
rect | hann | hamming | blackman | blackmanharris | flattop
**delta**: `int` 与窗函数主瓣中心的距离,输入需要是正数

>注:此处提供了一个fallback,如果输入delta < 0,则会取delta的绝对值

返回
**out**: int
输出这个bin处的旁瓣衰减量(dB)

## 频谱结果处理

### peak_search.get_db_spectrum(spectrum)
将fft后得到的线性谱转为归一化dB谱
#### 参数
**spectrum**: `np.ndarray`, 原始线性幅度谱

返回
**out**: `np.ndarray`, 归一化dB幅度谱

### peak_search.estimate_noise_floor(spectrum)
使用中位数估计法估计信号的噪声底

#### 参数
**spectrum**: `np.ndarray`, 信号的线性幅度谱

返回
**out**: `float`, 信号序列的噪声底

### peak_search.find_peaks_above_noise(spectrum, margin_dB)
粗过滤频谱函数,用于滤出显著高于噪声的频谱

#### 参数
**spectrum**: `np.ndarray`, 原始频谱,要求线性幅度谱
**margin_db**: `float`, 大于噪声底x dB才会被判定为是有效峰值,默认为6dB,实测snr=10的条件下10dB效果较好。

返回
**out**: `list[int]` , 输出一个含所有可能是频谱峰值的bin数组
### peak_search.merge_neighboring_peaks(window_type, spectrum_db, peaks_index)
合并因频谱泄漏,噪声等原因造成的多个峰
#### 参数
**window_type**: `str`, 窗函数类型
rect | hann | hamming | blackman | blackmanharris | flattop
**spectrum_db**: `np.ndarray` 原始幅度谱,这里只能输入dB谱
**peaks_index**: 频谱峰数组,一般来自`peak_search.find_peaks_above_noise`找到的频谱峰数组
#### 返回
**out**: `list[int]`, 输出合并后的频谱峰值数组

>注:方波在低SNR的情况下可能有假峰,需要在后续算法中进行额外处理,具体测试结果可见[记一次fft模块重构(一):基础仿真篇](https://blog.05262025.xyz/posts/2026-06-14-记一次fft模块重构一基础仿真篇/) 

## 频率,幅值,相位估计

### estimaters.estimate_freq_amplitude_phase(spectrum_complex, peak_bin, fs_hz, window_type, algorithm_type)

#### 参数
**spectrum_complex**: `np.ndarray`, 信号FFT后的原始复数谱
**peak_bin**: `int`, 需要估计频率等数值的频率bin位置
**fs_hz**: `float`, 采样率
**window_type**: `str`, 窗函数类型
rect | hann | hamming | blackman | blackmanharris | flattop
**algorithm_type**: `str`,算法类型
auto | parabolic | 其他算法(详见下面窗函数适用算法表)
##### 窗函数算法表
auto指参数填入auto下程序自动根据窗函数类型决定使用的算法
(auto决定的窗函数算法的估计误差并非最佳)

>注: parabolic可以用于所有窗函数,在表格中不与展示,但是在推荐使用算法中会给出

| 窗函数            | 可用算法            | auto            | 推荐使用算法    |
| -------------- | --------------- | --------------- | --------- |
| rect           | rife, candan    | candan          | candan    |
| hann           | granke          | granke          | granke    |
| hamming        | offelli         | offelli         | parabolic |
| blackman       | andria_blackman | andria_blackman | parabolic |
| blackmanharris | agrez           | agrez           | parabolic |
| flattop        | andria_flattop  | andria_flattop  | 都测不准,不推荐  |

这里推荐使用hann+granke算法或rect+candan算法,但是candan算法需要复数谱,在stm32/mspm0上实现难度略高于granke
对每个插值算法的测试结果和图像可见[记一次fft重构-矫正算法重构篇](https://blog.05262025.xyz/posts/2026-06-24-记一次fft重构-矫正算法重构篇/)

#### 返回
**out**: dataclass `EstimateData`
```python
class EstimateData:
    freq_estimated: float
    amplitude_estimated: float
    phase_estimated: float = 0.0
```
**freq_estimated**: `float`, 算法估计得出的频率结果
**amplitude_estimated**: float, 算法估计得出的幅度结果
**phase_estimated**: float, 算法估计得出的相位结果

## 数据统计类
### 估计误差统计类
这一类函数具有统一的接口和返回值,所以将在给出统一的参数,返回值后以表格的形式说明
#### 参数
**estimates**: `np.ndarray`, 估计值数组,防止偶然误差(多次对同一情况进行估计,也可以是多组不同情况的测定)
**truth**: `float | np.ndarray`, 真实值,可以是对同一情况的多次测定(此时输入float),也可以是多组不同情况的测定(输入ndarray)

#### 返回
**out**: `float`

#### 估计误差统计函数表
调用时,前面应加metrics,如`metrics.rmse()`

| 函数名称   | 返回值含义  | 作用                                 |
| ------ | :----: | ---------------------------------- |
| rmse() | 均方根误差  | 测试信号估计值与实际值偏差,对异常值敏感,能够反应预测误差的分布状况 |
| mae()  | 平均绝对误差 | 对异常值不敏感,更鲁棒                        |
| bias() |   偏差   | 可以反应信号总体偏差状况,是总体偏高还是偏低             |

#### truth只能为float的一些函数
这些函数的输入值中truth只能为float,其他的与上一种函数相同,此时estimates参数也只能是多次对同一情况的估计

| 函数名称                |  返回值含义  | 作用                      |
| ------------------- | :-----: | ----------------------- |
| reltave_error_pct() | 相对误差百分比 | 反应每一次的估计值与实际值偏差(返回的是数组) |
| max_abs_error()     | 最大绝对误差  | 用来分析极端情况                |

### metrics.std_dev(estimates)
返回估计数据的标准差,用于分离系统误差和随机误差,观察噪声情况

#### 参数
**estimates**: `np.ndarray`, 估计值数组,防止偶然误差(多次对同一情况进行估计)

#### 返回
**out**: `float`: 返回数组的标准差

### 波形误差类
返回两路信号的波形误差,测量信号相关性等内容
#### 参数
**sig_est**: `np.ndarray` 生成的信号
**sig_true**: `np.ndarray` 理想信号
#### 返回
**out**: `float`
#### 波形误差测量函数表
调用时,前面应加metrics,如`metrics.signal_rmse()`

| 函数名称                 |    返回值含义     | 作用                      |
| -------------------- | :----------: | ----------------------- |
| signal_rmse()        |  两路信号的均方误差   | 用于评估重建信号的质量             |
| signal_correlation() |  两路信号的相关系数   | 越接近1说明两路信号相关性越强(越相似)    |
| signal_nmse_db()     | 两路信号的归一化均方误差 | 评估重建信号质量                |
| compute_snr()        |    计算信噪比     | 计算信号的信噪比,需要一路干净(无噪声)的信号 |
### metrics.estimate_noise_floor(spectrum, signal_bins)

用于计算信号的噪声底
>此函数与peak_search中的estimate_noise_floor有很大不同,这个需要已知信号的频谱峰(因为是从已知信号计算噪声底),而peak_search中的是从未知信号中估计噪声底大小

#### 参数
**spectrum**: 信号频谱,需要dB谱
**signal_bins**: 信号bin列表
#### 返回
**out**: `float`, 计算得到的噪声底(dB)

## 测试脚本
test文件夹中有一些测试以上功能的测试脚本,以下为其文件名及其作用。

**wave_generate_test.py**: 测试波形生成功能

**test_windows.py**: 测试窗函数生成功能与窗函数基本参数

**test_peak_search.py**: 测试频谱峰值搜寻功能

**test_freq_amplitude_phase.py**: 测试频率,幅度,相位估计算法

