# Data Dictionary

Nguồn: CMS DE-SynPUF (dữ liệu **tổng hợp**). Khoá nối giữa mọi bảng: `DESYNPUF_ID`.

> **Cảnh báo của Codebook:** dữ liệu là synthetic. Cờ bệnh mạn tính và `BENE_DEATH_DT` được tính từ claim giả lập (có thể không tái lập chính xác), và không nên suy luận cho dân số Medicare thật.

Cột "XM" (xác minh): ✓ = cột tồn tại trong file thật (notebook 01) và ý nghĩa đã đối chiếu Codebook.

## Quy ước chung

- Tất cả cột được lưu dạng **text** khi chuyển sang Parquet (`all_varchar`). Ép kiểu ở notebook 02.
- Mọi cột ngày có dạng số `YYYYMMDD` (không phải kiểu date). Chuyển bằng `strptime(col, '%Y%m%d')` (DuckDB) hoặc `to_date(col, "yyyyMMdd")` (PySpark).
- Mỗi sample là một tập người thụ hưởng độc lập (Sample 1 và Sample 2: 0 ID trùng). Không nối dữ liệu giữa các sample.
- Người mất trong 2008-2010 không có dòng ở các năm sau đó.
- Số tiền: USD. **Giá trị âm là hợp lệ** (Sample 1: Inpatient CLM_PMT_AMT 55 dòng âm, min -8,000; Outpatient 2,566 dòng âm, min -100; MEDREIMB_IP 2008 có 12 người âm, min -3,000; MEDREIMB_OP 51 người âm, min -90). Không coi âm là lỗi. Không có giá trị không phải số trong các cột tiền đã kiểm tra.
- `MEDREIMB_*` chỉ gồm Medicare fee-for-service. Người có tháng HMO > 0 sẽ thiếu claim trong các bảng claims, cần lưu ý khi diễn giải chi phí.
- Chia file thành Carrier A/B và "Inpatient/Outpatient 3 năm trong một file" là cách chia của bộ sample; đã kiểm tra trên dữ liệu thật (xem mục Số dòng).
- Số sự kiện tăng dần trong 3 tháng đầu 2008 và giảm liên tục suốt 2010 ở PDE, Inpatient, Outpatient; chỉ 2009 là năm đầy đủ (A024)..

## Số dòng thực tế

| Bảng | Sample 1 | Sample 2 | Số cột | Ghi chú |
|---|---|---|---|---|
| beneficiary_2008 | 116,352 | 116,395 | 32 | Sample 1: 1,814 người có ngày mất |
| beneficiary_2009 | 114,538 | 114,618 | 32 | |
| beneficiary_2010 | 112,754 | 112,845 | 32 | |
| inpatient | 66,773 | 66,494 | 81 | Sample 1: 66,705 dòng SEGMENT 1 + 68 dòng SEGMENT 2; không có segment 2 mồ côi. |
| outpatient | 790,790 | 792,562 | 76 | Sample 1: 779,537 dòng SEGMENT 1 + 11,253 dòng SEGMENT 2; 278 claim chỉ có segment 2. |
| pde | 5,552,421 | 5,561,154 | 8 | `PDE_ID` không trùng (Sample 1) |
| carrier_a | 2,370,667 | 2,372,957 | 142 | |
| carrier_b | 2,370,668 | 2,372,957 | 142 | Sample 1: cùng cột với A, 0 CLM_ID trùng, 1 người xuất hiện ở cả A và B; Sample 2: CLM_ID trùng (cả A và B). |

## 1. Beneficiary Summary (mỗi người mỗi năm một dòng; 3 file 2008/2009/2010)

