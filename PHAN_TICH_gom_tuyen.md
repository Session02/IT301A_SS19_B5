# Phân tích lỗi: `find_route` (GHN, máy gom đơn đứng yên)

> Đề không kèm file test, nên 4 test trong `test_gom_tuyen.py` là mình tự viết (có giới hạn thời gian để phát hiện hàm treo).

Dùng `routes = ["BT-02", "Q1-01", "Q1-07", "Q3-02", "TD-05", "TD-11"]` (vị trí 0..5).
Mã cũ có **hai lỗi**: `lo = mid` và `hi = mid` (đáng lẽ `mid + 1` và `mid - 1`).

## 1. Chạy tay mã cũ với `TD-11` (giới hạn 5 vòng)

| Vòng | lo | hi | mid | routes[mid] | Quyết định | Độ dài `hi-lo+1` trước → sau |
|---|---|---|---|---|---|---|
| 1 | 0 | 5 | 2 | Q1-07 | < TD-11, `lo = mid` = 2 | 6 → 4 |
| 2 | 2 | 5 | 3 | Q3-02 | < TD-11, `lo = 3` | 4 → 3 |
| 3 | 3 | 5 | 4 | TD-05 | < TD-11, `lo = 4` | 3 → 2 |
| 4 | 4 | 5 | 4 | TD-05 | < TD-11, `lo = mid` = 4 (không đổi) | 2 → **2** |
| 5 | 4 | 5 | 4 | TD-05 | giống hệt vòng 4 | 2 → **2** |

Từ vòng 4, `lo`, `hi` đứng yên nên lặp mãi.

## 2. Câu hỏi soát lỗi nào trả lời "không"

Câu 3: "đoạn có ngắn đi ít nhất một phần tử sau mỗi vòng không?". Trả lời **không** từ **vòng 4**: đoạn còn 2 phần tử thì `mid == lo`, `routes[mid] < route` nên `lo = mid` giữ nguyên `lo`. Dòng gây ra: **`lo = mid`** (nhánh `elif routes[mid] < route`).

## 3. Chỉ sửa `lo = mid + 1`, chạy tay `AA-00`

| Vòng | lo | hi | mid | routes[mid] | Quyết định | Độ dài |
|---|---|---|---|---|---|---|
| 1 | 0 | 5 | 2 | Q1-07 | > AA-00, `hi = mid` = 2 | 6 → 3 |
| 2 | 0 | 2 | 1 | Q1-01 | > AA-00, `hi = 1` | 3 → 2 |
| 3 | 0 | 1 | 0 | BT-02 | > AA-00, `hi = mid` = 0 | 2 → 1 |
| 4 | 0 | 0 | 0 | BT-02 | > AA-00, `hi = mid` = 0 (không đổi) | 1 → **1** |

Hàm **vẫn không dừng**. Dòng lỗi thứ hai: **`hi = mid`** (nhánh `else`); phải là `hi = mid - 1`.

## 4. Vì sao `Q1-07`, `BT-02`, `Q1-01` không bị treo

Hai lỗi chỉ làm treo khi đoạn đã co đến 1-2 phần tử mà **chưa gặp mã**. Ba mã này có trong list và được tìm thấy trước lúc đó: `Q1-07` ở vòng 1 (mid = 2); `BT-02`: mid 2 → `hi = 2`, mid 1 → `hi = 1`, mid 0 là khớp; `Q1-01`: mid 2 → `hi = 2`, mid 1 là khớp. Mã nằm cuối list (`TD-11`) hay mã không có (`Q2-04`, `AA-00`) phải co đoạn đến cùng nên bị treo. Mình chạy mã cũ có giới hạn vòng: ba mã đầu ra 2, 0, 1; ba mã còn lại **treo** (kể cả `Q2-04`).

## 5. Chứng minh hàm luôn dừng sau khi sửa

Gọi độ dài đoạn là `d = hi - lo + 1` (`d >= 1` khi vào vòng lặp). Mỗi vòng chưa tìm thấy, `mid` nằm trong `[lo, hi]` và `routes[mid]` đã khác `route`, nên:
- nếu `routes[mid] < route` thì `lo` mới = `mid + 1 > lo`, đoạn mới `[mid+1, hi]` mất ít nhất phần tử `mid`;
- ngược lại `hi` mới = `mid - 1 < hi`, đoạn mới `[lo, mid-1]` cũng mất phần tử `mid`.

Vậy `d` giảm ít nhất 1 mỗi vòng, là số nguyên không âm, nên sau hữu hạn vòng `d = 0` tức `lo > hi` và hàm trả `None`.

## 6. List 500 tuyến cần tối đa bao nhiêu vòng

Mỗi vòng đoạn dài `d` còn tối đa `d // 2` hoặc `(d - 1) // 2 + ...`, tức xấp xỉ một nửa. Trường hợp xấu nhất: 500 → 250 → 125 → 62 → 31 → 15 → 7 → 3 → 1 → 0. Vòng thứ 9 xét đoạn một phần tử rồi mới hết. Công thức: `floor(log2(500)) + 1 = 8 + 1 = 9` vòng (vì 2⁸ = 256 < 500 < 512 = 2⁹). Mình đã đếm thực tế trên 500 tuyến (tìm từng tuyến và nhiều mã không có): tối đa **9** vòng, test 4 cũng kiểm tra điều này.

## 7. Độ phức tạp

- Thời gian **O(log n)** (đoạn giảm một nửa mỗi vòng).
- Bộ nhớ phụ **O(1)** (chỉ vài biến `lo`, `hi`, `mid`, không sao chép list).

## 8. Sáu bộ dữ liệu thử (đã chạy thật)

| # | Đầu vào | Mong đợi | Kết quả thật |
|---|---|---|---|
| 1 | list rỗng, tìm `Q1-01` | None | None |
| 2a | `["M"]`, tìm `A` (nhỏ hơn) | None | None |
| 2b | `["M"]`, tìm `Z` (lớn hơn) | None | None |
| 3a | `["B", "D"]`, tìm `B` | 0 | 0 |
| 3b | `["B", "D"]`, tìm `D` | 1 | 1 |
| 4 | 6 tuyến mẫu, tìm `BT-02` (đầu) | 0 | 0 |
| 5 | 6 tuyến mẫu, tìm `TD-11` (cuối) | 5 | 5 |
| 6 | 6 tuyến mẫu, tìm `Q2-04` (không có) | None | None |

(Bản cũ, chạy có giới hạn vòng: #1, #3a, #4 đúng; #2a, #2b, #3b, #5, #6 **treo**.)

## 9. Kiểm tra

`python gom_tuyen.py` in đúng 6 dòng của đề; `pytest -q`: 4 test xanh (mình tự viết).
