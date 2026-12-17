# CAD → REVIT: KẾT QUẢ PHÂN TÍCH & QUY TRÌNH

Tài liệu gồm 3 phần:
- **Phần A** – Kết quả phân tích file `cad_test_1.dwg`.
- **Phần B** – Quy trình đọc file CAD.
- **Phần C** – Quy trình tạo mô hình CAD → Revit.

Script tham chiếu nằm trong `scripts/` và `build_revit_model.py`. Chạy lại toàn bộ chuỗi script cho ra `model.json` giống hệt bản đã kiểm tra.

---

## PHẦN A – KẾT QUẢ PHÂN TÍCH `cad_test_1.dwg`

### A1. Thông tin chung

| Mục | Giá trị |
|---|---|
| Định dạng | DWG AutoCAD 2007 (AC1021), ~0,96 MB |
| Đơn vị | mm |
| Công trình | NHÀ XƯỞNG 01 + NHÀ VĂN PHÒNG (song ngữ Việt – Trung) |
| Xref đính kèm | `00. Xref_Grid`, `01. Xref_Mong`, `02. Xref_Cot`: **không có file** (unresolved) |
| Layer chính | `NT-S_BEAM`, `NT-S_BEAM HIDEN` (biên dầm), `NT-S_DIM` (dim), `NT-S_TEXT` (tag cột, nhãn dầm), `A_Annotations` (bảng sàn), `NT-S_AXIS` (ký hiệu lỗ mở X), `Defpoints` (khung tờ) |

**Hệ quả của việc thiếu xref:** trong file không có nét cột, nét/tên trục và móng. Toàn bộ thông tin cột và trục phải suy ra từ **dim** và **tag** (xem B5).

### A2. Bố trí tờ bản vẽ trong Model Space

Có 11 khung (Defpoints), mỗi khung 118 800 × 84 000. **Mọi tờ dùng chung một hệ toạ độ cục bộ** = toạ độ tuyệt đối − góc dưới trái khung.

| Mã | Gốc khung (X, Y) | Nội dung | Phạm vi cột / Level dầm |
|---|---|---|---|
| C1 | 423674, 359726 | TU-S-FA1-05-01 – MB cột Móng → T1 | Móng → T1 |
| C2 | 542474, 359726 | TU-S-FA1-05-02 – MB cột T1 → T2 | T1 → T2 |
| C3 | 661274, 359726 | TU-S-FA1-05-03 – MB cột T2 → T3 | T2 → T3 |
| C4 | 780074, 359726 | TU-S-FA1-05-04 – MB cột T3 → T5 | T3 → T5 |
| C5 | 898874, 359726 | (không tiêu đề) – cột mái C14/C15 | T5 → Mái |
| B1 | 423674, 233726 | TU-S-FA1-07-01 – MB dầm sàn Tầng 1 | Tầng 1 |
| B2 | 542474, 233726 | MB dầm sàn Tầng 2 | Tầng 2 |
| B3 | 661274, 233726 | MB dầm sàn Tầng 3 | Tầng 3 |
| B4 | 780074, 233726 | MB dầm sàn Tầng 4 | Tầng 4 |
| B5 | 898874, 233726 | MB dầm sàn Tầng 5 | Tầng 5 |
| B6 | 1017674, 233726 | MB dầm sàn Mái | Mái |

### A3. Lưới trục (khôi phục từ dim)

Gốc Revit (0,0) = giao trục 1/A = toạ độ cục bộ (26616, 13450).

| Trục đứng (theo X) | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|
| X (mm) | 0 | 8000 | 16000 | 24000 | 32000 | 40000 |

| Trục ngang (theo Y) | A | B | C | D | E | F | G | H | I |
|---|---|---|---|---|---|---|---|---|---|
| Y (mm) | 0 | 8000 | 16000 | 24000 | 32000 | 40000 | 48000 | 56000 | 64550 |

- Kích thước tổng thể: 40,0 × 64,55 m. Riêng khối phụ (sảnh/thang) phía trước nhô ra ngoài trục A khoảng 3,8 m.
- Khối **văn phòng** nằm giữa trục A–B. Khối **xưởng** nằm giữa trục B–I.
- Tên trục 1–6 / A–I là **tự đặt**. Tên thật nằm trong xref Grid (thiếu).