| Cột | Ý nghĩa | Kiểu gốc / cách xử lý | Dùng cho | XM |
|---|---|---|---|---|
| DESYNPUF_ID | Mã người thụ hưởng | text | khoá nối | ✓ |
| BENE_BIRTH_DT | Ngày sinh | YYYYMMDD | tuổi, nhóm tuổi | ✓ |
| BENE_DEATH_DT | Ngày mất (rỗng nếu còn sống) | YYYYMMDD | mẫu số, kiểm tra claim sau khi mất | ✓ |
| BENE_SEX_IDENT_CD | Giới tính: 1 = nam, 2 = nữ | mã | phân nhóm | ✓ |
| BENE_RACE_CD | Chủng tộc: 1 = White, 2 = Black, 3 = Others, 5 = Hispanic (không có mã 4) | mã | (tuỳ chọn) | ✓ |
| BENE_ESRD_IND | Bệnh thận giai đoạn cuối. Mã `0` / `Y`| text | phân nhóm, đặc trưng mô hình | ✓ |
| SP_STATE_CODE | Mã bang, 2 ký tự số có số 0 đứng đầu (ví dụ "01" = AL, "05" = CA) | text | (tuỳ chọn) | ✓ |
| BENE_COUNTY_CD | Mã quận/hạt | text | (tuỳ chọn) | ✓ |
| BENE_HI_CVRAGE_TOT_MONS | Số tháng có Part A (0-12) | số | mẫu số theo tháng | ✓ |
| BENE_SMI_CVRAGE_TOT_MONS | Số tháng có Part B (0-12) | số | mẫu số theo tháng | ✓ |
| BENE_HMO_CVRAGE_TOT_MONS | Số tháng HMO (0-12). > 0: claim FFS có thể thiếu | số | gắn cờ, giới hạn diễn giải | ✓ |
| PLAN_CVRG_MOS_NUM | Số tháng có Part D. **Kiểu Char** ("00" đến "12", có số 0 đứng đầu), phải ép kiểu trước khi dùng | text -> int | một trong hai điều kiện xác định Part D (xem A009); không dùng riêng lẻ. | ✓ |
| SP_ALZHDMTA | Alzheimer / sa sút trí tuệ | 1 = Yes, 2 = No | nhóm bệnh | ✓ |
| SP_CHF | Suy tim | 1 = Yes, 2 = No | nhóm bệnh | ✓ |
| SP_CHRNKIDN | Bệnh thận mạn | 1 = Yes, 2 = No | nhóm bệnh | ✓ |
| SP_CNCR | Ung thư | 1 = Yes, 2 = No | nhóm bệnh | ✓ |
| SP_COPD | Bệnh phổi tắc nghẽn mạn tính | 1 = Yes, 2 = No | nhóm bệnh | ✓ |
| SP_DEPRESSN | Trầm cảm | 1 = Yes, 2 = No | nhóm bệnh | ✓ |
| SP_DIABETES | Đái tháo đường | 1 = Yes, 2 = No | nhóm bệnh | ✓ |
| SP_ISCHMCHT | Bệnh tim thiếu máu cục bộ | 1 = Yes, 2 = No | nhóm bệnh | ✓ |
| SP_OSTEOPRS | Loãng xương | 1 = Yes, 2 = No | nhóm bệnh | ✓ |
| SP_RA_OA | Viêm khớp dạng thấp / thoái hoá khớp | 1 = Yes, 2 = No | nhóm bệnh | ✓ |
| SP_STRKETIA | Đột quỵ / TIA | 1 = Yes, 2 = No | nhóm bệnh | ✓ |
| MEDREIMB_IP, BENRES_IP, PPPYMT_IP | Nội trú: Medicare trả / người bệnh chịu / bên thanh toán chính khác trả (tổng năm) | tiền | chi phí nội trú, đối chiếu tổng | ✓ |
| MEDREIMB_OP, BENRES_OP, PPPYMT_OP | Ngoại trú: như trên | tiền | chi phí ngoại trú, đối chiếu tổng | ✓ |
| MEDREIMB_CAR, BENRES_CAR, PPPYMT_CAR | Carrier (bác sĩ): như trên | tiền | chi phí bác sĩ, đối chiếu tổng | ✓ |

**Cờ `SP_*`**: Không được cộng thẳng cột để đếm người bệnh (sẽ ra kết quả sai); đếm bằng `SP_x = '1'`.

## 2. Inpatient Claims (mỗi dòng là một SEGMENT của claim; 3 năm trong một file)

**Khoá:** (`CLM_ID`, `SEGMENT`). Mỗi claim có 1 hoặc 2 SEGMENT. Sample 1: 66,705 dòng SEGMENT 1 và 68 dòng SEGMENT 2; không có cặp (CLM_ID, SEGMENT) lặp; mọi segment 2 đều có segment 1 tương ứng. Segment 2 không có ngày và không có CLM_UTLZTN_DAY_CNT nhưng có tiền (66/68 dòng có CLM_PMT_AMT khác 0), phải cộng vào chi phí.” 

