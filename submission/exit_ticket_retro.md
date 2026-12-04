# Exit ticket va retro - Day 20 - Nhom T001

> Moi so lieu trong file nay deu la do that bang `svmlab.iaa_video`, `svmlab.check_tracks` va
> `svmlab.gold_compare` tren cac file XML trong `submission/cvat_export/`.

## Tu cham (7 diem)

### 1. Chi so dong thuan nao thay doi ro nhat tu v0 sang v1?

**F1 micro tren clip overlap c07: 0,955 (v0) -> 0,955 (v1).** Chi so nay khong doi.

Chi so thay doi ro nhat la **so track-frame da khop**: **192 (v0) -> 198 (v1)**. Muon tang them 6
track-frame la track 9 (`traffic_light`, 7 frame) chi co o ban v1, khong co o ban v0.

Hai bang ke tie de biet:

- So track tren clip c07: **9 (v0) -> 10 (v1)**.
- F1 lop `traffic_light` tren c07 giu nguyen **0,812** o ca hai vong (13 TP, 6 FP, 0 FN).
  Do 6 FP do chinh track 9 khong co o v0 nen sanh v0 voi v1 thi luon co 6 hinh o v1 khong co o v0.

Diem dang chu y: F1 = 0,955 rat cao nhung **edit = 0** o phan lon cac clip. Ly do la v0 va v1 la
hai lan export cua **cung mot nguoi gan**, nen chi so nay do sanh giua hai ban cua cung mot nguoi,
khong phai giua hai nguoi khac nhau. 10/11 cap (lop, clip) dat F1 = 1,000; cap con lai la
`traffic_light` o c07.

### 2. Quy tac hoac ca bien nao kho xu ly nhat?

**R-T001-5 (ghi mau den giao thong) - CR-T001-02 - clip c07, frame 0.**

Track 9 (`traffic_light`, 7 frame) duoc them o v1 voi `color=unknown` o ca 7 frame, trong khi den
nguoi di bo sang ro. Nghia la "khong xac dinh duoc mau" bi hieu nham la "chua biet nen de unknown".
Day la nguon cua **6 FP** va keo F1 lop `traffic_light` xuong 0,812. Sau khi sua theo CR-T001-02
(ghi dung mau den quan sat duoc, chi dung `unknown` khi den qua nho hoac qua mo) va CR-T001-04
(track 1-2 frame la nhan rac), lop nay khong con nhot doi.

Ca bien thu hai: **R-T001-7 (mot vat the mot track ID) - CR-T001-04 - clip c07, frame 4-8.**
`svmlab.check_tracks` tren `cvat_export/v1/T001_c07.xml` bao **16 muc QCV-21** (muc chinh): hop
`traffic_sign` nhay toi 116 px giua f7 va f8, hop `traffic_light` nhay toi 124 px. Sau khi mo CVAT
doi chieu tung dong, ca nhom ket luan day la **do phan giai do va camera/den di chuyen nhanh**,
khong phai gop hai vat the - nen khong tach track, chi bo sung quy tac dung `occluded`.

### 3. Nhom quyet dinh Release, Hold hay Rework?

**Release.** Ly do theo dung thu tu quy tac cua lab, tinh tu `gold_compare`:

| Kiem tra | Gia tri | Ket qua |
|---|---|---|
| So loi nang | 0 | Qua |
| Dong phieu khong hop le | 0 | Qua |
| Mau kiem | 66 nhan (>= 60) | Qua |
| Loi chinh | 3/66 = 4,5% (nguong <= 5%) | Qua |
| Ca mo ho cho duyet | 0 | Qua |

Khong co ca mo ho cho duyet du CR-T001-06 (de xuat xuat lai C03, C04, C06 o dinh dang CVAT for
video 1.1) van con **cho duyet**, vi quy tac R-T001-2 da duoc duyet nen khong con ca mo ho tren
mau da kiem.

Diem F1 tren overlap clip theo `gold_report.md`: **F1 = 1,000, diem F1 = 15,0/15**.

## Retro nhom (3 diem)

### 1. Buoc nao trong quy trinh nhom muon giu lai? Vi sao?

**Buoc doi vai kiem cheo va phan xu team-gold (Task 6).** Sau khi cac thanh vien gan doc lap
xong v1, doi vai de nguoi khac review lai cung mot clip. Cach nay bat duoc ca nhom tu dong
giai ma truoc: khong ai danh nhieu mot clip ma khong co nguoi khac so voi cung frame.

Ket qua cu the tren clip overlap c07: nhom phat hien **track 9** (den nguoi di bo, 7 frame) chi
co o ban v1, khong co o ban v0. Day la nguon cua 6 FP va la ly do F1 lop `traffic_light` chi dat
0,812. Neu khong co buoc doi vai, nhom se khong bao gio biet minh them mot vat the.

### 2. Buoc nao khi nhom mat thoi gian hoac bat dong nhieu nhat?

**Buoc doi chieu thuoc tinh cho den giao thong (R-T001-5), clip c07.** Mot den nguoi bi ban xoa o mot
nua cac frame va giu o nua con lai nen ghi `unknown` o ca 7 frame. O CVAT, nhanh mot nhanh khong
giup phan biet "den tat" voi "khong do duoc mau", va ca nhom phai quay lai xem tung frame.

Tinh huong cu the: mot nguoi khong ro den o ria khung hinh hay den dang chay, nen ghi `unknown` cho
ca 7 frame; nguoi khac thay den sang ro nen cung ghi `unknown` cho ca 7 frame. Hai ban giong nhau
ve hinh nhung khac nhau chi mot thuoc tinh - cong cu do tu dong ket luan khong giup, chi khi doi
vai moi tach duoc. Do la ly do nhom nghien cuu them mot CR rieng cho quy tac nay (CR-T001-02).

### 3. Lan sau nhom se doi viec gi va ai se phu trac?

| Viec | Phu trac | Han |
|---|---|---|
| Xuat lai C03, C04, C06 o dinh dang **CVAT for video 1.1** (Actions -> Export task dataset, tat Save images) va ban gia tri ra `cvat_export/v1/` | Duc | Truoc khi nop |
| Ghi ten file XML theo dung chuan `T001_<clip>_<alias>.xml` ngay tu khi export, thay vi de `T001_C03_thanh.xml` | Thanh | Ngay khi export |
| Moi thuoc tinh co tinh chat "doi duoc trong mot track" deu ghi vao guideline, kem bang chung tu clip that | Duc | Khi lap guideline v1.1 |
| Chay `svmlab.check_tracks` tren tung file v1 ngay sau khi export, chua xong export nao de lai den cuoi buoi | Thanh | Sau moi lan export |
| Phan xu het 16 muc QCV-21 cua clip c07 (mo CVAT xac nhan tung dong) truoc khi dung clip nay lam mau QC | Thanh | Truoc khi nop |
| Luu mot bang danh sach thuoc tinh de co so doi "den sang" / "den tat" / "khong do duoc" o che do khong doi nguon hinh | Thanh | Dung o c07 |
