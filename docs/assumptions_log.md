# Assumptions & Decisions Log

---

### A001 - Sample 1 là mẫu chính
- Ngày: 13/11/2026
- Quyết định: toàn bộ làm sạch, KPI, bất thường, dashboard, mô hình chạy trên Sample 1.
- Lý do: Sample 1 có đủ 8 file (Beneficiary x3, Inpatient, Outpatient, PDE, Carrier A và B), nên nối được mọi bảng ở cấp từng người.
- Trạng thái: Đã xác nhận

### A002 - Sample 2 chỉ dùng để kiểm chứng
- Quyết định: chạy lại cùng code trên Sample 2, so KPI và chấm điểm mô hình đã huấn luyện từ Sample 1 (không huấn luyện lại).
- Lý do: kiểm tra code tái sử dụng được và kết quả có ổn định không.
- Giới hạn: kết quả giống nhau chỉ chứng tỏ dữ liệu nhất quán (cùng quy trình tổng hợp), không chứng minh điều gì về thực tế.
- Kiểm chứng (Sample 2, 114,618 và 112,845 người, 0 ID trùng Sample 1): mô hình Sample 1 không huấn luyện lại. Recall@10% 2008->2009: baseline 34.5%, logistic 41.1%, GB 41.5%; 2009->2010: 23.2%, 29.8%, 29.9%. Bootstrap logistic - baseline: +5.85 đến +7.34 (2008->2009), +5.83 đến +7.29 (2009->2010). K17: 34.3% và 23.0% (Sample 1: 34.0% và 22.2%); hmo=0: 31.2% và 21.0% (30.5% và 20.4%). K02 chênh dưới 1.0%; K13 dưới 0.3%; K14 dưới 1.2%. Notebook 01-04 chạy lại: không sửa code. So sánh KPI Sample 1 và Sample 2 (111 dòng): K01 đến K14 chênh tối đa 0.2% đến 1.35%; K11, K12 tối đa 2.3%. K15, K16 chênh lớn (tối đa 49.9%, 20.9%) ở nhóm 10 và 11 bệnh vì số người rất nhỏ. K17 giữa hai sample chênh dưới 1 điểm ở mọi biến thể.
- Trạng thái: Đã xác nhận

### A003 - Không nối dữ liệu giữa các sample
- Quyết định: không trộn file của Sample 1, 2, 3 trong cùng một phân tích.
- Lý do: mỗi sample là một tập người thụ hưởng độc lập. Nối theo DESYNPUF_ID giữa các sample là vô nghĩa. 
- Trạng thái: Đã kiểm tra: 0 `DESYNPUF_ID` trùng giữa `beneficiary_2008` của Sample 1 và Sample 2 (notebook 01).

### A004 - Mã hoá cờ bệnh mạn tính
- Quyết định: SP_* xem là 1 = có, 2 = không (theo codebook). Xác nhận bằng đếm giá trị duy nhất của từng cột.
- Ảnh hưởng: sai ở đây làm sai K11, K15, K16 và đặc trưng mô hình.
- Trạng thái: Đã kiểm tra: mọi cờ SP_* chỉ có giá trị 1 và 2, không thiếu (ví dụ SP_ALZHDMTA: 22,410 + 93,942 = 116,352).

### A005 - Dữ liệu là dữ liệu tổng hợp của Mỹ
- Quyết định: mọi báo cáo ghi rõ "synthetic Medicare data", không suy ra kết luận cho thị trường Việt Nam.
- Lý do: CMS nêu rõ giá trị suy luận thực tế của DE-SynPUF rất hạn chế.
- Trạng thái: Đã xác nhận

### A006 - Định dạng ngày
- Quyết định: ngày lưu dạng YYYYMMDD, chuyển sang kiểu date khi làm sạch; giá trị không chuyển được thì gắn cờ, không xoá.
- Trạng thái: Đã xác nhận (định dạng). Mọi cột ngày đã kiểm tra đều dài đúng 8 ký tự; khoảng 20071127 đến 20101231. Ép kiểu bằng hàm không báo lỗi khi sai (TRY), gắn cờ giá trị không ép được. 