| Cột | Ý nghĩa | Dùng cho | XM |
|---|---|---|---|
| DESYNPUF_ID | Mã người thụ hưởng | khoá nối | ✓ |
| CLM_ID, SEGMENT | Khoá claim và đoạn | kiểm tra trùng theo cặp | ✓ |
| CLM_FROM_DT, CLM_THRU_DT | Ngày bắt đầu / kết thúc claim | phân kỳ (gán năm theo `CLM_THRU_DT`), kiểm tra ngày | ✓ |
| PRVDR_NUM | Mã cơ sở y tế | (tuỳ chọn) | ✓ |
| CLM_PMT_AMT | Tiền Medicare trả cho claim (có thể âm) | tử số MEDREIMB_IP | ✓ |
| CLM_PASS_THRU_PER_DIEM_AMT | Tiền pass-through mỗi ngày | tử số MEDREIMB_IP | ✓ |
| NCH_PRMRY_PYR_CLM_PD_AMT | Bên thanh toán chính khác trả | tử số PPPYMT_IP | ✓ |
| NCH_BENE_IP_DDCTBL_AMT | Người bệnh: khấu trừ nội trú | tử số BENRES_IP | ✓ |
| NCH_BENE_PTA_COINSRNC_LBLTY_AM | Người bệnh: đồng chi trả Part A | tử số BENRES_IP | ✓ |
| NCH_BENE_BLOOD_DDCTBL_LBLTY_AM | Người bệnh: khấu trừ máu | tử số BENRES_IP | ✓ |
| CLM_ADMSN_DT | Ngày nhập viện | số lần nhập viện | ✓ |
| NCH_BENE_DSCHRG_DT | Ngày ra viện **hoặc ngày mất** | kiểm tra ngày | ✓ |
| CLM_UTLZTN_DAY_CNT | Số ngày nằm viện (không tính ngày ra viện); giá trị 0 đến 136 (Sample 1), chỉ có ở segment 1. | KPI ngày nằm viện | ✓ |
| CLM_DRG_CD | Mã nhóm chẩn đoán DRG | (tuỳ chọn) | ✓ |
| AT_PHYSN_NPI, OP_PHYSN_NPI, OT_PHYSN_NPI | Mã NPI bác sĩ | (tuỳ chọn) | ✓ |
| ADMTNG_ICD9_DGNS_CD | Chẩn đoán lúc nhập viện | (tuỳ chọn) | ✓ |
| ICD9_DGNS_CD_1..10, ICD9_PRCDR_CD_1..6, HCPCS_CD_1..45 | Chẩn đoán, thủ thuật, mã dịch vụ | (tuỳ chọn) | ✓ |

**Công thức theo Codebook (Phụ lục 2), dùng cho đối chiếu tổng:**
*(chỉ SEGMENT 1, năm theo CLM_THRU_DT)*
- `MEDREIMB_IP = CLM_PMT_AMT + CLM_UTLZTN_DAY_CNT x CLM_PASS_THRU_PER_DIEM_AMT.` 
Segment 2 không có CLM_UTLZTN_DAY_CNT nên tích với pass-through per diem cần thử hai cách ở bước đối chiếu tổng (xem A015).
- `BENRES_IP = NCH_BENE_IP_DDCTBL_AMT + NCH_BENE_PTA_COINSRNC_LBLTY_AM + NCH_BENE_BLOOD_DDCTBL_LBLTY_AM.` 
Đối chiếu Sample 1: khớp 99.975% người-năm; 86 người-năm lệch (claims > Beneficiary), xem A015.
- `PPPYMT_IP = NCH_PRMRY_PYR_CLM_PD_AMT.`

**Lưu ý:** `NCH_BENE_DSCHRG_DT` - `CLM_ADMSN_DT` có thể lệch 1 so với `CLM_UTLZTN_DAY_CNT`, không dùng làm ngưỡng kiểm tra cứng.

## 3. Outpatient Claims

**Khoá:** (`CLM_ID`, `SEGMENT`). Outpatient **không có** `CLM_ADMSN_DT`, `NCH_BENE_DSCHRG_DT`, `CLM_UTLZTN_DAY_CNT`, `CLM_PASS_THRU_PER_DIEM_AMT` (chỉ Inpatient có). Sample 1: 779,537 dòng SEGMENT 1, 11,253 dòng SEGMENT 2 (không có ngày; 11,042 dòng có CLM_PMT_AMT khác 0, 10,148 dòng có đồng chi trả nên phải cộng). 278 claim chỉ có segment 2 (tổng CLM_PMT_AMT 392,320 USD) không gán được năm (A020).

