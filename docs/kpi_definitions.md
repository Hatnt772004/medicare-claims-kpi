# KPI Definitions

## Quy ước chung
- Đơn vị phân tích: **người thụ hưởng x năm** (`bene_year`).
- Mẫu số mặc định: người có dòng trong file Beneficiary của năm đó (kể cả người có chi phí 0). Người mất trong năm vẫn tính trong năm đó. Xem `assumptions_log.md` (A008, A009).
- Tỷ lệ tổng hợp tính theo **tỷ số của hai tổng** (sum/sum), không phải trung bình các tỷ lệ của từng người, trừ khi ghi khác.
- KPI thuốc trên đầu người (K02d, K06) dùng cơ sở chính = người có Part D (`PLAN_CVRG_MOS_NUM > 0` hoặc có PDE trong năm, A009); báo cáo thêm bản tất cả người (A028). K09 là tỷ số của hai tổng nên không phụ thuộc lựa chọn này.
- Bản độ nhạy chỉ người có `hmo_mons = 0` (A023) báo cáo cho K02, K03, K05, K17.
- Chi phí y tế theo năm lấy từ cột Beneficiary; chi phí thuốc từ PDE (A025)
- Chuỗi tháng (notebook 04): số sự kiện và chi phí tăng dần trong 2008-01 đến 2008-03, tương đối ổn định đến khoảng 2009-09, giảm liên tục từ khoảng 2009-10 đến hết 2010, ở cả 4 nguồn (A024). Chỉ 2009 là năm đầy đủ: không kết luận xu hướng giữa các năm; năm tham chiếu 2009.
- Claim gán năm theo `CLM_THRU_DT` (A016). Tuổi = tuổi tại 31/12 của năm; nhóm tuổi <65, 65-74, 75-84, 85+.

## Định nghĩa chi phí

| Tên | Công thức | Ghi chú |
|---|---|---|
| medical_paid_medicare | `MEDREIMB_IP` + `MEDREIMB_OP` + `MEDREIMB_CAR` | Medicare trả cho nội trú, ngoại trú, bác sĩ |
| medical_bene_resp | `BENRES_IP` + `BENRES_OP` + `BENRES_CAR` | Người bệnh chịu |
| medical_other_payer | `PPPYMT_IP` + `PPPYMT_OP` + `PPPYMT_CAR` | Bên thanh toán chính khác |
| medical_total | cộng ba dòng trên | "Tổng chi phí y tế" |
| drug_total | SUM(`TOT_RX_CST_AMT`) theo người-năm (từ PDE) | Tổng chi phí thuốc |
| drug_oop | SUM(`PTNT_PAY_AMT`) theo người-năm | Người bệnh tự trả thuốc |
| total_cost | medical_total + drug_total | Codebook: `TOT_RX_CST_AMT` là gross drug cost, medical_total gồm Medicare trả + người bệnh + bên khác; cộng được, nhưng vẫn báo cáo tách thuốc và y tế (A010). Không loại số âm (A022). |
| drug_total_ok | SUM(`TOT_RX_CST_AMT`) loại các PDE có `PTNT_PAY_AMT > TOT_RX_CST_AMT` | Dùng cho bản phụ của K09 (A021) |
| drug_oop_ok | SUM(`PTNT_PAY_AMT`) loại các PDE như trên | Dùng cho bản phụ của K09 (A021) |

## Nhóm A: Chi phí và mức tập trung

| ID | KPI | Công thức | Mẫu số | Nguồn | Kỳ |
|---|---|---|---|---|---|
| K01 | Tổng chi phí | SUM(total_cost) | - | bene_year | Năm |
| K02 | Chi phí TB mỗi người | SUM(total_cost) / số người | Người trong Beneficiary năm đó | bene_year | Năm | 
| K02d | Chi phí thuốc TB mỗi người | SUM(drug_total) / số người | Người có Part D (bản chính); tất cả người (bản phụ) | bene_year | Năm | 
| K03 | Chi phí trung vị mỗi người | MEDIAN(total_cost) | như K02 | bene_year | Năm | 
| K04 | Cơ cấu chi phí theo hạng mục | mỗi hạng mục / total_cost (nội trú, ngoại trú, bác sĩ, thuốc) | total_cost | bene_year | Năm |
| K05 | Mức tập trung chi phí tổng | % total_cost do top 10% người chi phí cao nhất | tổng total_cost | bene_year | Năm | 
| K06 | Mức tập trung chi phí thuốc | % drug_total do top 10% người chi thuốc cao nhất | tổng drug_total của người có Part D (bản phụ: tất cả người) | bene_year | Năm | 
| K07 | Đường cong tập trung | % tích luỹ chi phí theo % tích luỹ người (xếp từ cao xuống thấp) | - | bene_year | Năm | 
| K08 | Baseline phân bố đều | top 10% người luôn chiếm 10% chi phí | - | định nghĩa | - | 

