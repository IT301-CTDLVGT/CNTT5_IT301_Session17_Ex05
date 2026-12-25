# Phân tích lỗi: thứ tự gọi khách lên xe

## 1. Chạy tay mã hiện tại

Dữ liệu đầu vào của kịch bản:

- `app = [("07:05", "V512"), ("07:20", "V430"), ("08:00", "V601")]`
- `counter = [("07:05", "V108"), ("07:40", "V220"), ("09:10", "V305")]`

Trạng thái đầu mỗi vòng lặp `while app and counter` (và `result` cuối vòng):

| Vòng | app còn lại | counter còn lại | Cặp so sánh | result |
|---|---|---|---|---|
| 1 | `[("07:05", "V512"), ("07:20", "V430"), ("08:00", "V601")]` | `[("07:05", "V108"), ("07:40", "V220"), ("09:10", "V305")]` | `("07:05", "V512") <= ("07:05", "V108")` → `False` (rút `V108` từ `counter`) | `["V108"]` |
| 2 | `[("07:05", "V512"), ("07:20", "V430"), ("08:00", "V601")]` | `[("07:40", "V220"), ("09:10", "V305")]` | `("07:05", "V512") <= ("07:40", "V220")` → `True` (rút `V512` từ `app`) | `["V108", "V512"]` |
| 3 | `[("07:20", "V430"), ("08:00", "V601")]` | `[("07:40", "V220"), ("09:10", "V305")]` | `("07:20", "V430") <= ("07:40", "V220")` → `True` (rút `V430` từ `app`) | `["V108", "V512", "V430"]` |
| 4 | `[("08:00", "V601")]` | `[("07:40", "V220"), ("09:10", "V305")]` | `("08:00", "V601") <= ("07:40", "V220")` → `False` (rút `V220` từ `counter`) | `["V108", "V512", "V430", "V220"]` |
| 5 | `[("08:00", "V601")]` | `[("09:10", "V305")]` | `("08:00", "V601") <= ("09:10", "V305")` → `True` (rút `V601` từ `app`) | `["V108", "V512", "V430", "V220", "V601"]` |

Sau vòng 5, `app = []` và `counter = [("09:10", "V305")]`, nên `while app and counter` dừng lại.

**Hai vòng `for` cuối:**

- Vòng `for` thứ nhất (`for time, code in app:`): `app` đã rỗng (`[]`), không lặp lần nào, `result` giữ nguyên.
- Vòng `for` thứ hai (`for time, code in app:`): tiếp tục duyệt lại `app` (đang rỗng) thay vì duyệt `counter`, không lặp lần nào. Phần tử `("09:10", "V305")` trong `counter` bị bỏ qua.
- Kết quả trả về: `["V108", "V512", "V430", "V220", "V601"]`.

## 2. Lỗi cùng giờ đặt

- **Nguyên nhân V108 lên trước V512:** Dòng 6 viết `if app[0] <= counter[0]:` là đang so sánh trực tiếp **cả hai tuple** `(giờ đặt, mã vé)`.
- **Khi giờ đặt bằng nhau, Python so những gì:** Python so sánh tuple lần lượt từ phần tử đầu sang phần tử sau (thứ tự từ điển). Ở vòng 1, phần tử đầu bằng nhau (`"07:05" == "07:05"`), nên Python so tiếp phần tử thứ hai là mã vé: `"V512" <= "V108"`. Vì ký tự `'5' > '1'`, phép so cho kết quả `False`, nhánh `else` được chạy và đưa `V108` lên trước `V512` (vi phạm quy định "mã vé không mang ý nghĩa thứ tự, cùng giờ đặt thì khách ứng dụng lên trước").
- **Cách sửa:** Chỉ so sánh phần tử chỉ số `0` (giờ đặt) của hai tuple:

```python
if app[i][0] <= counter[j][0]:
```

Khi `app[i][0] == counter[j][0]`, điều kiện luôn `True` nên khách mua qua ứng dụng luôn được chọn trước.

## 3. Lỗi bỏ sót khách