| Cột | Ý nghĩa | Dùng cho | XM |
|---|---|---|---|
| DESYNPUF_ID, CLM_ID, SEGMENT | Khoá | nối, kiểm tra trùng | ✓ |
| CLM_FROM_DT, CLM_THRU_DT | Ngày claim | phân kỳ | ✓ |
| PRVDR_NUM | Mã cơ sở y tế | (tuỳ chọn) | ✓ |
| CLM_PMT_AMT | Tiền Medicare trả (có thể âm) | tử số MEDREIMB_OP (= CLM_PMT_AMT) | ✓ |
| NCH_PRMRY_PYR_CLM_PD_AMT | Bên thanh toán chính khác trả | tử số PPPYMT_OP | ✓ |
| NCH_BENE_BLOOD_DDCTBL_LBLTY_AM | Người bệnh: khấu trừ máu | tử số BENRES_OP | ✓ |
| NCH_BENE_PTB_DDCTBL_AMT | Người bệnh: khấu trừ Part B | tử số BENRES_OP | ✓ |
| NCH_BENE_PTB_COINSRNC_AMT | Người bệnh: đồng chi trả Part B | tử số BENRES_OP | ✓ |
| AT_PHYSN_NPI, OP_PHYSN_NPI, OT_PHYSN_NPI | Mã NPI bác sĩ | (tuỳ chọn) | ✓ |
| ADMTNG_ICD9_DGNS_CD | Chẩn đoán lúc nhập | (tuỳ chọn) | ✓ |
| ICD9_DGNS_CD_1..10, ICD9_PRCDR_CD_1..6, HCPCS_CD_1..45 | Chẩn đoán, thủ thuật, mã dịch vụ | (tuỳ chọn) | ✓ |

**Công thức**
*(chỉ SEGMENT 1, năm theo CLM_THRU_DT)*
- `MEDREIMB_OP = CLM_PMT_AMT`
- `BENRES_OP = NCH_BENE_BLOOD_DDCTBL_LBLTY_AM + NCH_BENE_PTB_DDCTBL_AMT + NCH_BENE_PTB_COINSRNC_AMT`
- `PPPYMT_OP = NCH_PRMRY_PYR_CLM_PD_AMT`

## 4. Prescription Drug Events (mỗi lần cấp phát thuốc một dòng)

| Cột | Ý nghĩa | Dùng cho | XM |
|---|---|---|---|
| DESYNPUF_ID | Mã người thụ hưởng | khoá nối | ✓ |
| PDE_ID | Mã sự kiện thuốc (không trùng) | kiểm tra trùng | ✓ |
| SRVC_DT | Ngày cấp phát | phân kỳ theo tháng/năm | ✓ |
| PROD_SRVC_ID | Mã sản phẩm thuốc (NDC) | (tuỳ chọn) | ✓ |
| QTY_DSPNSD_NUM, DAYS_SUPLY_NUM | Số lượng, số ngày dùng | (tuỳ chọn) | ✓ |
| PTNT_PAY_AMT | Người bệnh tự trả | tử số tỷ lệ tự trả thuốc | ✓ |
| TOT_RX_CST_AMT | **Gross** drug cost (tổng chi phí thuốc, không phải số tiền Medicare trả) | chi phí thuốc, mẫu số tự trả | ✓ |

Tỷ lệ tự trả = `PTNT_PAY_AMT` / `TOT_RX_CST_AMT`; xử lý mẫu số bằng 0 (có sự kiện chi phí 0). Chi phí thuốc không có trong bảng Beneficiary, chỉ lấy được từ file này. 47,297 người (40.7%) năm 2008 `có PLAN_CVRG_MOS_NUM = 0`, nhưng 7,648 người trong số đó vẫn có ít nhất một PDE trong 2008 nên cột này không đủ để xác định Part D (A009). Giá trị: PTNT_PAY_AMT từ 0 đến 170, TOT_RX_CST_AMT từ 0 đến 570, không âm. 287,424 sự kiện (5.18%) có `PTNT_PAY_AMT > TOT_RX_CST_AMT`, gồm 126,392 sự kiện có tổng = 0 và 161,032 sự kiện có tổng > 0 (A021). 421,057 sự kiện có cả hai bằng 0 (A019).

## 5. Carrier Claims (dạng rộng: lặp theo dòng dịch vụ 1..13; 2 file A và B)

**Khoá:** `CLM_ID` (Carrier không có `SEGMENT`). A và B có cùng 142 cột và không trùng CLM_ID, ghép bằng UNION ALL. Chỉ 1 `DESYNPUF_ID` xuất hiện ở cả hai file (98,626 người khác nhau); luôn ghép A+B rồi mới tổng hợp theo người.

