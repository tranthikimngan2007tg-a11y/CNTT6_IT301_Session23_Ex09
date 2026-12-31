# Phân tích và thiết kế: bảng test cho hàm lọc hàng sắp hết

**Mức AI: AI-0 (tự làm, không dùng AI).**

## 1. Input / Output

Quy ước: mỗi dòng của bảng test có dạng `case = ((stock, threshold), expected)`, trong đó `stock` là `list[tuple[str, int]]` các cặp `(mã hàng, số tồn)`, `threshold` là số nguyên ngưỡng, `expected` là `list[str]` các mã hàng kỳ vọng. `GROUPS = ["rỗng", "một phần tử", "có trùng", "đã xếp hoặc đảo ngược", "không tồn tại"]`.

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Hành vi trong các bẫy |
|---|---|---|---|
| `groups_of` | `case` gồm `stock`, `threshold`, `expected` | `list[str]` tên các nhóm biên mà dòng thuộc về, theo đúng thứ tự của `GROUPS`; có thể rỗng nếu dòng không thuộc nhóm nào; không sửa `case` | Bẫy 1: một dòng thuộc nhiều nhóm thì trả đủ các tên theo thứ tự `GROUPS` (ví dụ `[("C", 6), ("B", 6), ("A", 6)]`, ngưỡng 5, `expected = []` trả `["có trùng", "đã xếp hoặc đảo ngược", "không tồn tại"]`); dòng không thuộc nhóm nào trả `[]`. `stock` rỗng chỉ thuộc "rỗng", không thuộc "không tồn tại"; `stock` một phần tử không thuộc "đã xếp hoặc đảo ngược" (nhóm này cần từ hai dòng trở lên); "có trùng" xét trùng **số tồn**, không phải trùng mã |
| `missing_groups` | `cases`: `list` các dòng test | `list[str]` các nhóm trong `GROUPS` chưa có dòng nào thuộc về, giữ thứ tự `GROUPS`; `[]` nếu đủ cả năm nhóm | `cases = []` trả về toàn bộ `GROUPS`; nhiều dòng cùng thuộc một nhóm chỉ tính một lần; một dòng thuộc nhiều nhóm đóng góp tất cả nhóm của nó; dòng không thuộc nhóm nào không đóng góp gì; không sửa `cases` |
| `first_kill` | `cases`: `list` các dòng test; `func`: hàm nhận `(stock, threshold)` và trả `list` mã | Số thứ tự (từ 1) của dòng **đầu tiên** làm `func` trả khác `expected`; `None` nếu mọi dòng đều trả đúng; `cases = []` trả `None` | Bẫy 2: nếu `func` ném bất kỳ `Exception` nào (ví dụ `ValueError` của bản lỗi 3 trên `stock` rỗng) thì coi như dòng đó bắt được lỗi và trả số thứ tự của nó, không để exception lan ra ngoài. Bẫy 3: truyền **bản sao** `list(stock)` cho `func`, nên hàm phá hủy dữ liệu (như `stock.clear()`) không làm thay đổi bảng test gốc. Bẫy 4: nếu `expected` ghi sai thì `func` đúng cũng bị trả về là dòng bắt được (dòng sai) chứ không bị bỏ qua |
| `table_report` | `cases`: `list` dòng test; `reference`: hàm đúng; `buggy`: `list` hàm lỗi | `list[str]` gồm: dòng đầu `"<n> dòng, bản đúng: đạt cả"` hoặc `"<n> dòng, bản đúng: sai ở dòng <k>"`; dòng hai `"nhóm còn thiếu: không"` hoặc `"nhóm còn thiếu: <danh sách, cách nhau bởi dấu phẩy>"`; sau đó mỗi hàm lỗi thứ `i` một dòng `"bản lỗi <i>: LỌT"` hoặc `"bản lỗi <i>: bị bắt ở dòng <k>"` | Bẫy 2: bản lỗi ném exception vẫn được báo `"bị bắt ở dòng <k>"`, các bản lỗi sau vẫn được đánh giá tiếp. Bẫy 3: các hàm lỗi phá dữ liệu không làm hỏng `cases`, nhờ `first_kill` truyền bản sao. Bẫy 4: `expected` sai làm dòng đầu ghi `"sai ở dòng <k>"`, báo cáo vẫn tiếp tục. `buggy = []` chỉ trả hai dòng đầu; `cases = []` cho `"0 dòng, bản đúng: đạt cả"`, thiếu toàn bộ nhóm và mọi bản lỗi đều `LỌT` |

## 2. Bốn bản lỗi