- **Dòng gây lỗi:** Dòng 12 (`for time, code in app:`) bị gõ nhầm lặp lại tên list `app` thay vì duyệt phần còn lại của `counter`. Do đó khi `app` hết trước, các vé còn sót trong `counter` (như `V305`) không bao giờ được nối vào `result`.
- **Vì sao lỗi bỏ sót không lộ ra khi quầy hết vé trước ứng dụng:**
  - Nếu `counter` hết trước `app`, lúc thoát vòng `while` thì `counter` đã rỗng (0 phần tử còn lại), nên việc thiếu vòng lặp nối `counter` không làm bỏ sót hành khách nào của quầy.
  - Tuy nhiên, cần lưu ý thêm rằng trong trường hợp đó `app` vẫn còn phần tử, và vì hai vòng `for time, code in app:` chỉ duyệt mà không xóa phần tử khỏi `app`, các vé còn lại của `app` sẽ bị nối vào `result` **hai lần** (lỗi lặp khách thay vì lỗi sót khách).

## 4. Lỗi sửa list vào và cách dùng chỉ số

- **Vì sao dòng in cuối ra `0` và `1`, và vé còn lại ở quầy đúng là `V305`:**
  - Trong Python, `list` là kiểu dữ liệu có thể thay đổi (`mutable`) và được truyền theo tham chiếu. Mã cũ gọi `app.pop(0)` và `counter.pop(0)` làm **xóa trực tiếp phần tử khỏi hai list đầu vào**.
  - Sau 5 vòng `while`, toàn bộ 3 vé của `app` (`V512`, `V430`, `V601`) đã bị rút hết nên `len(app) == 0`. Phía `counter` bị rút 2 vé đầu (`V108`, `V220`) nên còn 1 phần tử (`len(counter) == 1`). Vòng `while` dừng ngay khi `app` rỗng nên phần tử cuối cùng của `counter` là `("09:10", "V305")` chưa kịp bị `pop(0)`, và hai vòng `for` sau cũng không đọc tới `counter`, khiến `V305` là vé duy nhất còn sót lại trong `counter`.
- **Viết lại bằng hai chỉ số `i`, `j` (không sửa list vào):**

```python
def boarding_order(app, counter):
    result = []
    i = 0
    j = 0
    while i < len(app) and j < len(counter):
        if app[i][0] <= counter[j][0]:
            result.append(app[i][1])
            i += 1
        else:
            result.append(counter[j][1])
            j += 1
    while i < len(app):
        result.append(app[i][1])
        i += 1
    while j < len(counter):
        result.append(counter[j][1])
        j += 1
    return result
```

- **Vì sao `pop(0)` còn chậm:** `list` trong Python lưu các phần tử liên tiếp trong mảng động. Mỗi lần gọi `pop(0)` trên list dài $n$, Python phải dịch toàn bộ $n - 1$ phần tử phía sau sang trái 1 vị trí, tốn khoảng $n - 1$ bước, tức độ phức tạp $O(n)$ cho **một** lần gọi. Rút hết $n$ phần tử bằng `pop(0)` tốn $\frac{n(n - 1)}{2} = O(n^2)$. Ngược lại, dùng chỉ số `i`, `j` chỉ đọc phần tử `app[i]`, `counter[j]` và cộng thêm 1 cho chỉ số, mỗi thao tác chỉ tốn $O(1)$.

## 5. Lỗi ứng với bước nào

Nhắc lại 5 bước (B1–B5) của giải thuật trộn hai danh sách đã sắp xếp:

- **B1:** Khởi tạo danh sách kết quả rỗng `result = []` và hai chỉ số `i = 0`, `j = 0`.
- **B2:** Lặp chừng nào cả hai danh sách đều còn phần tử (`i < len(app)` và `j < len(counter)`).
- **B3:** So sánh hai phần tử hiện tại theo đúng tiêu chí; lấy phần tử nhỏ hơn (cùng tiêu chí lấy bên trái) đưa vào `result` và tăng chỉ số bên đó.
- **B4:** Nối phần còn lại của danh sách thứ nhất (`app`) vào `result`.
- **B5:** Nối phần còn lại của danh sách thứ hai (`counter`) vào `result`.

Đối chiếu từng lỗi trong mã cũ:

| Lỗi trong mã cũ | Bước bị sai | Giải thích |
|---|---|---|
| Dùng `app.pop(0)` / `counter.pop(0)` thay vì chỉ số `i`, `j` | **B1, B2, B3** | Không khởi tạo chỉ số (B1), lặp dựa trên độ rỗng trực tiếp của list (B2), rút phần tử làm hỏng đầu vào và chậm $O(n)$ thay vì tăng chỉ số (B3). |
| So sánh `app[0] <= counter[0]` (cả tuple) | **B3** | So sánh sai tiêu chí: so thêm mã vé khi giờ đặt bằng nhau, làm đảo thứ tự ưu tiên của khách ứng dụng. |
| Viết lại `for time, code in app:` ở vòng `for` thứ hai | **B5** | Không nối phần còn lại của danh sách thứ hai (`counter`), dẫn đến bỏ sót khách (hoặc lặp khách nếu `app` còn phần tử). |

## 6. Số phép so sánh và độ phức tạp

- **Số phép so sánh giờ đặt trên kịch bản sau khi sửa (`len(app) = 3`, `len(counter) = 3`):**
  1. `i = 0, j = 0`: `"07:05" <= "07:05"` → `True` (lấy `V512`, `i = 1`)
  2. `i = 1, j = 0`: `"07:20" <= "07:05"` → `False` (lấy `V108`, `j = 1`)
  3. `i = 1, j = 1`: `"07:20" <= "07:40"` → `True` (lấy `V430`, `i = 2`)
  4. `i = 2, j = 1`: `"08:00" <= "07:40"` → `False` (lấy `V220`, `j = 2`)
  5. `i = 2, j = 2`: `"08:00" <= "09:10"` → `True` (lấy `V601`, `i = 3`)

  Sau đó `i == 3 == len(app)` nên vòng lặp trộn dừng; `V305` được nối trực tiếp không cần so sánh thêm. Tổng cộng có **5 phép so sánh giờ đặt**.

- **Độ phức tạp thời gian:** Gọi $m$ là số vé ứng dụng và $n$ là số vé quầy.
  - Số phép so sánh nằm giữa $\min(m, n)$ và $m + n - 1$ (với $m, n \ge 1$).
  - Mỗi vé từ cả hai nguồn được đọc và thêm vào `result` đúng một lần với chi phí $O(1)$.
  - Do đó độ phức tạp thời gian là $O(m + n)$ (và bộ nhớ phụ cho `result` là $O(m + n)$).

## 7. Nếu đổi quy định cùng giờ

Nếu đổi quy định thành **"cùng giờ thì khách quầy lên trước"**, chỉ cần sửa đúng **1 ký tự**: xóa dấu `=` trong `<=` để đổi thành `<`:

```python
if app[i][0] < counter[j][0]:
```

Khi `app[i][0] == counter[j][0]`, biểu thức `app[i][0] < counter[j][0]` cho kết quả `False`, chương trình rẽ sang nhánh `else` và đưa vé tại quầy (`counter[j][1]`) vào trước.

## 8. Bộ dữ liệu thử

| Dữ liệu | Kết quả mong đợi | Kết quả sau khi sửa |
|---|---|---|
| **1. Một nguồn rỗng:** `app = []`, `counter = [("06:00", "V201"), ("07:30", "V202")]` | `["V201", "V202"]` | `['V201', 'V202']` |
| **2. Cùng giờ ở đầu hai list:** `app = [("06:00", "V900"), ("07:10", "V905")]`, `counter = [("06:00", "V001"), ("06:30", "V002")]` | `["V900", "V001", "V002", "V905"]` | `['V900', 'V001', 'V002', 'V905']` |
| **3. Quầy còn nhiều vé khi ứng dụng hết:** `app = [("05:00", "V101")]`, `counter = [("06:00", "V201"), ("07:00", "V202"), ("08:00", "V203")]` | `["V101", "V201", "V202", "V203"]` | `['V101', 'V201', 'V202', 'V203']` |
| **4. Ứng dụng còn nhiều vé khi quầy hết:** `app = [("06:00", "V501"), ("07:00", "V502"), ("08:00", "V503")]`, `counter = [("05:00", "V101")]` | `["V101", "V501", "V502", "V503"]` | `['V101', 'V501', 'V502', 'V503']` |
