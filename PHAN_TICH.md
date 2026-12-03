# Phân tích và thiết kế: mã xác thực theo bộ đếm

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Kết quả bình thường | Trường hợp biên |
|---|---|---|---|
| `otp_value_v1(seed, counter, mod)` | Các số nguyên `seed`, `counter >= 0`, `mod >= 1` | Số nguyên `seed^counter % mod` | `counter=0`: `1 % mod`; `mod=1`: `0`; `seed > mod`: lấy dư sau chuẩn hóa; hàm tính nhận miền hợp lệ |
| `otp_value_v2(seed, counter, mod)` | Như v1 | Cùng kết quả với v1 | Cùng các trường hợp biên; hỗ trợ bộ đếm lớn hiệu quả |
| `otp_message(seed, counter, mod)` | Các số nguyên `seed`, `counter`, `mod` | Chuỗi chứa bộ đếm và mã 6 chữ số, đệm số 0 bên trái | `counter < 0`: `Bộ đếm không hợp lệ.`; `mod < 1` hoặc `mod > 1.000.000`: `Cấu hình thiết bị không hợp lệ.`; bộ đếm 0, mod 1, seed lớn và bộ đếm lớn đều xử lý được |

`otp_message` kiểm tra bộ đếm âm trước cấu hình. Với dữ liệu hợp lệ, hàm chọn v2 để tính và định dạng số bằng `:06d`.

## 2. Giải pháp 1: nhân lặp

**Ý tưởng:** Bắt đầu từ `1 % mod`, nhân với `seed % mod` đúng `counter` lần và lấy dư ngay sau mỗi phép nhân. Đây là cách đơn giản, không dùng call stack; số phép nhân tăng tuyến tính theo bộ đếm.

Với ví dụ `seed=7`, `counter=3`, `mod=1.000.000`: `1 -> 7 -> 49 -> 343`, kết quả `343`.

```text
kết_quả = 1 % mod
cơ_số = seed % mod
lặp counter lần:
    kết_quả = (kết_quả * cơ_số) % mod
trả kết_quả
```

Không dùng đệ quy nên không có trường hợp cơ sở đệ quy hay call stack; vòng lặp dừng sau đúng `counter` lượt.

## 3. Giải pháp 2: lũy thừa nhanh lặp

**Ý tưởng:** Viết bộ đếm ở dạng nhị phân. Mỗi lượt, nếu bit cuối là 1 thì nhân cơ số hiện tại vào kết quả; sau đó chia đôi số mũ và bình phương cơ số. Mỗi lượt làm bộ đếm giảm ít nhất một nửa, nên số lượt chỉ tăng theo số bit của bộ đếm.

Với `seed=7`, `counter=3`, `mod=1.000.000`: bắt đầu `kết_quả=1`, `cơ_số=7`, `số_mũ=3`; bit cuối là 1 nên kết quả thành 7, số mũ còn 1 và cơ số bình phương thành 49; lượt kế tiếp kết quả thành 343, số mũ về 0.

```text
kết_quả = 1 % mod
cơ_số = seed % mod
số_mũ = counter
trong khi số_mũ > 0:
    nếu số_mũ lẻ: kết_quả = (kết_quả * cơ_số) % mod
    số_mũ = số_mũ // 2
    nếu số_mũ > 0: cơ_số = (cơ_số * cơ_số) % mod
trả kết_quả
```

Không dùng đệ quy; không có call stack phụ tăng theo bộ đếm. Mọi phép nhân đều lấy dư ngay, nên số trung gian không vượt quá tích của hai số nhỏ hơn `mod`.

## 4. Đo thời gian và số lời gọi

Đo bằng `timeit`, trung bình mỗi lần gọi. Với các bộ đếm 100–800, mỗi cấu hình chạy 1.000 lần; với v2 ở bộ đếm lớn, chạy 10.000 lần. Số liệu làm tròn đến micro giây, có thể dao động theo tải máy.

| `counter` | v1 nhân lặp (ms/lần) | v2 lũy thừa nhanh (ms/lần) | Lượt lặp v1 / v2 |
|---:|---:|---:|---:|
| 100 | 0.004699 | 0.000737 | 100 / 7 |
| 200 | 0.007196 | 0.000971 | 200 / 8 |
| 400 | 0.015174 | 0.000835 | 400 / 9 |
| 800 | 0.031605 | 0.000874 | 800 / 10 |
| 1.000.000 | Không đo (tăng tuyến tính) | 0.001730 | — / 20 |
| 1.000.000.000 | Không đo (tăng tuyến tính) | 0.002972 | — / 30 |