Quy tắc top 10%: ngưỡng tính riêng cho từng năm; xếp hạng giảm dần, hoà theo `DESYNPUF_ID` tăng dần; `số người = ceil(10% x số người)` (A012).

## Nhóm B: Tự trả

| ID | KPI | Công thức | Ghi chú |
|---|---|---|---|
| K09 | Tỷ lệ tự trả thuốc | `SUM(drug_oop) `/ `SUM(drug_total)` | Toàn bộ và theo nhóm. Tính hai bản: tất cả sự kiện / loại các sự kiện có `PTNT_PAY_AMT > TOT_RX_CST_AMT` (Sample 1: 287,424) (A021), báo cáo chênh lệch. Xử lý mẫu số bằng 0. |
| K10 | Tỷ lệ tự trả y tế | `SUM(medical_bene_resp)` / `SUM(medical_total)` | Tách riêng, không trộn với thuốc |
| K11a | Tự trả thuốc theo bệnh mạn tính | `SUM(drug_oop)` / `SUM(drug_total)` trong nhóm người có bệnh X | Một người có nhiều bệnh nằm ở nhiều nhóm; tổng các nhóm không bằng toàn bộ. Thêm nhóm “không có bệnh” làm đối chứng |
| K11b | Tự trả y tế theo bệnh mạn tính | `SUM(medical_bene_resp)` / `SUM(medical_total)` trong nhóm | như K11a |
| K12a | Tự trả thuốc theo nhóm tuổi / giới | như K11a, nhóm theo age_grp, sex |---|
| K12b | Tự trả y tế theo nhóm tuổi / giới | như K11b, nhóm theo age_grp, sex |---|


## Nhóm C: Sử dụng dịch vụ

| ID | KPI | Công thức | Ghi chú |
|---|---|---|---|
| K13 | Số lần nhập viện / 1.000 người | số lần nhập viện / số người x 1.000 | đếm CLM_ID khác nhau (= dòng segment 1) |
| K14 | Số ngày nằm viện TB mỗi lần | SUM(CLM_UTLZTN_DAY_CNT) / số lần nhập viện | Chỉ dùng segment 1. `CLM_UTLZTN_DAY_CNT` có giá trị 0 (min 0, max 136); giữ giá trị 0 trong cả tử số và mẫu số. |
| K15 | Phân bố số bệnh mạn tính | % người có 0, 1, 2, ..., 11 bệnh | Đếm cờ = "có" |
| K16 | Chi phí TB theo số bệnh mạn tính | K02 trong từng nhóm số bệnh | |

## Nhóm D: Độ bền vững nhóm chi phí cao

| ID | KPI | Công thức | Mẫu số | Ghi chú |
|---|---|---|---|---|
| K17 | Độ bền vững | % người top 10% năm Y vẫn top 10% năm Y+1 | Người top 10% năm Y **còn sống và có dữ liệu năm Y+1**. Ghi thêm bản mẫu số = tất cả người top 10% năm Y. Báo cáo cả 2008→2009 và 2009→2010 | Biến thể hmo=0: dùng cột ‘người còn lại’; ‘mọi người top’ trộn việc đổi HMO. |
| K18 | Baseline tham chiếu | Recall@top10% của quy tắc "top 10% năm Y thì top 10% năm Y+1", tính trên cùng tập kiểm tra với mô hình | - | K17 (bản 'mọi người top') là giá trị gần đúng trên toàn bộ dữ liệu: 34.0% (2008→2009), 22.2% (2009→2010). Recall@top10% của baseline: 33.1% (2008→2009, tập test Sample 1), 21.8% (2009→2010, nhóm test); 34.5% và 23.2% (Sample 2, toàn bộ người) |