### A4. Cao độ (từ bảng "GHI CHÚ SÀN" mỗi tầng)

| Tầng | SSL văn phòng | SSL xưởng | Sàn (tên – dày – hoạt tải) |
|---|---|---|---|
| Móng | **−1.500 (giả định)** | – | Không có dữ liệu móng |
| Tầng 1 | ±0.000 / −0.050 | ±0.000 | Xưởng 250 (15 kN/m²); VP 200 (3); WC/sảnh 200, −0.100 |
| Tầng 2 | +4.450 | (thông tầng) | VP 120; WC, ban công +4.400 |
| Tầng 3 | +7.950 | +8.000 | VP 120; xưởng 150 (8 kN/m²) |
| Tầng 4 | +11.450 | (thông tầng) | VP 120 |
| Tầng 5 | +14.950 | +15.000 | VP 120; xưởng 150 (8 kN/m²) |
| Mái | +20.850 ~ +21.850 | – | Sàn mái 150 (5 kN/m²) |
| Tum | +24.000 | – | Sàn tum 120 (không có mặt bằng riêng) |

Nhận xét kết cấu:
- Xưởng có sàn ở T1, T3, T5 (cao tầng 7,95 m và 7,0 m).
- Văn phòng có sàn ở mọi tầng (cao tầng khoảng 3,5–4,45 m).
- Cột chạy liên tục T3 → T5 qua tầng 4.

### A5. Cột

| Đoạn cột | SL | Chi tiết (tên – tiết diện – số lượng) |
|---|---|---|
| Móng → T1 | 39 | C1 600×600 ×2, C2 600×700 ×4, C3 600×700 ×12, C5 600×700 ×2, C6 700×700 ×1, C7 600×600 ×2, C8 600×700 ×4, C9 400×400 ×5, C10 400×400 ×2, C11 300×500 ×1, C12 400×400 ×2, C13 250×250 ×2 |
| T1 → T2 | 68 | Thêm C4 700×700 ×24 (cột giữa xưởng), C6 ×4, C9 ×8, C11 ×2 |
| T2 → T3 | 66 | Như T1→T2, bỏ C12 |
| T3 → T5 | 66 | Như T2→T3 |
| T5 → Mái | 36 | C14 300×300 ×26, C15 300×300 ×10 |
| **Tổng** | **275** | |

Ghi chú:
- Tờ C1 (Móng → T1) không có tag cột C4 ở giữa xưởng, nên các cột C4 chỉ bắt đầu từ T1 → T2. Cần đối chiếu với xref móng.
- Các cột C9, C11, C12, C13, C15 thiếu dim đầy đủ nên được định vị theo mặt cột hoặc trục gần nhất. Sai số có thể tới khoảng ±200 mm.

### A6. Dầm

| Level | Số đoạn | Trong đó có kích thước đoán |
|---|---|---|
| Tầng 1 | 155 | 40 |
| Tầng 2 | 135 | 57 |
| Tầng 3 | 282 | 132 |
| Tầng 4 | 130 | 53 |
| Tầng 5 | 282 | 132 |
| Mái | 240 | 98 |
| **Tổng** | **1224** | **512** |

- Tiết diện có nhãn (b×h, số đoạn): 200×300 (40), 200×400 (107), 200×500 (41), 250×700 (23), 250×800 (17), 300×600 (98), 300×700 (118), 300×800 (92), 400×800 (144), 400×900 (6), 500×900 (25).
- Quy ước tên dầm: `<tầng>.<X|Y|B><số><hậu tố>`.
  - X = dầm phương X, Y = dầm phương Y, B = dầm biên/bo.
  - Ví dụ `3.Y6 (400X800)`, `1.X3A (300X800)`.
- "Kích thước đoán": bề rộng b đo từ khoảng cách 2 nét biên (luôn chính xác). Chiều cao h lấy theo dầm cùng bề rộng phổ biến nhất trên tầng đó, nên **cần kiểm tra h**.

### A7. Sàn và lỗ mở

- **9 sàn:**
  - T1: VP 200 và xưởng 250.
  - T2, T4: chỉ VP 120.
  - T3, T5: VP 120 và xưởng 150 (offset +50).
  - Mái: 150.