### A007 - Xử lý Carrier Claims
- Quyết định (Sample 1): dùng Carrier A và B; kiểm tra hai file có phải hai nửa của cùng một bảng (cùng cột, CLM_ID không trùng) trước khi gộp. Carrier ở dạng rộng nên unpivot trước khi cộng tiền.
- Sample 2: Carrier A và B đã tải; còn cần kiểm tra cùng cột và không trùng CLM_ID.
- A và B cùng 142 cột, 0 `CLM_ID` trùng, ghép `UNION ALL` thành 4,741,335 claim (Sample 1). Chỉ 1 người xuất hiện ở cả hai file (98,626 người khác nhau). Đối chiếu tổng Carrier với Beneficiary khớp 100% (chênh lệch 0.00 USD, 100% người khớp, cả 3 năm và 3 hạng mục): xác nhận quy tắc lọc dòng của Codebook, ghép A+B và gán năm theo `CLM_THRU_DT`.
- Nhận xét: hai file có số dòng gần bằng nhau (Sample 1: 2,370,667 và 2,370,668; Sample 2: 2,372,957 mỗi file), nhiều khả năng là hai nửa theo số dòng của một file, người trùng là người nằm ở ranh giới. Khi tính chi phí theo người luôn ghép A+B rồi mới tổng hợp.
- Trạng thái: Đã xác nhận (Sample 1)

### A008 - Người mất trong kỳ
- Quyết định: người mất trong năm Y vẫn nằm trong mẫu số của năm Y; không có dòng ở các năm sau (1,814 người có ngày mất trong file 2008; 2009 có 114,538 dòng). Với độ bền vững (K17) và mô hình, ghi rõ cách xử lý người mất (loại khỏi mẫu số hay coi là không thuộc nhóm cao).
- Đã kiểm tra: 0 claim sau ngày mất ở Inpatient, Outpatient, PDE (Ô 18). Carrier chưa kiểm tra, làm ở notebook 02.
- Lý do: loại hay giữ đều thay đổi kết quả, nên báo cáo cả hai nếu khác biệt đáng kể.
- Trạng thái: Đã xác nhận

### A009 - Mẫu số cho KPI trên đầu người
- Quyết định: Mẫu số mọi KPI trên đầu người = người có dòng trong Beneficiary của năm đó, kể cả người chi phí 0. KPI thuốc dùng mẫu số chính là người có Part D, định nghĩa: PLAN_CVRG_MOS_NUM > 0 hoặc có ít nhất một PDE trong năm. Báo cáo thêm bản mẫu số = tất cả người thụ hưởng để so sánh.
- Lý do: Năm 2008 có 47,297 người (40.7%) với PLAN_CVRG_MOS_NUM = 0, nhưng 7,648 người trong số đó vẫn có PDE, nên cột này không đáng tin làm điều kiện duy nhất. Người có Part D theo định nghĩa mới: 76,703 / 96,029 / 99,548 (2008 / 2009 / 2010); theo riêng cột `PLAN_CVRG_MOS_NUM > 0`: 69,055 / 92,529 / 99,498. 11,198 người-năm có cột = 0 nhưng có PDE (7,648 + 3,500 + 50)
- Ảnh hưởng: K02, K03, K05, K06, K09.
- Trạng thái: Đã xác nhận

### A010 - Tổng chi phí gồm những gì
- Quyết định: total_cost = medical_total + drug_total. Lưu ý medical_total gồm phần Medicare trả, người bệnh chịu và bên khác; drug_total là tổng chi phí thuốc. Hai phần có thể không cùng định nghĩa chặt chẽ, nên mọi báo cáo đều tách riêng thuốc và y tế.
- Codebook: `TOT_RX_CST_AMT` là gross drug cost; `medical_total` là Medicare trả + người bệnh chịu + bên khác. Vẫn báo cáo tách riêng thuốc và y tế.
- Trạng thái: Đã xác nhận