| Cột | Ý nghĩa | Dùng cho | XM |
|---|---|---|---|
| DESYNPUF_ID, CLM_ID | Khoá | nối, kiểm tra trùng | ✓ |
| CLM_FROM_DT, CLM_THRU_DT | Ngày claim | phân kỳ | ✓ |
| LINE_PRCSG_IND_CD_1..13 | Mã trạng thái xử lý dòng | điều kiện lọc dòng| ✓ |
| LINE_NCH_PMT_AMT_1..13 | Medicare trả theo dòng | MEDREIMB_CAR | ✓ |
| LINE_BENE_PTB_DDCTBL_AMT_1..13 | Người bệnh: khấu trừ Part B theo dòng | BENRES_CAR | ✓ |
| LINE_COINSRNC_AMT_1..13 | Đồng chi trả theo dòng | BENRES_CAR | ✓ |
| LINE_BENE_PRMRY_PYR_PD_AMT_1..13 | Bên thanh toán chính khác trả theo dòng | PPPYMT_CAR | ✓ |
| LINE_ALOWD_CHRG_AMT_1..13 | Số tiền được duyệt theo dòng | điều kiện lọc dòng | ✓ |
| PRF_PHYSN_NPI_1..13, TAX_NUM_1..13, HCPCS_CD_1..13 | Bác sĩ thực hiện, mã số thuế, mã dịch vụ | (tuỳ chọn) | ✓ |
| ICD9_DGNS_CD_1..8, LINE_ICD9_DGNS_CD_1..13 | Chẩn đoán (claim, theo dòng) | (tuỳ chọn) | ✓ |

**Điều kiện lọc dòng theo Codebook:** chỉ tính tiền ở dòng có `LINE_PRCSG_IND_CD_k = 'A'`, hoặc (`'R'` hoặc `'S'`) và `LINE_ALOWD_CHRG_AMT_k > 0`. Nếu bỏ qua điều kiện này, tổng sau khi unpivot sẽ lệch so với `MEDREIMB_CAR`. 

**Đã đối chiếu:** tổng sau khi lọc dòng và ghép A+B khớp 100% với MEDREIMB_CAR, BENRES_CAR, PPPYMT_CAR của Beneficiary (cả 3 năm).

- `MEDREIMB_CAR = tổng LINE_NCH_PMT_AMT_k`
- `BENRES_CAR = tổng (LINE_BENE_PTB_DDCTBL_AMT_k + LINE_COINSRNC_AMT_k)`
- `PPPYMT_CAR = tổng LINE_BENE_PRMRY_PYR_PD_AMT_k`

## Quy tắc kiểm tra dữ liệu liên quan tới các lưu ý trên

- Trùng khoá Inpatient/Outpatient: kiểm tra theo (`CLM_ID`, `SEGMENT`), không theo `CLM_ID` riêng.
- Không coi số tiền âm là lỗi.
- Không dùng `NCH_BENE_DSCHRG_DT` - `CLM_ADMSN_DT` làm ngưỡng kiểm tra cứng.
- Claim bắt đầu cuối 2007 (min `CLM_FROM_DT` = 20071127 Inpatient, 20071212 Outpatient) là claim vắt qua ranh giới năm: gán năm theo `CLM_THRU_DT`.
- SEGMENT 2: giữ trong bảng claims nhưng không cộng vào chi phí theo năm (A018).
- PDE: gắn cờ `PTNT_PAY_AMT > TOT_RX_CST_AMT` (A021), không xoá.

## Bảng dẫn xuất (điền khi tạo)

| Bảng | Mức chi tiết | Tạo ở | Cột chính |
|---|---|---|---|
| bene_year | người thụ hưởng x năm | notebook 02/03 | tuổi, giới tính, ESRD, số bệnh mạn tính, chi phí từng hạng mục, chi phí thuốc, tự trả, cờ Part D |
| month_segment | tháng x nhóm bệnh x nhóm tuổi | notebook 03/04 | tổng chi phí, số claim, số người |
| kpi_summary | KPI x năm | notebook 03 | giá trị, mẫu số |
| anomaly_flags | kỳ x chỉ số | notebook 04 | giá trị, độ lệch, đánh giá |
| top10_mix | năm x (10% cao nhất / 90% còn lại) | notebook 07 | chi phí theo 4 hạng mục, số nhập viện