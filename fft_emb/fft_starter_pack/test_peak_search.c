#include "file.h"
#include "spectrum_processing.h"

#define FFT_LENGTH 1024
#define FFT_LENGTH_CMP (FFT_LENGTH * 2)

static const char *prefix = "data/data";
static const uint32_t input_id = 0;
static const uint32_t output_id = 1;
static const uint32_t fft_length_cmp = FFT_LENGTH_CMP;

static float32_t read_buff[FFT_LENGTH_CMP];
static float32_t linear_buff[FFT_LENGTH];
static float32_t db_buff[FFT_LENGTH];
static float32_t buffer[FFT_LENGTH];
static uint32_t index_buff[FFT_LENGTH];
static float32_t write_buff[FFT_LENGTH];
// 这里为了演示没有做内存优化
int main(void) {
  read_file(prefix, input_id, FFT_LENGTH_CMP, read_buff);
  get_linear_amp_spectrum(read_buff, linear_buff, FFT_LENGTH);
  float32_t noise_floor_estimated =
      estimate_noise_floor(linear_buff, FFT_LENGTH, buffer);
  get_db_spectrum(linear_buff, db_buff, FFT_LENGTH, buffer);
  find_peaks(db_buff, noise_floor_estimated, 3.0f, FFT_LENGTH, 10.0f,
             index_buff, buffer);
  for (uint32_t i = 0; i < FFT_LENGTH; i++) {
    write_buff[i] = (float32_t)index_buff[i];
  }
  write_file(prefix, output_id, FFT_LENGTH, (float32_t *)write_buff);
}