### A011 - Định nghĩa "một lần nhập viện"
- Quyết định: Một lần nhập viện = một `CLM_ID Inpatient` = dòng `SEGMENT = 1` (Sample 1: 66,705). Số ngày nằm viện chỉ lấy từ segment 1. 
- Lý do: Không có segment 2 mồ côi ở Inpatient (Ô 19); segment 2 là phần tiếp nối của cùng claim.
- Trạng thái: Đã xác nhận

### A012 - Ngưỡng top 10%
- Quyết định: Ngưỡng top 10% tính riêng từng năm, trên toàn bộ người có dòng ở năm đó. Xếp hạng theo chi phí giảm dần, hoà thì theo `DESYNPUF_ID` tăng dần; `số người trong nhóm = ceil(10% × số người)`. Hoà tại ngưỡng: K05 2 đến 21 người, K06 46 đến 98 người; chặn trên của ảnh hưởng khoảng 0.3% tổng chi phí.
- Trạng thái: Đã xác nhận

### A013 - Ưu tiên gắn cờ hơn xoá
- Quyết định: ở bước làm sạch, bản ghi nghi lỗi được gắn cờ và liệt kê trong `dq_log.csv`. Chỉ loại khi chắc chắn lỗi (ví dụ ngày ra viện trước ngày nhập viện, claim sau ngày mất sẽ cân nhắc từng trường hợp).
- Trạng thái: Đã xác nhận

### A014 - Bất thường là quy tắc, không phải kết luận nguyên nhân
- Quyết định: cờ bất thường chỉ là tín hiệu để kiểm tra. Mỗi cờ ghi "bất thường thật / hiệu ứng dữ liệu / cần kiểm tra thêm". 
- Trạng thái: Đã xác nhận

### A015 - Đối chiếu tổng
- Quyết định: so tổng chi trả theo năm cộng từ claims (nội trú, ngoại trú, carrier) với các cột tổng trong Beneficiary. Báo cáo kết quả dù khớp hay lệch; nếu lệch, nêu giả thuyết nhưng không ép cho khớp.
- Công thức theo Codebook, Phụ lục 2 (xem `data_dictionary.md`).
- Outpatient có 278 claim mồ côi (392,320 USD) không gán được năm; chênh lệch với Beneficiary không thể vượt quá khoảng này do nguồn này, các nguồn khác ghi riêng.
- Chỉ SEGMENT 1, năm theo `CLM_THRU_DT`: 8/9 thành phần chi phí khớp 100% người ở cả 3 năm. (Sample 1). `BENRES_IP` lệch 344,860 / 136,600 / 19,000 USD (1.19% / 0.48% / 0.12%); khớp 99.975% người-năm (86 người-năm lệch, claims cao hơn Beneficiary 60 đến 34,000 USD, phần lệch nằm ở đồng chi trả). Nếu bỏ phần khấu trừ máu chỉ khớp 99.926%. Nguyên nhân chưa biết. SEGMENT 2 có tiền nhưng không nằm trong tổng Beneficiary: Inpatient Medicare trả 312,000 / 648,700 / 317,000 USD; Outpatient 5,036,520 / 6,239,960 / 3,563,560 USD. 
- Trạng thái: Đã xác nhận

