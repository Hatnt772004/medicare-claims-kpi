# Ghi chú tải dữ liệu

## Nguồn

- Trang chính thức CMS: *Medicare Claims Synthetic Public Use Files (SynPUFs)*, "CMS 2008-2010 Data Entrepreneurs' Synthetic Public Use File (DE-SynPUF)".
- Trang dự phòng (cùng danh sách file): hhs.gov/guidance, mục "2008-2010 Data Entrepreneurs Synthetic PUF Download Page Sample N".
- Tài liệu đi kèm cần tải để đối chiếu: **DE 1.0 Codebook (PDF)** và **DE 1.0 Data Users Document (PDF)**.
  Lưu vào `docs/reference/`.

Ngày tải: `13/11/2026`

## Quy tắc tên file

`DE1_0_2008_to_2010_<Loại>_Sample_<số>[A|B].zip` tại `downloads.cms.gov/files/`.
Các file Beneficiary và Inpatient/Outpatient tải từ trình duyệt có thêm tiền tố số (`176541_`). Giữ nguyên tên như đã tải.

## Lệnh tải (PowerShell, chạy trong thư mục sample tương ứng)

```powershell
curl.exe -L -C - --fail -O <link>
```

- `-C -` tiếp tục tải dở, `--fail` báo lỗi thay vì lưu trang lỗi thành file zip.
- Link đã dùng thành công:
  - `https://downloads.cms.gov/files/DE1_0_2008_to_2010_Carrier_Claims_Sample_2A.zip`
  - `https://downloads.cms.gov/files/DE1_0_2008_to_2010_Carrier_Claims_Sample_2B.zip`
  - `https://downloads.cms.gov/files/DE1_0_2008_to_2010_Prescription_Drug_Events_Sample_1.zip`
  - `https://downloads.cms.gov/files/DE1_0_2008_to_2010_Carrier_Claims_Sample_1A.zip`
  - `https://downloads.cms.gov/files/DE1_0_2008_to_2010_Carrier_Claims_Sample_1B.zip`


## Kiểm tra zip bằng PowerShell

```powershell
Get-ChildItem *.zip | ForEach-Object {
    tar -tf $_.FullName *> $null
    if ($LASTEXITCODE -eq 0) { "OK     $($_.Name)" } else { "LOI    $($_.Name)" }
}
```