## Nhóm E: Bất thường (notebook 04)

Mọi chuỗi chuẩn hoá theo số ngày của tháng.

| ID | Chỉ số | Quy tắc cờ | Tham số |
|---|---|---|---|
| K19 | Chi phí mỗi ngày theo tháng (17 chuỗi: tổng, 4 nguồn, 12 nhóm bệnh gồm nhóm không bệnh) | abs(MoM) > ngưỡng, với MoM = x_t / x_(t-1) - 1 | ngưỡng = 15% |
| K20 | như K19 | abs(z) > ngưỡng, với z = (x_t - TB 6 tháng trước) / độ lệch chuẩn 6 tháng trước; và abs(MoM) >= 3% | z = 2.5; cửa sổ = 6 tháng; biên độ tối thiểu = 3% |
| K21 | Số claim mỗi ngày và chi phí mỗi claim theo tháng (tổng và 4 nguồn; không theo nhóm bệnh) | như K19, K20 | như K19, K20 |

Mọi chuỗi chuẩn hoá theo số ngày của tháng. K19 tính từ 2008-02; K20 chỉ tính từ 2008-07 (6 tháng đầu chưa đủ cửa sổ).

Đánh giá cờ: tự động chỉ có hai nhãn: "nghi hiệu ứng dữ liệu, cần xác nhận" (tháng từ 2008-01 đến 2008-03 hoặc từ 2009-10 trở đi, theo vị trí thời gian) và "cần kiểm tra thêm" (các cờ còn lại). Nhãn không phải kết luận nguyên nhân. Các cờ ngoài vùng được ghi chú tay trong cột ghi_chu (notebook 04, Ô 8).

Kết quả Sample 1: 203 cờ, trong đó 187 (92.1%) ở vùng đầu/cuối kỳ, 16 ngoài vùng.

## Nhóm F: Mô hình cảnh báo sớm (notebook 05)

| ID | Chỉ số | Công thức |
|---|---|---|
| K22 | recall@top10% | Trong 10% người có điểm rủi ro cao nhất, tỷ lệ người thật sự thuộc nhóm chi phí cao năm sau / tổng người thuộc nhóm đó |
| K23 | Lift@top10% | precision trong 10% điểm cao nhất / tỷ lệ nhóm cao nền (10%) |
| K24 | PR-AUC | Diện tích dưới đường precision-recall |
| K25 | So sánh baseline | K22 của mô hình so với K18, cùng tập kiểm tra |

Huấn luyện/kiểm tra chính trên 2008->2009 (70/30 theo người); kiểm tra phụ 2009->2010 chỉ trên người thuộc tập test; Sample 2 là kiểm tra độc lập (A026)

## Kiểm tra mỗi KPI 

| ID | Giá trị (2008 / 2009 / 2010) | Cách kiểm tra | Ngày |
|---|---|---|---|
| K01 | 694,566,986 / 740,019,096 / 435,259,940 | SQL (DuckDB) so với pandas; tính tay 3 người khớp total_cost | 15/11/2026 |
| K02 | 5,969.53 / 6,460.90 / 3,860.26 | SQL (DuckDB) so với pandas; tính tay 3 người khớp total_cost | 15/11/2026 |
| K03 | 2,260 / 3,140 / 1,910 | SQL (DuckDB) so với pandas; tính tay 3 người khớp total_cost | 15/11/2026 |
| K05 | 0.5549 / 0.4719 / 0.4893 | SQL (DuckDB) so với pandas | 15/11/2026 |
| K09 | 0.1677 / 0.1682 / 0.1676 (tất cả sự kiện) | SQL (DuckDB) so với pandas | 15/11/2026 |
| K10 | 0.1577 / 0.1621 / 0.1657 | SQL (DuckDB) so với pandas | 15/11/2026 |
| K13 | 236.32 / 220.83 / 123.42 | SQL (DuckDB) so với pandas | 15/11/2026 |
| K14 | 5.6029 / 5.6045 / 5.5041 | SQL (DuckDB) so với pandas | 15/11/2026 |