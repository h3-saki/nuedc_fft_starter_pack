#include "estimaters.h"
#include "file.h"
#include <stdio.h>
#define FFT_LENGTH 1024
#define FFT_LENGTH_CMP (FFT_LENGTH * 2)

static const char *prefix = "data/data";
static const uint32_t input_id = 0;
static const uint32_t fft_length_cmp = FFT_LENGTH_CMP;

static float32_t read_buff[FFT_LENGTH_CMP];
int main(void) {
  read_file(prefix, input_id, fft_length_cmp, read_buff);
  EstimateData result = estimate_freq_amplitude_phase(read_buff, fft_length_cmp,
                                                      51, 1e6, HANN, AUTO);
  printf("estimated freq%f\n", result.freq_estimated);
  printf("estimated amplitude%f\n", result.amplitude_estimated);
  printf("estimated phase%f\n", result.phase_estimated);
}