| Bản lỗi | Dòng lệnh sai | Nhóm biên | Dữ liệu nhỏ nhất làm lộ lỗi | Kết quả sai / kết quả đúng |
|---|---|---|---|---|
| 1 (`low_stock_v1`) | Dòng 13: `return sorted(code for code, quantity in stock if quantity <= threshold)` — dùng `<=` thay vì `<` | Đúng trên biên ngưỡng (hàng có tồn **bằng** `threshold`), thường lộ ở nhóm "không tồn tại" | `stock = [("A", 5)]`, `threshold = 5` (một phần tử, không có hàng nào tồn nhỏ hơn ngưỡng) | Bản lỗi 1 trả `["A"]`; đúng là `[]` |
| 2 (`low_stock_v2`) | Dòng 18: `return [code for code, quantity in stock if quantity < threshold]` — thiếu `sorted(...)` | "đã xếp hoặc đảo ngược": các mã đưa vào theo thứ tự giảm dần nên kết quả không được xếp tăng dần | `stock = [("B", 1), ("A", 2)]`, `threshold = 5` | Bản lỗi 2 trả `["B", "A"]`; đúng là `["A", "B"]` |
| 3 (`low_stock_v3`) | Dòng 23: `if min(quantity for code, quantity in stock) >= threshold:` — gọi `min()` trên generator rỗng khi `stock` rỗng | "rỗng" | `stock = []`, `threshold = 5` | Bản lỗi 3 ném `ValueError: min() iterable argument is empty`; đúng là `[]`. Với `stock` khác rỗng, bản lỗi 3 cho kết quả giống hàm đúng |
| 4 (`low_stock_v4`) | Dòng 30: `return sorted(code for code, quantity in stock if 0 < quantity < threshold)` — điều kiện `0 < quantity` loại mất hàng tồn 0 | Biên tồn bằng 0 (hàng hết hẳn phải được đưa vào), ví dụ nhóm "một phần tử" hoặc "có trùng" | `stock = [("A", 0)]`, `threshold = 5` | Bản lỗi 4 trả `[]`; đúng là `["A"]` |

Ghi chú: trong cả bốn bản lỗi, phần đúng của hàm phải trả danh sách mã có `quantity < threshold` theo thứ tự mã tăng dần; hàng tồn 0 vẫn thỏa `0 < threshold` (với `threshold > 0`) nên phải xuất hiện.

## 3. Thiết kế bảng CASES

Bảng `CASES` gồm 5 dòng, mỗi dòng là một test riêng và không trùng lặp:

| Dòng | `stock` | `threshold` | Kết quả mong đợi (tính tay) | Nhóm biên | Bắt bản lỗi |
|---:|---|---:|---|---|---|
| 1 | `[]` | 5 | `[]` — không có mã nào để lọc | rỗng | Bản lỗi 3 (gọi `min()` trên `stock` rỗng → `ValueError`) |
| 2 | `[("SP01", 1)]` | 5 | `["SP01"]` — `1 < 5` | một phần tử | Không bắt bản lỗi nào; dữ liệu cơ bản hợp lệ |
| 3 | `[("SP02", 5), ("SP01", 6), ("SP03", 7)]` | 5 | `[]` — tồn 5, 6, 7 đều không nhỏ hơn 5; `SP02` đúng bằng ngưỡng nên không lấy | không tồn tại (`stock` khác rỗng, `expected` rỗng; mã SP02, SP01, SP03 không xếp tăng/giảm; tồn không trùng) | Bản lỗi 1 (dùng `<=` nên lấy thêm `SP02`, trả `["SP02"]`) |
| 4 | `[("SP02", 0), ("SP01", 0)]` | 5 | `["SP01", "SP02"]` — cả hai tồn 0 đều nhỏ hơn 5, sắp theo mã tăng dần | có trùng (cùng tồn 0) và đã xếp hoặc đảo ngược (SP02 > SP01, giảm dần) | Bản lỗi 2 (trả `["SP02", "SP01"]` chưa sắp xếp) và bản lỗi 4 (bỏ qua tồn 0 nên trả `[]`) |
| 5 | `[("SP02", 4), ("SP01", 1), ("SP03", 5), ("SP04", 0)]` | 5 | `["SP01", "SP02", "SP04"]` — các hàng tồn nhỏ hơn 5 là SP02 (4), SP01 (1), SP04 (0); sắp theo mã tăng dần | Không thuộc nhóm nào (4 dòng, tồn 4; 1; 5; 0 không trùng; mã SP02, SP01, SP03, SP04 không tăng cũng không giảm; `expected` khác rỗng) | Bắt bản lỗi 1 (lấy thêm SP03 tồn 5), bản lỗi 2 (trả `["SP02", "SP01", "SP04"]`), bản lỗi 4 (bỏ SP04 tồn 0) — là lớp dự phòng vì các bản lỗi đã bị các dòng trước bắt |

Kiểm tra độ phủ:

- Đủ năm nhóm: dòng 1 → "rỗng"; dòng 2 → "một phần tử"; dòng 4 → "có trùng" và "đã xếp hoặc đảo ngược"; dòng 3 → "không tồn tại". Vậy `missing_groups(CASES) == []`.
- Bản lỗi 1 bị bắt đầu tiên ở dòng 3; bản lỗi 2 ở dòng 4; bản lỗi 3 ở dòng 1; bản lỗi 4 ở dòng 4.
- Dòng 5 cố ý không thuộc nhóm nào (Bẫy 1) nhưng vẫn là một test hợp lệ, giúp kiểm tra thêm biên 0, biên đúng ngưỡng và thứ tự mã khi dữ liệu lộn xộn.
- Cả 5 dòng đều đúng với `low_stock`: `first_kill(CASES, low_stock) is None`.
- **Bẫy 5 (đủ nhóm chưa chắc đủ mạnh):** nếu bảng chỉ đủ năm nhóm mà không có dòng nào chứa hàng tồn **đúng bằng ngưỡng** thì bản lỗi 1 (`<=`) vẫn lọt; nếu không có dòng nào chứa hàng tồn **bằng 0** thì bản lỗi 4 vẫn lọt. Bảng trên cố ý đưa tồn đúng ngưỡng vào dòng 3 và dòng 5 (để bắt bản lỗi 1), đưa tồn 0 vào dòng 4 và dòng 5 (để bắt bản lỗi 4), và đưa hai mã tồn thấp theo thứ tự giảm dần vào dòng 4 (để bắt bản lỗi 2).

## 4. Giải thuật first_kill và lưu đồ

**Giải thuật `first_kill(cases, func)`:**

- **B1.** Chuẩn bị duyệt `cases` từ đầu; đặt số thứ tự `index = 0`. Nếu `cases` rỗng thì không vào vòng lặp và trả `None`.
- **B2.** Lấy dòng kế tiếp trong `cases`; tăng `index` lên 1; tách `((stock, threshold), expected)`.
- **B3.** Tạo bản sao `stock_copy = list(stock)` để bảo vệ bảng test gốc (Bẫy 3). Các phần tử bên trong là tuple `(mã, tồn)` bất biến nên bản sao nông là đủ.
- **B4.** Gọi `result = func(stock_copy, threshold)` trong khối `try`:
  - Nếu có `Exception` (Bẫy 2), trả ngay `index` — dòng này đã bắt được lỗi.
- **B5.** Nếu `result != expected`, trả ngay `index` — dòng này bắt được lỗi (kể cả khi `expected` bị ghi sai, Bẫy 4).
- **B6.** Nếu còn dòng tiếp theo, quay lại B2.
- **B7.** Hết `cases` mà không có dòng nào sai hoặc báo lỗi: trả `None`.

**Lưu đồ:**

```text
Bắt đầu: first_kill(cases, func), index = 0
  │
  ▼
┌──────────────────────────────────┐
│ Còn dòng nào trong cases?        │── Không ──► Trả về None ──► Kết thúc
└────────────────┬─────────────────┘
                 │ Có
                 ▼
B2: index += 1; lấy ((stock, threshold), expected)
                 │
                 ▼
B3: stock_copy = list(stock)
                 │
                 ▼
B4: gọi func(stock_copy, threshold) trong try
                 │
        ┌────────┴─────────┐
        │ Có Exception?    │── Có ──► Trả về index ──► Kết thúc
        └────────┬─────────┘
                 │ Không
                 ▼
B5: result != expected? ── Có ──► Trả về index ──► Kết thúc
                 │ Không
                 └──────────────► quay lại B2 (kiểm tra còn dòng?)
```

## 5. Kiểm chứng

Chạy `python bang_test_ton_kho.py` cho kết quả đúng mẫu của đề:

```plaintext
Bảng của đồng nghiệp:
  2 dòng, bản đúng: đạt cả
  nhóm còn thiếu: rỗng, một phần tử, có trùng, không tồn tại
  bản lỗi 1: LỌT
  bản lỗi 2: LỌT
  bản lỗi 3: LỌT
  bản lỗi 4: LỌT
Bảng của bạn:
  5 dòng, bản đúng: đạt cả
  nhóm còn thiếu: không
  bản lỗi 1: bị bắt ở dòng 3
  bản lỗi 2: bị bắt ở dòng 4
  bản lỗi 3: bị bắt ở dòng 1
  bản lỗi 4: bị bắt ở dòng 4
```

Chạy `pytest -q`: **9 passed** (cả 9 test có sẵn đều xanh, gồm kiểm tra bảng `CASES` đủ 5–8 dòng, không trùng, đủ năm nhóm, đúng với `low_stock` và bắt được cả bốn bản lỗi; kiểm tra `first_kill` không làm hỏng bảng khi hàm thử xóa `stock`; kiểm tra `table_report` báo đúng khi `expected` sai).
