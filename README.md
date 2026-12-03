# Medicare Claims KPI & Cost Monitoring

Dự án mô phỏng công việc của nhân viên phân tích vận hành tại công ty bảo hiểm, trên dữ liệu claims **tổng hợp** của CMS (DE-SynPUF, 2008-2010): làm sạch dữ liệu, bộ KPI có tài liệu, phát hiện bất thường, dashboard Excel và mô hình cảnh báo sớm ở mức nhẹ.

> **Lưu ý:** dữ liệu là Medicare của Mỹ ở dạng tổng hợp. Kết quả chỉ minh hoạ **phương pháp và quy trình**, không phải sự thật về một quần thể thực tế, và không áp dụng cho thị trường bảo hiểm Việt Nam.

![Dashboard](reports/figures/Dashboard-1.png)
![Dashboard](reports/figures/Dashboard-2.png)
![Dashboard](reports/figures/Dashboard-3.png)

## Câu hỏi kinh doanh
1. Chi phí claims nằm ở đâu và thay đổi thế nào theo năm?
2. Chi phí tập trung vào ai? Top 10% người chiếm bao nhiêu %?
3. Người bệnh tự trả bao nhiêu, khác nhau thế nào theo bệnh mạn tính?
4. Kỳ nào có dấu hiệu bất thường?
5. Dữ liệu năm trước có giúp phát hiện nhóm chi phí cao năm sau tốt hơn baseline đơn giản không?

## Dữ liệu
CMS DE-SynPUF, **Sample 1** (chính, 116.352 người thụ hưởng năm 2008, 5,55 triệu sự kiện thuốc, 4,74 triệu claim bác sĩ, 0,78 triệu claim ngoại trú, 66,7 nghìn claim nội trú; khoảng 3 GB CSV) và **Sample 2** (kiểm chứng, 0 ID trùng Sample 1). Link tải: `scripts/00_download_notes.md`. Dữ liệu gốc không đưa lên Git.

## Quy trình
`01` khám phá → `02` làm sạch, 42 quy tắc kiểm tra, đối chiếu tổng → `03` KPI → `04` bất thường → `05` mô hình → `06` kiểm chứng Sample 2 → `07` xuất Excel.

## Kết quả chính (Sample 1, năm tham chiếu 2009)
| Phát hiện | Giá trị | Nơi kiểm chứng |
|---|---|---|
| Tổng chi phí 2009 | 740.019.096 USD (6.461 USD/người) | notebook 03 |
| Top 10% người chiếm | 55,5% / 47,2% / 48,9% tổng chi phí (2008 / 2009 / 2010) | notebook 03 |
| Cơ cấu chi phí 2009 | nội trú 39,1%, bác sĩ 26,8%, thuốc 18,1%, ngoại trú 16,0% | notebook 03 |
| Tỷ lệ tự trả thuốc | 13,5% đến 16,8% (tuỳ cách xử lý 5,18% sự kiện bất thường) | notebook 03 |
| Độ bền vững nhóm top 10% | 34,0% (2008→2009), 22,2% (2009→2010); ngẫu nhiên: 10% | notebook 03 |
| Mô hình so với baseline (recall@10%) | logistic hơn 6,6 điểm (95% CI 5,4 đến 7,9); gradient boosting không hơn logistic có ý nghĩa | notebook 05 |
| Kiểm chứng Sample 2 | mô hình giữ nguyên hơn baseline khoảng 6,5 điểm; các KPI về chi phí, tập trung và tự trả tổng chênh dưới 1,4% | notebook 06 |

## Kiểm soát số liệu
- 8/9 thành phần chi phí của claims khớp 100% người với bảng tổng hợp người thụ hưởng ở cả 3 năm; khoản người bệnh chịu của nội trú khớp 99,975% người-năm.
- Nhật ký chất lượng: `docs/dq_log.csv` (42 quy tắc, 27 không phát hiện bản ghi nào, 15 có bản ghi bị ảnh hưởng). Mọi quyết định xử lý: `docs/assumptions_log.md`.

## Hạn chế
- Chỉ 2009 là năm đầy đủ: số sự kiện tăng dần ba tháng đầu 2008 và giảm liên tục từ cuối 2009; nguyên nhân chưa xác định. Không kết luận xu hướng giữa các năm.
- 5,18% sự kiện thuốc có tự trả lớn hơn tổng chi phí; nguyên nhân chưa biết.
- 187/203 cờ bất thường nằm ở đầu/cuối kỳ dữ liệu (nghi hiệu ứng dữ liệu); không cờ nào đủ cơ sở để gọi là bất thường thật.
- Dữ liệu tổng hợp; không có dữ liệu doanh số hay chăm sóc khách hàng.

## Cấu trúc
```
data/        raw (không đưa lên Git), interim (Parquet), processed (CSV nhỏ)
notebooks/   01 đến 07
scripts/     tải, giải nén, chuyển Parquet
src/         hàm dùng chung
docs/        data_dictionary, kpi_definitions, assumptions_log, dq_log, reconciliation
reports/     excel/ (dashboard), figures/, summary_report.pdf
```

## Cách chạy lại
1. `pip install -r requirements.txt`
2. Tải file theo `scripts/00_download_notes.md` vào `data/raw/sample1/` (và `sample2/`)
3. `python scripts/extract.py sample1` rồi `python scripts/to_parquet.py sample1`
4. Chạy notebook 01 đến 07 theo thứ tự. Sample 2: đổi `SAMPLE = "sample2"` ở ô đầu của notebook 01 đến 04, rồi chạy 06.