- **Lỗ mở** nhận theo ký hiệu dấu X (2 đường chéo cắt nhau trên layer `NT-S_AXIS`):
  - 2 lồng thang bộ trong khối VP.
  - Thang bộ giữa (giữa trục 2–3 / A–B).
  - Thang máy và thang bộ xưởng (trục 1–2 / F–G).

---

## PHẦN B – QUY TRÌNH ĐỌC FILE CAD

```
DWG ──B1──► DXF ──B2──► DXF sạch ──B3──► ents.json (phẳng hoá block)
                                              │
               B4 nhận dạng tờ / hệ toạ độ ◄──┘
                         │
     ┌──────────┬────────┼─────────┬────────────┐
     B5 trục    B6 cột   B7 dầm    B8 cao độ    B9 sàn + lỗ mở
     └──────────┴────────┴─────────┴────────────┘
                         │
               B10 kiểm tra trực quan ──► model.json
```

### B0. Chuẩn bị (yêu cầu với file đầu vào)
- [ ] Gửi **kèm thư mục Xref** (`.\Xref\*.dwg`), hoặc Bind xref trước khi gửi. Đây là nguyên nhân chính gây thiếu dữ liệu ở file test.
- [ ] Mỗi tờ có tiêu đề rõ (MB cột từ tầng … đến tầng …, MB dầm sàn tầng …).
- [ ] Mỗi tầng có bảng ghi chú sàn (tên, dày, SSL).
- [ ] Layer theo chuẩn công ty (`NT-S_COL`, `NT-S_BEAM`, `NT-S_AXIS`, …).

### B1. DWG → DXF
- Công cụ: **LibreDWG** (`dwg2dxf`, mã nguồn mở, chạy được trên Windows/Linux). Có thể thay bằng ODA File Converter, hoặc dùng AutoCAD `SAVEAS` DXF.
- Lệnh: `dwg2dxf -y -o t.dxf t.dwg`
- Dùng `dwglayers t.dwg` để liệt kê layer, giúp nhận biết chuẩn layer và xref (`<xref>$0$<layer>`).

### B2. Sửa DXF (`scripts/01_fix_dxf.py`)
- LibreDWG ghi MTEXT có xuống dòng thật bên trong giá trị nên DXF bị lỗi cấu trúc (`Invalid group code`).
- Script ghép các dòng "mồ côi" vào giá trị trước đó.

### B3. Phẳng hoá entity (`scripts/02_dump_entities.py`)
- Đọc bằng `ezdxf.recover`.
- Duyệt đệ quy mọi `INSERT` bằng `virtual_entities()` để có toạ độ thực sau scale/xoay.
- Bỏ tiền tố xref khỏi tên layer (`02. Xref_Cot$0$NT-S_COL` → `NT-S_COL`).
- Ghi ra `ents.json`: loại, layer, điểm, text, góc xoay, giá trị dim và 2 điểm định nghĩa của dim.

### B4. Nhận dạng tờ và hệ toạ độ
1. Lấy các polyline khung trên layer `Defpoints`/khung tên, sắp theo hàng và cột.
2. Đọc tiêu đề tờ (text `MẶT BẰNG …`, mã `TU-S-…`) và gán loại tờ:
   - **cột** kèm phạm vi tầng;
   - **dầm sàn** kèm tầng.
3. Đổi mọi entity về **toạ độ cục bộ** = toạ độ − góc khung.
   - Ở file này mọi tờ trùng nhau sau khi đổi, đã kiểm tra bằng dim lưới.
   - Nếu không trùng, căn theo 1 giao trục chung.

### B5. Lưới trục
- **Khi có xref Grid:** đọc trực tiếp line trên layer `NT-S_AXIS` và tên trục (ATTRIB của block bubble).
- **Khi thiếu** (trường hợp này):
  1. Lấy mọi điểm định nghĩa của dim trên các tờ cột.
  2. Đếm tần suất toạ độ X và Y theo từng cụm cột.
  3. Giá trị xuất hiện ở ≥ 3 cột và cách đều (8000) là trục. Mặt cột lệch ±350 có tần suất thấp hơn nên bị loại.
- Kiểm tra chéo: tâm các dầm chính trên tờ dầm phải trùng trục (±100).