### A016 - Gán năm cho claim theo CLM_THRU_DT
- Quyết định: gán năm theo `CLM_THRU_DT` (năm theo CLM`_THRU_DT khớp 100%, năm theo `CLM_FROM_DT` khớp thấp hơn); dòng SEGMENT 2 (không có ngày) kế thừa năm từ segment 1 cùng CLM_ID.
- Lý do: có claim bắt đầu cuối 2007 (min `CLM_FROM_DT`: 20071127 Inpatient, 20071212 Outpatient) nhưng min `CLM_THRU_DT` = 20080101.
- Trạng thái: Đã xác nhận

### A017 - Đọc mọi cột dạng text khi chuyển Parquet
- Quyết định: dùng all_varchar khi chuyển sang Parquet, ép kiểu ở notebook 02.
- Lý do: tránh đoán sai kiểu (ID, ngày YYYYMMDD, mã có số 0 đứng đầu như PLAN_CVRG_MOS_NUM).
- Trạng thái: Đã xác nhận

### A018 - Dòng SEGMENT 2 thiếu ngày là bình thường
- Quyết định: Giữ dòng SEGMENT 2 trong bảng claims (ip_c, op_c), nhưng không cộng vào chi phí theo năm (bene_year, KPI). Dòng SEGMENT 2 thiếu ngày kế thừa năm từ segment 1 chỉ để báo cáo riêng.
- Lý do: Beneficiary không tính SEGMENT 2 (đối chiếu tổng, Ô 9); cộng vào sẽ không khớp nguồn tham chiếu. Số tiền segment 2 ghi ở A015.
- Trạng thái: Đã đổi

### A019 - PDE có sự kiện chi phí 0
- Quyết định: giữ nguyên, báo cáo số lượng: 421,057 sự kiện (7.58%) có `TOT_RX_CST_AMT = 0` và `PTNT_PAY_AMT = 0` (notebook 01, Ô 20).
- Trạng thái: Đã xác nhận

### A020 - Outpatient: 278 claim chỉ có segment 2
- Quyết định: gắn cờ, đưa vào dq_log, tổng CLM_PMT_AMT 392,320 USD; không gán được năm nên loại khỏi chuỗi theo tháng và theo năm, nêu ảnh hưởng ở bước đối chiếu tổng.
- Trạng thái: Đã xác nhận

### A021 - PDE có PTNT_PAY_AMT lớn hơn TOT_RX_CST_AMT
- Quyết định: gắn cờ, không xoá. 287,424 sự kiện (5.18% của 5,552,421). K09 (tỷ lệ tự trả thuốc) tính hai bản: tất cả sự kiện / loại các sự kiện này, báo cáo chênh lệch.
- Phân rã: 126,392 sự kiện (2.28%) có tổng = 0 nhưng tự trả > 0; 161,032 (2.90%) có tổng > 0 nhưng tự trả > tổng. Các cặp phổ biến lệch nhỏ (10-20 USD, bội số của 10), nhưng có cặp lệch lớn hơn (90 -> 170). Nguyên nhân chưa biết; giả thuyết: làm tròn/nhiễu khi tạo dữ liệu tổng hợp. 
- Ảnh hưởng: K09, K11, K12.
- Trạng thái: Đã xác nhận

### A022 - Số tiền âm là hợp lệ
- Quyết định: giữ nguyên số âm, không coi là lỗi (Codebook).
- Số liệu Sample 1: Inpatient CLM_PMT_AMT 55 dòng (0.08%, min -8,000); Outpatient 2,566 dòng (0.32%, min -100); Beneficiary 2008: MEDREIMB_IP 12 người (min -3,000), MEDREIMB_OP 51 người (min -90). Không có số âm ở BENRES_*, PPPYMT_*, MEDREIMB_CAR, PDE.
- Số tiền không phải số: 0 trên các cột đã kiểm tra.
- Trạng thái: Đã xác nhận

### A023 - Người có tháng HMO
- Quyết định: Giữ, nhưng báo cáo bản độ nhạy (chỉ người có `hmo_mons = 0`) cho các KPI chi phí; dùng `hmo_mons` làm đặc trưng cho mô hình. Độ nhạy (chỉ người hmo=0): chi phí TB thấp hơn toàn bộ 3.9% / 3.2% / 4.7% (5,739 so với 5,970; 6,256 so với 6,461; 3,677 so với 3,860); trung vị thấp hơn 7.1% / 5.1% / 8.9%. Nhóm HMO > 0 có chi phí ghi nhận cao hơn, không thấy dấu hiệu thiếu claim trong tổng tiền. KPI không nhạy lắm.
- Lý do: 96,751 người-năm (28.15%) có `hmo_mons > 0`, claim FFS của nhóm này có thể thiếu.
- Trạng thái: Đã xác nhận

### A024 - Chuỗi theo tháng: đầu và cuối kỳ dữ liệu thấp
- Theo tháng (PDE): 2008-01 85,200 (29,794 người); 2008-02 127,033; 2008-03 161,641; từ 2008-04 đến 2009-12 khoảng 167 nghìn đến 186 nghìn; 2010-01 172,886 giảm đến 2010-12 43,838 (số người có PDE 57,921 xuống 18,313). Inpatient và Outpatient diễn biến tương tự. Beneficiary 2010 cũng thấp tương ứng, số người chỉ giảm 1.6%. Nguyên nhân chưa biết. 
- Quyết định: giữ nguyên dữ liệu; chỉ 2009 là năm đầy đủ; không kết luận xu hướng chi phí giữa các năm; cờ bất thường ở đầu và cuối kỳ gắn ‘hiệu ứng dữ liệu’. Chuỗi theo tháng chuẩn hoá theo số ngày (notebook 04, reports/figures/monthly_cost.png): cả 4 nguồn tăng dần trong 2008-01 đến 2008-03, tương đối ổn định đến khoảng 2009-09, rồi giảm liên tục tới hết 2010. Tổng chi phí chuỗi tháng lệch K01 khoảng 0.50M USD, khớp tổng chênh lệch BENRES_IP (500,460 USD). 
- Trạng thái: Đã xác nhận (quan sát).

### A025 - Nguồn chi phí y tế theo năm
- Quyết định: chi phí y tế theo năm (nội trú, ngoại trú, carrier; Medicare trả, người bệnh chịu, bên khác) lấy từ cột Beneficiary. Claims (SEGMENT 1) dùng cho phân tích theo tháng, số lần nhập viện, số ngày nằm viện.
- Lý do: claims khớp Beneficiary 100% ở 8/9 thành phần; thành phần còn lại (BENRES_IP) lệch 0.025% người-năm (A015). Dùng Beneficiary giữ nhất quán với nguồn chuẩn.
- Trạng thái: Đã xác nhận

### A026 - Thiết kế mô hình cảnh báo sớm
- Quyết định: nhãn = thuộc top 10% total_cost năm Y+1; đặc trưng chỉ từ năm Y. Huấn luyện/kiểm tra chính trên 2008->2009 (70/30 theo người, random_state=42, stratify theo nhãn). Kiểm tra phụ 2009->2010 chỉ trên nhóm người thuộc tập test (tránh trùng người với train). Sample 2 là kiểm tra độc lập (notebook 06).
- Lý do: chi phí 2010 không đầy đủ (A024) nên không huấn luyện trên 2009->2010; hạn chế nhãn 2010 khi báo cáo.
- Kiểm tra rò rỉ (Sample 1): không trùng người giữa train/test; đặc trưng cùng năm Y (assert); AUC từng đặc trưng cao nhất 0.803 (car_cost); ngưỡng nhãn lấy từ train (15,708 USD) trùng ngưỡng toàn quần thể (recall 40.28% so với 40.13%). Xáo trộn nhãn (30 lần): gradient boosting recall trung bình 0.186 (độ lệch chuẩn 0.041, tối đa 0.252), logistic 0.194 (0.040, tối đa 0.297); mô hình thật 0.401, cao hơn trung bình xáo trộn khoảng 5 độ lệch chuẩn và cao hơn mọi lần xáo trộn. Mức nền 0.19 (cao hơn 0.10) xuất hiện ở cả mô hình tuyến tính nên không phải riêng của cây; nguyên nhân chưa biết. Chưa kiểm chứng: cờ bệnh năm Y có chỉ dựa trên claim năm Y hay không. Kiểm tra mức nền thứ hai (logistic, đặc trưng chuẩn hoá phân vị, 30 lần xáo trộn): recall trung bình 0.172 (0.047; 0.099 đến 0.268). Giả thuyết lệch phải chỉ ủng hộ một phần; nguyên nhân mức nền chưa xác định; không ảnh hưởng kết luận vì mô hình thật cao hơn mọi lần xáo trộn.
- Đặc trưng: 24 (bỏ total_cost và n_chronic vì cộng tuyến hoàn toàn với các cột khác). 
- Kết quả recall@10% (2008->2009; 2009->2010 nhóm test): baseline 33.1%; 21.8% | logistic 39.6%; 28.8% | gradient boosting 40.1%; 29.1%. Bootstrap 95% mức hơn baseline: logistic +5.35 đến +7.84; GB +5.71 đến +8.36; GB - logistic -0.29 đến +1.18 (chứa 0). Ưu tiên logistic. Hệ số lớn nhất: car_cost 0.46, op_cost 0.30, drug_total 0.25, sp_ischmcht 0.21; hệ số âm (drug_oop, n_adm) chưa có giải thích kiểm chứng; chỉ là tín hiệu tương quan.
- Trạng thái: Đã xác nhận

### A027 - K09 báo cáo theo khoảng
- Quyết định: tỷ lệ tự trả thuốc báo cáo cả hai bản: 16.8% (tất cả sự kiện) và 13.5% (loại 5.18% PDE có tự trả > tổng). Không chọn một bản làm "đúng".
- Lý do: loại 5.18% sự kiện làm tỷ lệ đổi 3.2 điểm; loại các sự kiện có tự trả > tổng cũng thiên về phía thấp theo cách chọn. Chưa biết nguyên nhân (A021).
- Trạng thái: Đã xác nhận

### A028 - Nhóm có Part D thay đổi theo năm
- Quyết định: K02d và K06 (cơ sở = người có Part D) không so sánh giữa các năm; đọc kèm bản "tất cả người thụ hưởng".
- Lý do: số người có Part D tăng 76,703 / 96,029 / 99,548 (2008/2009/2010), cộng hiệu ứng dữ liệu đầu và cuối kỳ (A024).
- Trạng thái: Đã xác nhận

### A029 - Quy tắc cờ bất thường
- Quyết định: Chuỗi theo tháng chuẩn hoá theo số ngày. Cờ khi abs(MoM) > 15%, hoặc abs(z) > 2.5 (trung bình trượt 6 tháng trước tháng xét) kèm abs(MoM) >= 3%. Tháng từ 2008-01 đến 2008-03 và từ 2009-10 trở đi gắn "nghi hiệu ứng dữ liệu, cần xác nhận"; còn lại "cần kiểm tra thêm". 16 cờ ngoài vùng được ghi chú tay (cột ghi_chu).
- Lý do: bản đầu bắt cả thay đổi 0.5% vì độ lệch chuẩn của chuỗi phẳng gần 0 (248 cờ, 34 ngoài vùng). Sau khi thêm biên độ tối thiểu 3%: 203 cờ, 187 (92.1%) ở vùng đầu/cuối kỳ, 16 ngoài vùng. Số cờ ngoài vùng dao động 3 đến 76 trên 27 tổ hợp tham số.
- Hạn chế: (1) Nhãn vùng đầu/cuối kỳ là đánh giá theo vị trí thời gian, không phải kết luận nguyên nhân (A014); (2) Suy giảm của ngoại trú có thể bắt đầu từ khoảng 2009-07, sớm hơn mốc 2009-10; (3) Chuỗi theo nhóm bệnh có bước nhảy ở ranh giới năm phụ thuộc cách định nghĩa nhóm (2009-01: khong_benh −20.3% với nhóm đổi theo năm, +40.2% với nhóm cố định theo 2008; strketia −9.6% và −22.0%); không diễn giải cờ tháng 1 của các chuỗi này. Nguyên nhân chưa biết.; (4) z không tính được cho 2008-01 đến 2008-06.
- Kết luận: không có cờ nào đủ cơ sở để gọi là bất thường thật.
- Trạng thái: Đã xác nhận

### A030 - Dashboard trên Excel
- Quyết định: dashboard dựng hoàn toàn trên Excel (PivotTable, slicer, bảng có cấu trúc, SUMIFS/COUNTIFS/INDEX-MATCH, data validation, conditional formatting). Không dùng công cụ BI khác.
- Giới hạn: "thời gian thực" trong Excel nghĩa là làm mới dữ liệu (Refresh All); slicer không dùng chung được giữa hai PivotTable khác nguồn.
- Trạng thái: Đã xác nhận

---

## Header gợi ý cho `dq_log.csv`

```
rule_id,table,rule_description,records_affected,pct_of_table,action,notes
```