Hai giải pháp đều lặp, không có lời gọi hàm đệ quy. Số lượt v2 là số vòng của vòng lặp, không phải số lần gọi hàm; 20 và 30 lần tương ứng số bit của các bộ đếm. Thời gian v1 đo ở bộ đếm lớn không hữu ích vì phải lặp đến một tỷ lần, nên không chạy phép đo đó.

**Môi trường đo:** Python 3.14.5 64-bit; Windows 11; Intel Core i7-13620H.

## 5. So sánh

| Tiêu chí | Giải pháp 1: nhân lặp (v1) | Giải pháp 2: lũy thừa nhanh (v2) |
|---|---|---|
| Thời gian | `O(counter)` | `O(log counter)` |
| Bộ nhớ phụ, kể cả call stack | `O(1)`; không đệ quy | `O(1)`; không đệ quy |
| Kết quả đo | Tăng theo bộ đếm: 0.004699 ms ở 100, 0.031605 ms ở 800 | Khoảng 0.0007–0.0010 ms ở 100–800; khoảng 0.003 ms ở một tỷ |
| Dễ đọc, dễ bảo trì | Rất trực tiếp, dễ kiểm tra | Cần hiểu biểu diễn nhị phân và phép bình phương, nhưng vẫn dùng vòng lặp ngắn |
| Phù hợp bối cảnh | Chỉ hợp với bộ đếm nhỏ; một tỷ lượt nhân không đạt yêu cầu thời gian | Phù hợp bộ xử lý yếu và bộ đếm lớn; ít phép nhân, không tăng call stack |

**Lựa chọn:** `otp_message` dùng v2. Kết quả đo cho thấy bộ đếm một tỷ vẫn mất khoảng 0.003 ms mỗi lần trên máy đo, trong khi v1 cần một tỷ lượt. V2 cũng giữ bộ nhớ phụ hằng số và không gặp `RecursionError`. V1 được giữ làm lời giải đối chiếu dễ hiểu.

## 6. Chạy tay `seed=3`, `counter=13`, `mod=1000`

### v1: nhân lặp

| Lượt | Giá trị sau khi nhân và lấy dư |
|---:|---:|
| Bắt đầu | `1` |
| 1 | `1 * 3 % 1000 = 3` |
| 2 | `3 * 3 % 1000 = 9` |
| 3 | `9 * 3 % 1000 = 27` |
| 4 | `27 * 3 % 1000 = 81` |
| 5 | `81 * 3 % 1000 = 243` |
| 6 | `243 * 3 % 1000 = 729` |
| 7 | `729 * 3 % 1000 = 187` |
| 8 | `187 * 3 % 1000 = 561` |
| 9 | `561 * 3 % 1000 = 683` |
| 10 | `683 * 3 % 1000 = 49` |
| 11 | `49 * 3 % 1000 = 147` |
| 12 | `147 * 3 % 1000 = 441` |
| 13 | `441 * 3 % 1000 = 323` |

Tổng cộng **13 phép nhân**; kết quả `323`.

### v2: lũy thừa nhanh

| Vòng | Số mũ đầu vòng | Kết quả sau vòng | Cơ số sau bình phương |
|---:|---:|---:|---:|
| 1 | 13 | `1 * 3 % 1000 = 3` | `3 * 3 % 1000 = 9` |
| 2 | 6 | `3` (bit cuối 0) | `9 * 9 % 1000 = 81` |
| 3 | 3 | `3 * 81 % 1000 = 243` | `81 * 81 % 1000 = 561` |
| 4 | 1 | `243 * 561 % 1000 = 323` | Không cần bình phương khi số mũ đã về 0 |

Tổng cộng **6 phép nhân** (3 nhân vào kết quả và 3 bình phương); kết quả `323`. Kết quả hai giải pháp giống nhau.

## 7. Kiểm tra

`python ma_xac_thuc.py` in đúng 7 dòng trong kịch bản đề bài. `python kiem_tra.py` đạt 6/6 mục, bao gồm các trường hợp biên trên cả hai hàm tính và hai bộ đếm lớn qua thông báo đã chọn.