### B6. Cột (`scripts/ext2.py`)
1. **Tag**: text dạng `C\d+ (BxH)`. Tag không ghi tiết diện thì tra bảng *tên → tiết diện* gom từ mọi tờ.
2. **Định vị theo dim**: lấy điểm dim trong bán kính 4,5 m quanh tag. Tìm cặp toạ độ X cách nhau đúng b và cặp Y cách nhau đúng h (thử cả 2 hướng b×h / h×b). Chọn cặp gần tag nhất. Tâm cột là trung điểm của cặp.
3. **Dự phòng** khi thiếu một phương: đặt mặt cột tại điểm dim gần tag nhất, kéo về phía tag. Không có điểm nào thì đặt tâm lên trục gần nhất. Mọi trường hợp dự phòng đều được ghi log.
4. Loại trùng (2 tag cùng một cột, cách nhau < 100 mm).
5. **Khi có xref cột** thì làm đơn giản hơn: polyline kín trên `NT-S_COL` cho ra bbox, tức kích thước và tâm.

### B7. Dầm (`scripts/beams.py`)
1. Tách polyline trên `NT-S_BEAM` và `NT-S_BEAM HIDEN` thành các đoạn ngang (H) và đứng (V).
2. **Ghép cặp biên**: 2 đoạn cùng phương, cách nhau 100–600 mm, chồng nhau > 200 mm. Không được có nét nào khác nằm giữa che phủ > 50% đoạn chồng; quy tắc này tránh ghép nhầm sang dầm bên cạnh.
3. Kết quả mỗi cặp: tim dầm = trung bình 2 nét, đoạn = phần chồng, b đo = khoảng cách 2 nét.
4. Gộp các đoạn trùng tim, trùng bề rộng và liền nhau.
5. **Gán nhãn**: text `n.X…/n.Y…/n.B…` cùng phương (dầm V thì nhãn xoay 90°), nằm trong phạm vi đoạn dầm, cách tim −200…+900. Đọc tên và `(BxH)`.
6. Đoạn không có nhãn thì kế thừa từ đoạn cùng tuyến, cùng bề rộng. Không có nữa thì h lấy theo dầm cùng b phổ biến nhất và đánh dấu `guess`. Bỏ đoạn đoán có b < 150 hoặc b > 500 (thường là nét bậc sàn hoặc nét trang trí).
7. Bỏ đối tượng nằm ngoài vùng công trình (chi tiết, khung phụ trong tờ).

### B8. Cao độ
- Đọc bảng "GHI CHÚ SÀN TẦNG n": các cột TÊN – HOẠT TẢI – CHIỀU DÀY – CAO ĐỘ (`SSL = …`).
- Level = SSL của sàn văn phòng (sàn chính). Các sàn có SSL khác (xưởng +50, WC −50/−100) dùng offset so với level.
- Phạm vi chiều cao cột lấy theo tiêu đề tờ cột ("TỪ TẦNG a ĐẾN TẦNG b").

### B9. Sàn và lỗ mở
- Vùng sàn chia theo khối (VP, xưởng, khối phụ). Tầng thông tầng (dấu X lớn trên toàn xưởng ở T2, T4) không có sàn xưởng.
- Lỗ mở = 2 đường chéo cắt nhau (dấu X) cùng bbox, kích thước > 1000×500.
- Đa giác sàn = vùng khối − hợp các lỗ mở (dùng shapely). Kết quả là 1 vòng ngoài và các vòng trong.

### B10. Kiểm tra trực quan (bắt buộc trước khi dựng)
- `scripts/check_overlay.py`: vẽ dầm (xanh lá = có nhãn, xanh dương = kế thừa, cam = đoán) và cột (đỏ) chồng lên nét CAD xám. Kiểm tra:
  - cột nằm đúng ở khe giữa các dầm;
  - không sót dầm biên;
  - không có dầm "ma".
- `scripts/check_preview3d.py`: xem nhanh 3D (thông tầng, cao độ, cột xuyên tầng).

