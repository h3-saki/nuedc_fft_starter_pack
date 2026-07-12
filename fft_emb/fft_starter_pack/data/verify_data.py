import numpy as np
import matplotlib.pyplot as plt

fs_hz = 1e6
n_pts = 1024
f1 = open("data0.txt", "r")
dsp_img_list = f1.readlines()
f1.close()
f2 = open("data1.txt", "r")
index_list = f2.readlines()
f2.close()
numpy_img_list = np.zeros(len(dsp_img_list) // 2, dtype=complex)
for i in range((len(dsp_img_list) - 1) // 2):
    numpy_img_list[i] += float(dsp_img_list[2 * i])
    numpy_img_list[i] += float(dsp_img_list[2 * i + 1]) * (0 + 1j)

linar_specturm = np.abs(numpy_img_list)

result_list = np.zeros(len(linar_specturm))
for i in index_list:
    j = int(i)
    if j:
        result_list[j] = linar_specturm[j]
freq_axis = np.arange(-1 * fs_hz / 2, fs_hz / 2, fs_hz / n_pts)
plt.plot(freq_axis, result_list)
# plt.plot(freq_axis, linar_specturm)
plt.xlabel("freq (Hz)")
plt.ylabel("amplitude")
plt.show()
