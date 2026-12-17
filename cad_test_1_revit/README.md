# cad_test_1.dwg → mô hình Revit

## 1. Phân tích file CAD

- File AutoCAD 2007 (AC1021), đơn vị mm. Công trình: **NHÀ XƯỞNG 01 + NHÀ VĂN PHÒNG**.
- Model Space có 11 khung bản vẽ:
  - 5 mặt bằng cột: TU-S-FA1-05-01…04 (Móng→T1, T1→T2, T2→T3, T3→T5) và một tờ không tiêu đề, được hiểu là T5→Mái (cột C14/C15 300×300).
  - 6 mặt bằng dầm sàn: Tầng 1, 2, 3, 4, 5 và Mái (TU-S-FA1-07-01…).
- Các xref `00. Xref_Grid`, `01. Xref_Mong`, `02. Xref_Cot` **không được gửi kèm**. Vì vậy trong file không có nét cột, tên trục và móng. Cách khôi phục:
  - **Trục**: lấy từ dim định vị cột. Có 6 trục đứng cách nhau 8000 và 9 trục ngang (8000; nhịp cuối 8550).
  - **Cột**: lấy vị trí từ chuỗi dim quanh mỗi cột và kích thước từ tag (C1…C15).
  - **Dầm**: ghép từng cặp nét biên song song trên layer `NT-S_BEAM` / `NT-S_BEAM HIDEN`. Tên và tiết diện lấy từ text (vd `3.Y6 (400X800)`).
- Cao độ lấy từ bảng ghi chú sàn (SSL):

| Level | Cao độ (mm) | Ghi chú |
|---|---|---|
| JNN_Mong | −1500 | **giả định** (thiếu xref móng) |
| JNN_Tang 1 | ±0 | sàn VP 200, sàn xưởng 250 |
| JNN_Tang 2 | +4450 | chỉ khối văn phòng (xưởng thông tầng) |
| JNN_Tang 3 | +7950 | VP 120; xưởng 150 (SSL +8.000 → offset +50) |
| JNN_Tang 4 | +11450 | chỉ khối văn phòng |
| JNN_Tang 5 | +14950 | VP 120; xưởng 150 (offset +50) |
| JNN_Mai | +20850 | sàn mái 150 (CAD ghi +20.850~+21.850; dựng phẳng) |

## 2. Kết quả (`model.json`)

- 7 level và 15 trục. Trục đứng đặt tên 1–6, trục ngang A–I, gốc (0,0) tại giao trục 1/A. Tên trục **tự đặt** vì thiếu xref Grid.
- 275 cột, 1224 dầm, 9 sàn. Sàn có lỗ mở cho thang bộ và thang máy, lấy từ ký hiệu dấu X trong CAD.
- `preview_3d.png`: xem trước 3D.
- `kiemtra_T1_T3_Mai.png`: chồng dầm trích xuất lên nét CAD để kiểm tra.
  - Xanh lá: dầm có nhãn trong CAD.
  - Xanh dương: dầm lấy nhãn từ đoạn cùng tuyến.
  - Cam: dầm không có nhãn. Bề rộng đo từ nét CAD, chiều cao lấy theo dầm cùng bề rộng; trong Revit, Comments của các dầm này ghi "can kiem tra".

## 3. Dựng trong Revit

**Cách A – Dynamo (Revit 2022–2027):**
1. Mở project từ template kết cấu. Project cần có, hoặc để script tự load từ thư viện Revit:
   - `M_Concrete-Rectangular-Column`
   - `M_Concrete-Rectangular Beam`
2. Manage → Dynamo → New. Thêm node **File Path** trỏ tới `model.json` và nối vào `IN[0]` của node **Python Script**.
3. Dán nội dung `build_revit_model.py` vào node Python Script rồi Run.

**Cách B – pyRevit / RevitPythonShell:** sửa `JSON_PATH` ở đầu script rồi chạy.

Script tạo:
- Level và Structural Plan cho từng tầng.
- Grid.
- Type cột/dầm `JNN_C bxh` / `JNN_D bxh` (duplicate rồi gán b, h).
- Cột (base/top level theo tờ mặt bằng cột).
- Dầm (đỉnh dầm tại level).
- Floor type `JNN_San BTCT xxxmm`.

Kết quả (số phần tử tạo được, lỗi nếu có) xuất ra `OUT` hoặc in ra console.

## 4. Cần kiểm tra lại

1. **Cao độ móng (−1500)** và **tên trục**: chỉ sửa được khi có xref Grid/Mong.
2. Một số cột phụ (C9, C11, C12, C13, C15) thiếu dim đầy đủ nên được định vị theo mặt cột hoặc trục gần nhất. Độ lệch có thể tới khoảng ±200 mm.
3. Dầm màu cam (khoảng 300 đoạn): kiểm tra chiều cao.
4. Dầm có tiết diện thay đổi (vd `200X500/400`) được dựng theo chiều cao lớn hơn.
5. Sàn chia theo khối (VP / xưởng / mái), chưa tách từng ô sàn WC, ban công, sảnh hạ cốt (−50, −100).
6. Hướng cột: script gán b theo X và h theo Y.