### B11. Định dạng `model.json` (đầu vào cho Revit)
```json
{ "units": "mm",
  "levels":  [{"name": "JNN_Tang 1", "elev": 0}],
  "grids":   [{"name": "1", "x1": 0, "y1": -6000, "x2": 0, "y2": 67550}],
  "columns": [{"mark": "C4", "x": 8000, "y": 16000, "b": 700, "h": 700,
               "base": "JNN_Tang 1", "top": "JNN_Tang 2"}],
  "beams":   [{"mark": "3.Y6", "x1": 0, "y1": 8350, "x2": 0, "y2": 15650,
               "b": 400, "h": 800, "level": "JNN_Tang 3", "guess": false}],
  "slabs":   [{"name": "San xuong T3", "level": "JNN_Tang 3", "thickness": 150,
               "offset": 50, "loops": [[[0, 8000], [40000, 8000], "..."]]}] }
```
Định dạng này độc lập với Revit. Có thể dùng chung cho Dynamo, pyRevit, add-in C# hoặc JNN MCP.

### Lệnh chạy lại toàn bộ
```bash
dwg2dxf -y -o t.dxf cad_test_1.dwg
```
```bash
python scripts/01_fix_dxf.py t.dxf f.dxf
```
```bash
python scripts/02_dump_entities.py f.dxf ents.json
```
```bash
python scripts/03_extract_columns_beams.py model0.json
```
```bash
python scripts/04_build_model_json.py model0.json model.json
```
```bash
python scripts/check_overlay.py model0.json kiemtra.png B1:C1 B3:C3 B6:C5
```
- Thư viện Python: `ezdxf`, `shapely`, `matplotlib`.
- Chạy lệnh trong thư mục chứa `ents.json`, hoặc đặt biến `JNN_ENTS` trỏ tới file đó.
- Toạ độ gốc khung tờ và lưới trục đang ghi cứng cho file test (`cols.py`, `ext2.py`, `04_build_model_json.py`). Với file mới, cập nhật theo bước B4/B5.

---

## PHẦN C – QUY TRÌNH TẠO MÔ HÌNH CAD → REVIT

### C0. Chuẩn bị project Revit
- [ ] Template kết cấu (Structural), đơn vị mm.
- [ ] Load family:
  - cột BTCT chữ nhật có tham số `b`, `h` (`M_Concrete-Rectangular-Column`);
  - dầm BTCT chữ nhật có `b`, `h` (`M_Concrete-Rectangular Beam`).
  Script tự load từ thư viện Revit nếu tìm thấy.
- [ ] Có ít nhất 1 Floor type để duplicate.
- [ ] Quyết định điểm đặt: script đặt giao trục 1/A tại (0,0,0) của project. Nếu cần khớp toạ độ khác thì dùng Move / Shared Coordinates sau khi dựng.

### C1. Trình tự dựng (thứ tự là bắt buộc)

| Bước | Đối tượng | Cách tạo (Revit API) | Ghi chú |
|---|---|---|---|
| 1 | **Level** | `Level.Create(doc, elev)` rồi đổi tên | Tạo kèm Structural Plan `KC - <level>`. Level trùng tên thì cập nhật cao độ |
| 2 | **Grid** | `Grid.Create(doc, Line)` rồi đặt `Name` | Bỏ qua tên đã tồn tại |
| 3 | **Type** | Duplicate symbol → set `b`, `h` → `Activate()` | Tên `JNN_C bxh` / `JNN_D bxh`, cache để không tạo trùng |
| 4 | **Cột** | `NewFamilyInstance(XYZ, symbol, baseLevel, StructuralType.Column)` | Đặt Base/Top level và offset 0, Mark = tên cột. b theo X, h theo Y |
| 5 | **Dầm** | `NewFamilyInstance(Line, symbol, level, StructuralType.Beam)` | Line ở cao độ level (đỉnh dầm = SSL), Mark = tên dầm. Dầm đoán thì ghi Comments "can kiem tra" |
| 6 | **Sàn** | Floor type `JNN_San BTCT <t>mm` (1 lớp Structure) → `Floor.Create(doc, loops, type, level)` | Set offset, Structural = Yes, Comments = tên sàn. Vòng trong là lỗ mở |

Mỗi nhóm chạy trong 1 transaction riêng (`JNN - Levels & Grids`, `JNN - Columns`, `JNN - Beams`, `JNN - Slabs`). Nhờ vậy có lỗi ở nhóm sau thì nhóm trước vẫn giữ. Lỗi từng phần tử được ghi log, không dừng cả nhóm.

### C2. Ba cách chạy

