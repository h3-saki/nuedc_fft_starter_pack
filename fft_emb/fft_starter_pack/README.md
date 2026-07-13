# 电赛fft新手包-嵌入式包
一个能覆盖电赛(NUEDC)需求的FFT分析新手包的嵌入式实现部分

# Features
- 幅度谱寻峰
- 估算噪声底
- 复数谱转线性谱
- 线性谱转db谱
- 对于不同窗函数的插值算法

# Usage
## spectrum_processing.h
### get_lenar_amp_spectrum
```c
void get_linear_amp_spectrum(const float32_t *pSrc, float32_t *pDst,
                             uint32_t numSamples); // 获得线性幅度谱
```
由复数谱获得线性幅度谱

#### 参数
**pSrc**: 复数谱数组指针(CMSIS-DSP复数谱的数组长度大小为fft点数的两倍)
**pDst**: 目标输出数组指针,大小为fft_length(比如1024点fft这个数组大小就是1024点)
**numSamples**: FFT样本点数,不是复数谱的长度

#### 用例
```c
float32_t complex_buff[2048];
float32_t linear_buff[1024];
get_linear_amp_spectrum(complex_buff, linear_buff, 1024);
```
### get_db_spectrum

```c
void get_db_spectrum(const float32_t *pSrc, float32_t *pDst, uint32_t blockSize,
                     float32_t *pBuffer); // 获取db谱
```
由线性谱推算dB谱的函数
pSrc和pDst不能是同一数组,此函数不能作为原位函数使用
#### 参数
**pSrc**: 线性谱数组指针,长度blockSize
**pDst**: dB谱数组指针,长度blockSize
**pBuffer**: buffer数组指针,长度blockSize
**blcokSize**: 以上三个的数组长度

#### 用例
```c
float32_t linear_buff[1024];
float32_t db_buff[1024];
float32_t buffer[1024];
get_db_spectrum(linear_buff, db_buff, 1024, buffer);
```

### estimate_noise_floor
```c
float32_t estimate_noise_floor(const float32_t *pSrc, uint32_t blockSize,
                               float32_t *pBuffer);
```

#### 参数
**pSrc**: 线性谱数组指针,长度blockSize
**pBuffer**: buffer数组指针,长度blockSize
**blockSize**: 以上两个的数组长度

#### 返回
`float32` 信号数组的噪声底,单位dB

### fine_peaks
```c
void find_peaks(const float32_t *pDBspectrum, float32_t noise_floor,
                uint32_t mainlobe_width, uint32_t blockSize,
                float32_t margin_dB, uint32_t *pDst,
                float32_t *pBuffer); // 在原始频谱中找到真实的频谱峰值
```

#### 参数
**pDBspectrum**: dB谱数组指针,长度blockSize
**noise_floor**: 信号的噪声底,单位dB
**mainlobe_width**: 窗函数主瓣宽度,可以靠查窗函数表获得,也可以自己俺寻思设定
**blockSize**: DBspectrum和Buffer数组的长度
**margin_dB**: 超过噪声底多少dB不会被滤除
**pDst**: 目标数组,数组中记载的是幅度谱中有效bin的索引,长度需要大于等于 blockSize / 4(向上取整)
**pBuffer**: buffer数组指针,长度blockSize

#### 用例
```c
float32_t index_buff[1024];
float32_t db_buff[1024];
float32_t buffer[1024];
noise_floor_estimated = -30.0f;
  find_peaks(db_buff, noise_floor_estimated, 3.0f, 1024, 10.0f,
             index_buff, buffer);
```
## estimaters.h

### estimate_freq_amplitude_phase
```c
EstimateData estimate_freq_amplitude_phase(const float32_t *pSrc,
                                           const uint32_t blockSize,
                                           const uint32_t peak_bin,
                                           const uint32_t fs_hz,
                                           const uint32_t window_type,
                                           const uint32_t algorithm_type);
```
根据复数谱进行插值,得到估计的频率,幅值域相位

#### 参数
**pSrc**: 复数谱指针,长度2倍fftlength
**blockSize**: 复数谱的长度
**peak_bin**: 要估计频率/幅度/相位的频率bin索引(幅度谱索引i,与复数谱索引j的换算关系是j=2i)
**fs_hz**: 采样率
**window_type**: 窗函数常量,目前支持输入 RECT | HANN | HAMMING | BLACKMAN | BLACKMANHARRIS | FLATTOP
**algorithm_type**: 算法常量,支持算法
RIFE | CANDAN | GRANKE | OFFELLI | ANDRIA_BLACKMAN | AGREZ | ANDRIA_FLATTOP | AUTO | PARABOLIC
建议直接选auto,如果想要手动选算法可以对照这张表

| 窗函数            | 可用算法            | auto            | 推荐使用算法    |
| -------------- | --------------- | --------------- | --------- |
| rect           | rife, candan    | candan          | candan    |
| hann           | granke          | granke       | granke    |
| hamming        | offelli         | parabolic         | parabolic |
| blackman       | andria_blackman | parabolic | parabolic |
| blackmanharris | agrez           | parabolic       | parabolic |
| flattop        | andria_flattop  | parabolic  | 都测不准,不推荐  |

#### 返回
返回一个结构体
```c
typedef struct {
  float32_t freq_estimated;
  float32_t amplitude_estimated;
  float32_t phase_estimated;
} EstimateData;
```
**freq_estimated**: 算法估计出的频率值(单位Hz)
**amplitude_estimated**: 算法估计出的幅值(单位与输入幅度保持一致)
**phase_estimated**: 算法估计出的相位(单位rad)