**Cách 1 – JNN MCP (khuyên dùng khi có máy chạy Revit + Claude Code):**
1. Chạy Claude Code trên máy có Revit và khai báo JNN MCP Server.
2. Claude đọc `model.json` rồi gọi các lệnh JNN MCP theo trình tự C1. Có thể chia theo tầng để kiểm tra từng bước.
3. Sau mỗi tầng: đếm phần tử, chụp view 3D, so với overlay B10.
4. Ưu điểm: tận dụng các tool sẵn có của JNNTool (Beam to Floor, Column to Beam, Auto Join, Merge Beam…) để hoàn thiện ngay.

**Cách 2 – Dynamo (Revit 2022–2027):**
1. Mở Dynamo, tạo node File Path trỏ `model.json` và nối vào `IN[0]` của node Python Script.
2. Dán `build_revit_model.py` vào node rồi Run.
3. Đọc kết quả ở `OUT`.

**Cách 3 – pyRevit / RevitPythonShell:** sửa `JSON_PATH` rồi chạy `build_revit_model.py`.

### C3. Hoàn thiện sau khi dựng (dùng tool JNNTool)
1. **Column to Beam / Beam to Floor**: căn cao độ đỉnh dầm theo sàn có offset (xưởng +50, WC −50/−100).
2. **Auto Join** (thứ tự Cột > Dầm > Sàn) và **Allow Join Beam** cho đầu dầm.
3. **Merge Beam**: gộp các đoạn dầm thẳng hàng cùng tiết diện, vì CAD bị cắt tại cột.
4. **Floor Split by Beams**: tách sàn thành từng ô nếu cần thống kê hoặc bố trí thép.
5. Sửa riêng:
   - sàn WC, ban công, sảnh hạ cốt (−50/−100);
   - dầm có tiết diện thay đổi (`200X500/400`, đang dựng theo h lớn);
   - mái dốc +20.850 ~ +21.850 (đang dựng phẳng);
   - sàn tum +24.000 (chưa dựng).

### C4. Kiểm tra mô hình (checklist QA)
- [ ] Số lượng: 7 level, 15 grid, 275 cột, ~1224 dầm, 9 sàn. So với `OUT` của script.
- [ ] Mặt bằng từng tầng: chồng link CAD tờ dầm tương ứng (Link CAD, căn giao trục 1/A), xem lệch trục, thiếu hoặc thừa dầm.
- [ ] Lọc dầm có Comments "can kiem tra" và đối chiếu h với bản vẽ/thuyết minh.
- [ ] Cột C9, C11, C12, C13, C15: đo lại vị trí so với CAD.
- [ ] 3D: cột xuyên đúng tầng (C4 bắt đầu từ T1, T3→T5 liên tục), xưởng thông tầng T2/T4.
- [ ] Warning: dầm/cột chồng lấn (thường do trùng đoạn) → xoá phần tử trùng.

### C5. Rủi ro và cách khắc phục

| Rủi ro | Nguyên nhân | Khắc phục |
|---|---|---|
| Thiếu cột, trục, móng | Xref không gửi kèm | Yêu cầu file Xref hoặc Bind trước khi gửi (B0) |
| Lệch vị trí cột phụ | Thiếu dim đủ 2 phương | Có xref cột thì dùng polyline `NT-S_COL` |
| Sai chiều cao dầm | Nhãn chỉ ghi 1 lần trên tuyến | Kiểm tra dầm "guess" và bổ sung bảng tiết diện dầm |
| DXF lỗi khi đọc | MTEXT nhiều dòng (LibreDWG) | `01_fix_dxf.py` |
| Hệ toạ độ các tờ không trùng | Tờ vẽ không cùng gốc | Căn theo giao trục chung (B4) |
| Floor.Create lỗi | Vòng lỗ mở chạm biên sàn | Trừ lỗ mở trực tiếp vào đa giác (B9), không tạo opening riêng |

---

## Danh mục file trong thư mục

| File | Nội dung |
|---|---|
| `QUY_TRINH_CAD_REVIT.md` | Tài liệu này |
| `README.md` | Tóm tắt và hướng dẫn chạy nhanh |
| `model.json` | Dữ liệu mô hình đã trích xuất |
| `build_revit_model.py` | Script dựng Revit (Dynamo / pyRevit) |
| `scripts/` | Script đọc CAD (B1–B10) |
| `preview_3d.png`, `kiemtra_T1_T3_Mai.png`, `ban_ve_cad_tong.png` | Ảnh kiểm tra |
