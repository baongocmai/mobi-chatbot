
I. TỔNG QUAN HỆ THỐNG

## 1. Mục đích và ý nghĩa của Tài liệu

Tài liệu được xây dựng nhằm mục đích giúp người dùng hiểu và sử dụng sản phẩm Portal Cloud một cách dễ dàng và hiệu quả.

## 2. Phạm vi áp dụng

Tài liệu này được áp dụng cho Hệ thống vận hành dịch vụ và quản lý thanh toán với các tính năng chính:

- Quản lý tài khoản/ Khách hàng đăng nhập tài khoản online
- Vận hành dịch vụ máy ảo/ Tạo máy ảo
- Vận hành dịch vụ máy ảo/ Vận hành dịch vụ máy ảo
- Vận hành dịch vụ máy ảo/ Nâng cấp cấu hình máy ảo
- Giám sát hiệu năng máy ảo/ Đăng ký nhận thông tin hiệu năng máy ảo
- Vận hành dịch vụ lưu trữ (Volume)/ Tạo volume mới
- Vận hành dịch vụ lưu trữ(Volume)/ Chỉnh sửa thông tin volume
- Vận hành dịch vụ lưu trữ (Volume)/ Gắn/gỡ volume với máy ảo
- Vận hành dịch vụ lưu trữ (Volume)/ Xóa volume
- Vận hành dịch vụ cloud storage/ Tạo backup bucket
- Vận hành dịch vụ cloud storage/ Sửa thông tin backup bucket
- Vận hành dịch vụ cloud storage/ Xác thực, cấp phép đọc ghi backup bucket
- Quản lý thanh toán/ Quản lý lịch sử nạp tiền
- Quản lý thanh toán/ Nạp tiền vào tài khoản khách hàng

## 3. Các thuật ngữ và viết tắt

| Thuật ngữ   | Giải thích thuật ngữ                                                                                                                                                                                                                                                                                                                                  |
|-------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| TH          | Trường hợp                                                                                                                                                                                                                                                                                                                                            |
| Region      | Miền (Miền Bắc, Miền Nam). Hệ thống Portal Cloud dùng để mua bán các dịch vụ Cloud bao gồm tạo máy ảo, volume, backup bucket... và các dịch vụ Cloud này có hạ tầng ở 2 miền Bắc và Nam. Khi truy cập trang Web để sử dụng dịch vụ, khách hàng có thể chọn sử dụng dịch vụ Cloud ở hạ tầng miền Bắc hoặc Nam tùy theo Region được lựa chọn tương ứng. |

## 4. Cấu trúc tài liệu

Giới thiệu về mục đích, cấu trúc, các thuật ngữ viết tắt trong tài liệu

Các chức năng của hệ thống được phân quyền cho người dùng sử dụng Đối tượng sử dụng hệ thống

Phần 3: Hướng dẫn sử dụng các chức năng được nêu ở mục 2

II. GIỚI THIỆU CÁC CHỨC NĂNG

## 1. Các chức năng của hệ thống phân quyền cho người dùng

|   STT | Tính năng                          | Yêu cầu sau sửa chữa                                                                                                                                                                                                                                   |
|-------|------------------------------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
|     1 | Vận hành dịch vụ máy ảo/Tạo máy ảo | - Khôi phục lại chức năng đang bị lỗi đáp ứng tối thiểu như thiết kế chức năng của hệ thống: cho phép khách hàng mới chủ động khởi tạo máy ảo một cách dễ dàng, hệ thống thiết kế dưới dạng thực hiện từng bước giúp đơn giản hóa quá trình thiết lập. |

| STT   | Tính năng                                       | Yêu cầu sau sửa chữa                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          |
|-------|-------------------------------------------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
|       |                                                 | - Giao diện chọn Region/Zone khi tạo máy ảo. - Tạo được máy ảo trên tối thiểu 02 Cluster Cloud khác cài đặt phần mềm Open Stack phiên bản Train thuộc hệ thuộc Public Cloud của MobiFone (02 cluster trang bị năm 2021) tương ứng theo lựa chọn Region/Zone của khách hàng. theo các bước: • Chọn loại máy ảo, nhập tên máy ảo • Tự động đề xuất khu vực dựa trên vị trí của khách hàng • Chọn gói cấu hình máy ảo • Lựa chọn sử dụng IP public hay không • Chọn dung lượng volume gốc • Chọn hệ điều hành • Chọn keypair • Nhập public key sẵn có • Review thông tin • Tự động thanh toán • Sinh máy ảo theo các thông tin được nhập - Cho phép khi tạo máy ảo sẽ lựa chọn được nhiều hệ điều hành phiên bản khác nhau mà theo nhu cầu người dùng muốn cài đặt. - Cho phép khi thao tác tạo máy ảo sử dụng các thanh trượt/kéo thả để thuận tiện cho người dùng thay đổi các yêu cầu về số CPU/RAM/Dung lượng ổ cứng. Có hiển thị bảng giá khi lựa chọn cấu hình. - Các thao tác người dùng thực hiện bằng giao diện đồ họa. |
| 2     | Vận hành dịch vụ máy ảo/Vận hành dịch vụ máy ảo | - Khôi phục lại chức năng đang bị lỗi đáp ứng tối thiểu như thiết kế chức năng của hệ thống - Thực hiện thành công các thao tác đối với máy ảo trên tối thiểu 02 Cluster Cloud khác cài đặt phần mềm Open Stack phiên bản Train thuộc hệ thuộc Public Cloud của MobiFone (02 cluster trang bị năm 2021) tương ứng theo lựa chọn Region/Zone của khách hàng, gồm tối thiểu các thao tác sau: + Bật máy ảo + Tắt máy ảo + Khởi động lại máy ảo + Kết nối console vào giao diện máy ảo + Xem performance máy ảo + Điều chỉnh gói cấu hình + Thay đổi tên máy ảo + Gắn, gỡ volume + Thay đổi security group                                                                                                                                                                                                                                                                                                                                                                                                                       |

|   STT | Tính năng                                                         | Yêu cầu sau sửa chữa                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                         |
|-------|-------------------------------------------------------------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
|     3 | Vận hành dịch vụ máy ảo/Nâng cấp cấu hình máy ảo                  | - Cho phép khi thao tác thay đổi cấu hinh máy ảo sử dụng các thanh trượt/kéo thả để thuận tiện cho người dùng thay đổi các yêu cầu về số CPU/RAM/Dung lượng ổ cứng. Có hiển thị bảng giá khi lựa chọn cấu hình thay đổi. - Các thao tác người dùng thực hiện bằng giao diện đồ họa. - Tác động vào hạ tầng Cloud bằng các hàm API. - Khôi phục lại chức năng đang bị lỗi đáp ứng tối thiểu như thiết kế chức năng của hệ thống: Chức năng cho phép khách hàng thay đổi (nâng lên) gói cấu hình máy ảo mới, đồng thời giữ nguyên máy ảo hiện hành và được áp dụng gói cấu hình mới. - Thực hiện thành công các thao tác nâng cấp cấu hình máy ảo trên tối thiểu 02 Cluster Cloud khác cài đặt phần mềm Open Stack phiên bản Train thuộc hệ thuộc Public Cloud của MobiFone (02 cluster trang bị năm 2021) tương ứng theo lựa chọn Region/Zone của khách hàng, gồm tối thiểu các thao tác sau: |
|     4 | Giám sát hiệu năng máy ảo/Đăng ký nhận thông tin hiệu năng máy ảo | - Thực hiện thành công các thao tác quản lý Đăng ký nhận thông tin máy ảo trên tối thiểu 02 Cluster Cloud khác cài đặt phần mềm Open Stack phiên bản Train thuộc hệ thuộc Public Cloud của MobiFone (02 cluster trang bị năm 2021) tương ứng theo lựa chọn Region/Zone của khách hàng, gồm tối thiểu các thao tác sau: + Đăng ký nhận thông tin hiệu năng máy ảo: + Chọn nhận thông tin hiệu năng máy ảo + Nhập thông số ngưỡng đạt cảnh báo + Đăng ký thành công (không tính phí) - Các thao tác người dùng thực hiện bằng giao diện đồ họa. - Tác động vào hạ tầng Cloud bằng các hàm API. - Có giao diện đăng ký dịch vụ Managed Service - Có tùy chọn dịch vụ: cảnh báo qua email/SMS/cảnh báo qua điện thoại - Tương tác với người dùng qua giao diện đồ họa - Tương tác với các hệ thống Cloud/Giám sát qua API.                                                                       |
|     5 | Vận hành dịch vụ lưu trữ (Volume)/Tạo volume mới                  | - Thực hiện thành công các thao tác Tạo volume mới trên tối thiểu 02 Cluster Cloud khác cài đặt phần mềm Open Stack phiên bản Train thuộc hệ thuộc Public Cloud của                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          |

| STT   | Tính năng                                                    | Yêu cầu sau sửa chữa                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      |
|-------|--------------------------------------------------------------|-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
|       |                                                              | MobiFone (02 cluster trang bị năm 2021) tương ứng theo lựa chọn Region/Zone của khách hàng, gồm tối thiểu các thao tác sau: +Nhập thông tin volume +Tự động đề xuất khu vực dựa trên vị trí của khách hàng +Tự động chọn ngày bắt đầu, ngày kết thúc dự kiến +Tự động hiển thị giá theo dung lượng volume +Tự động thanh toán - Các thao tác người dùng thực hiện bằng giao diện đồ họa. - Tác động vào hạ tầng Cloud bằng các hàm API.                                                                                                                   |
| 6     | Vận hành dịch vụ lưu trữ (Volume)/Chỉnh sửa thông tin volume | - Thực hiện thành công các thao tác Chỉnh sửa thông tin Volume trên tối thiểu 02 Cluster Cloud khác cài đặt phần mềm Open Stack phiên bản Train thuộc hệ thuộc Public Cloud của MobiFone (02 cluster trang bị năm 2021) tương ứng theo lựa chọn Region/Zone của khách hàng, gồm tối thiểu các thao tác sau: • Nhập thông tin chỉnh sửa volume • Chỉnh sửa dung lượng volume • Chỉnh sửa thời gian sử dụng volume • Tự động cập nhật giá • Tự động cập nhật ngày hết hạn • Tiến hành thanh toán - Các thao tác người dùng thực hiện bằng giao diện đồ họa. |
| 7     | Vận hành dịch vụ lưu trữ (Volume)/Gắn/gỡ volume với máy ảo   | - Tác động vào hạ tầng Cloud bằng các hàm API. - Thực hiện thành công các thao tác Gắn/gỡ volume với máy ảo trên tối thiểu 02 Cluster Cloud khác cài đặt phần mềm Open Stack phiên bản Train thuộc hệ thuộc Public Cloud của MobiFone (02 cluster trang bị năm 2021) tương ứng theo lựa chọn Region/Zone của khách hàng, gồm tối thiểu các thao tác sau: + Lựa chọn máy ảo + Gắn/gõ volume với máy ảo - Các thao tác người dùng thực hiện bằng giao diện đồ họa. - Tác động vào hạ tầng Cloud bằng các hàm API.                                           |
| 8     | Vận hành dịch vụ lưu trữ (Volume)/Xoá volume                 | - Thực hiện thành công các thao tác Xóa volume với máy ảo trên tối thiểu 02 Cluster Cloud khác cài đặt phần mềm Open Stack phiên bản Train thuộc hệ thuộc Public Cloud của MobiFone (02 cluster trang bị năm 2021) tương ứng theo lựa chọn Region/Zone của khách hàng, gồm tối thiểu các thao tác sau: • Kiểm tra trạng thái volume trước khi xoá • Xoá volume                                                                                                                                                                                            |

| STT   | Tính năng                                                             | Yêu cầu sau sửa chữa                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     |
|-------|-----------------------------------------------------------------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
|       |                                                                       | - Các thao tác người dùng thực hiện bằng giao diện đồ họa. - Tác động vào hạ tầng Cloud bằng các hàm API.                                                                                                                                                                                                                                                                                                                                                                                                |
| 9     | Vận hành dịch vụ cloud storage/Tạo backup bucket                      | Khôi phục lại chức năng đang bị lỗi đáp ứng tối thiểu như thiết kế chức năng của hệ thống: Chức năng cho phép khách hàng tạo mới backup bucket. Giao diện tạo Bucket (Container) với các thông tin: Tên, Dung lượng, Giới hạn thư mục/file trong Container, set tickbox Cho phép đọc với danh sách User có thể đọc trong Listbox. Các thao tác thực hiện: + Nhập thông tin backup bucket + Tự động cập nhật giá + Tự động cập nhật ngày hết hạn + Tạo API kết nối vào backup bucket + Tự động thanh toán |
| 10    | Vận hành dịch vụ cloud storage/Sửa thông tin backup bucket            | Khôi phục lại chức năng đang bị lỗi đáp ứng tối thiểu như thiết kế chức năng của hệ thống: Chức năng cho phép khách hàng chỉnh sửa thông tin backup bucket đã có.                                                                                                                                                                                                                                                                                                                                        |
| 11    | Vận hành dịch vụ cloud storage/Hiển thị danh sách backup bucket       | Khôi phục lại chức năng đang bị lỗi đáp ứng tối thiểu như thiết kế chức năng của hệ thống: Cho phép khách hàng tìm kiếm, xem và quản lý danh sách các backup bucket đã tạo trên hệ thống. Hiển thị các bucket theo bảng với các cột: Tên, Tổng số Object trong Container, Dung lượng, các Action có thể thao tác gồm Thêm Container, tải file lên Bucket, Sửa, Xóa Bucket, tìm kiếm theo tên bucket                                                                                                      |
| 12    | Vận hành dịch vụ cloud storage/Xoá backup bucket                      | Khôi phục lại chức năng đang bị lỗi đáp ứng tối thiểu như thiết kế chức năng của hệ thống: Chức năng cho phép khách hàng thực hiện xóa backup bucket trên danh sách. Các thao tác thực hiện: + Xoá backup bucket + Thông báo yêu cầu xác nhận                                                                                                                                                                                                                                                            |
| 13    | Vận hành dịch vụ cloud storage/Xác thực, cấp phép đọc ghi back bucket | Khôi phục lại chức năng đang bị lỗi đáp ứng tối thiểu như thiết kế chức năng của hệ thống: Chức năng cho phép khách hàng cấp quyền đọc ghi backup bucket cho tài khoản người dùng khác. Các thao tác bao gồm: + Xác thực thông tin kết nối + Xác nhận quyền đọc/ghi bucket                                                                                                                                                                                                                               |
| 14    | Quản lý thanh toán/Quản lý lịch sử nạp tiền                           | Khôi phục lại chức năng đang bị lỗi đáp ứng tối thiểu như thiết kế chức năng của hệ thống: Hệ thống cho phép khách hàng xem lịch sử các lần nạp tiền (nạp điểm) vào tài khoản của khách hàng.                                                                                                                                                                                                                                                                                                            |

|   STT | Tính năng                                            | Yêu cầu sau sửa chữa                                                                                                                                                                                                                                                                                                                                                                                                                                                                       |
|-------|------------------------------------------------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
|    15 | Quản lý thanh toán/Nạp tiền vào tài khoản khách hàng | Khôi phục lại chức năng đang bị lỗi đáp ứng tối thiểu như thiết kế chức năng của hệ thống: Sau khi Khách hàng nộp tiền qua phương thức chuyển khoản hoặc nộp tiền trực tiếp, thì nhân viên bán hàng có thể xác nhận nạp tiền(nạp điểm) cho khách hàng, số tiền tương ứng sẽ được cộng vào tài khoản trả trước của khách hàng. Các bước thực hiện như sau: § Chọn khách hàng § Chọn phương thức thanh toán § Điền số tiền(điểm) § Nạp tiền vào tài khoản § Gửi thư thông báo cho khách hàng |

## 2. Đối tượng sử dụng

Hệ thống bao gồm những nhóm người sử dụng được liệt kê dưới bảng sau:

|   STT | Tên vai trò trong hệ thống   | Giải thích vai trò                                                                                                                                                                               |
|-------|------------------------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
|     1 | Khách hàng                   | Truy cập và sử dụng hệ thống để đăng ký các dịch vụ tài nguyên, máy ảo cloud trên hệ thống và trả tiền để được sử dụng các dịch vụ                                                               |
|     2 | Quản trị hệ thống            | Quản lý, monitor các dịch vụ, kiểm tra log lỗi, quản lý người dùng, quản lý các danh mục định sẵn ngay trên Portal                                                                               |
|     3 | Nhân viên bán hàng           | Bán các dịch vụ, đăng ký dịch vụ cho khách hàng khi khách hàng đến mua dịch vụ trực tiếp                                                                                                         |
|     4 | Nhân viên hỗ trợ             | Tiếp nhận yêu cầu hỗ trợ từ khách hàng ngay trên Portal và có thể chuyển tiếp yêu cầu hỗ trợ đến bộ phận kỹ thuật để xử lý                                                                       |
|     5 | Quản lý bán hàng             | Quản lý các cấp nhân viên bán hàng và kiểm tra, thống kê các đơn hàng dịch vụ đã bán cho khách hàng, thống kê các khách hàng có dịch vụ sắp hết hạn để thông báo cho khách hàng gia hạn dịch vụ… |

- 6 Kế toán

Xuất báo cáo doanh thu từ các dịch vụ đã bán cho khách hàng.

III. HƯỚNG DẪN SỬ DỤNG CÁC CHỨC NĂNG

## 1. Vận hành dịch vụ máy ảo

## 1.1 Đăng nhập thông tin tài khoản

-  Đường dẫn: Truy cập trang chủ Portal Cloud > Đăng nhập
-  Mô tả chức năng
- Sau khi khách hàng đã đăng ký tài khoản thành công, khách hàng thực hiện đăng nhập tài khoản của mình đã đăng ký vào hệ thống
- TH: Đối với Khách hàng không chọn xác thực bằng email hay sms.
1. Bước 1: Tại màn hình trang chủ portal Khách hàng chọn Đăng nhập
2. Bước 2: Tại màn hình đăng nhập , khách hàng thực hiện nhập địa chỉ email và mật khẩu đăng ký.
3. Bước 3: Chọn nút 'Đăng nhập'

- TH2: Đối với khách hàng có đăng ký xác thực tài khoản bằng email hoặc sms.
1. Bước 1: Sau khi đăng nhập thông tin user và password, chọn nút đăng nhập > hệ thống sẽ gửi mã xác nhận qua email/ sms
- Tại màn hình gửi mã xác nhận chọn phương thức xác thực > chọn nút 'Đồng ý'
2. Bước 2: Nhập mã xác thực

3. Bước 3: Sau khi nhập mã xác thực xong chọn Submit

## 1.2 Tạo máy ảo

a. Tạo máy ảo trên region miền Bắc

-  Đường dẫn: Chọn Region miền Bắc > Máy ảo > Danh sách máy ảo > Thêm mới máy ảo
-  Mô tả chức năng
1. Bước 1: Chọn region miền Bắc:
2. Bước 2: Menu > Máy ảo > Danh sách máy ảo

3. Bước 3: Tại màn hình Danh sách máy ảo > Thực hiện chọn nút 'Thêm mới máy ảo'
4. Bước 4: Tại màn hình tạo máy ảo:
- Chọn máy ảo:

Boot từ Volume

- Nhập thông tin máy ảo:

Lưu ý: Tại phần đăng nhập thông tin máy ảo nhập tên máy máy ảo có thể tích chọn địa chỉ IP là có hoặc không.

- Chọn cấu hình

- Chọn cấu hình Volume
- Chọn hệ điều hành:

Lưu ý: hệ điều hành có 2 loại là Window và Linux

- TH1: Nếu chọn Windows

- TH2:  Nếu chọn Linux: thì sẽ có thêm Keypair
- Chọn Keypair: cho phép người dùng SHH vào máy chủ linux

- Hoàn thành: tại phần hoàn thành: Khách hàng có thể chọn thời gian sử dụng là 1; 6; 12 hoặc 24 tháng và khách hàng có thể nhập mã ưu đãi sử dụng.

Lưu ý: nếu khách hàng chưa nạp tiền vào tài khoản thì khách hàng phải thực hiện nạp tiền vào khoản trước khi mua máy ảo.

Nếu khách hàng chưa nạp tiền / số dư không đủ thì hệ thống sẽ có cảnh báo yêu cầu nạp tiền

b. Chức năng tạo máy ảo trên region miền Nam

-  Đường dẫn: Chọn region miền Nam > Menu > Máy ảo > Danh sách máy ảo.
-  Mô tả chức năng

1. Bước 1: Chọn region Miền Nam
2. Bước 2: Menu > Máy ảo > Danh sách máy ảo
3. Bước 3: Tại màn hình Danh sách máy ảo chọn chọn 'thêm mới máy ảo'

4. Bước 4: Tại màn hình tạo máy ảo:
- Chọn loại máy ảo

Boot từ Volume

- Nhập thông tin máy ảo

Lưu ý: Tại phần thông tin máy ảo nhập tên máy ảo, có thể tích chọn địa chỉ IP là có hoặc không

- Chọn cấu hình
- Chọn cấu hình Volume
- Chọn hệ điều hành

Lưu ý: hệ điều hành có 2 loại là Window và Linux

+ TH1: Nếu chọn Window

+ TH2: Nếu chọn là Linux: thì sẽ có thêm phần tạo Keypair

- Chọn cấu hình Keypair
- Hoàn thành: tại phần hoàn thành: Khách hàng có thể chọn thời gian sử dụng là 1; 6; 12 hoặc 24 tháng và khách hàng có thể nhập mã ưu đãi sử dụng.

Lưu ý: nếu khách hàng chưa nạp tiền vào tài khoản thì khách hàng phải thực hiện nạp tiền vào khoản trước khi mua máy ảo.

Nếu khách hàng chưa nạp tiền / số dư không đủ thì hệ thống sẽ có cảnh báo yêu cầu nạp tiền

## 1.3 Vận hành dịch vụ máy ảo

## 1.3.1 Tắt máy ảo

a. Trên region miền Bắc

Để thực hiện tắt máy ảo, Khách hàng thực hiện như sau:

-  Đường dẫn: Chọn region miền Bắc > Menu > Máy ảo > Danh sách máy ảo
-  Mô tả chức năng
1. Bước 1: Chọn region miền Bắc > Bên menu trái chọn máy ảo > Chọn danh sách máy ảo:

2. Bước 2: Tại phần danh sách máy ảo, chọn tên máy ảo tắt

3. Bước 3: Tại màn hình chi tiết máy ảo > Chọn tắt máy ảo

Sau khi chọn tắt máy ảo, hệ thống sẽ hiển thị popup xác nhận > chọn vào 'có' để thực hiện tắt máy ảo.

Màn hình sau khi thực hiện tắt máy ảo, trạng thái của máy ảo sẽ chuyển sang trạng thái off.

b. Trên region miền Nam

Để thực hiện tắt máy ảo trên region miền Nam, Khách hàng thực hiện như sau:

-  Đường dẫn: Chọn region miền Nam > Menu > Máy ảo > Danh sách máy ảo
-  Mô tả chức năng
1. Bước 1: Chọn region miền Nam bên góc phải > Bên menu trái chọn máy ảo > Chọn danh sách máy ảo:
2. Bước 2: Tại phần danh sách máy ảo, chọn tên máy ảo cần tắt

3. Bước 3: Tại màn hình chi tiết máy ảo > Chọn tắt máy ảo

Sau khi chọn tắt máy ảo, hệ thống sẽ hiện thị popup xác nhận > chọn vào 'có' để thực hiện tắt máy ảo.

Màn hình sau khi thực hiện tắt máy ảo, trạng thái của máy ảo sẽ chuyển sang trạng thái off

## 1.3.2 Bật máy ảo

a. Trên region miền Bắc

Để thực hiện bật máy ảo trên region miền Bắc, Khách hàng thực hiện như sau:

-  Đường dẫn: Chọn region miền Bắc > Menu > Máy ảo > Danh sách máy ảo
-  Mô tả chức năng

1. Bước 1: Chọn region miền Bắc bên góc phải > Bên menu trái chọn máy ảo > Chọn danh sách máy ảo:
2. Bước 2: Tại phần danh sách máy ảo, chọn tên máy ảo cần bật

3. Bước 3: Tại màn hình chi tiết máy ảo > Chọn bật máy ảo

Sau khi chọn bật máy ảo, hệ thống sẽ hiện thị popup xác nhận > chọn vào 'có' để thực hiện tắt máy ảo.

Màn hình sau khi thực hiện bật máy ảo, trạng thái của máy ảo sẽ chuyển sang trạng thái online

b. Trên region miền Nam

Để thực hiện bật máy ảo trên region miền Nam, Khách hàng thực hiện như sau:

-  Đường dẫn: Chọn region miền Nam > Menu > Máy ảo > Danh sách máy ảo
-  Mô tả chức năng
1. Bước 1: Chọn region miền Nam bên góc phải > Bên menu trái chọn máy ảo > Chọn danh sách máy ảo:

2. Bước 2: Tại phần danh sách máy ảo, chọn tên máy ảo cần tắt

3. Bước 3: Tại màn hình chi tiết máy ảo > Chọn bật máy ảo

Sau khi chọn bật máy ảo, hệ thống sẽ hiện thị popup xác nhận > chọn vào 'có' để thực hiện tắt máy ảo.

Màn hình sau khi thực hiện bật máy ảo, trạng thái của máy ảo sẽ chuyển sang trạng thái online

## 1.3.3 Khởi động lại máy ảo

a. Trên region miền Bắc

Để thực hiện khởi động lại máy ảo trên region miền Bắc, Khách hàng thực hiện như sau:

-  Đường dẫn: Chọn region miền Bắc > Menu > Máy ảo > Danh sách máy ảo
-  Mô tả chức năng

1. Bước 1: Chọn region miền Bắc bên góc phải > Bên menu trái chọn máy ảo > Chọn danh sách máy ảo:
2. Bước 2: Tại phần danh sách máy ảo, chọn tên máy ảo cần khởi động lại

3. Bước 3: Tại màn hình chi tiết máy ảo > Chọn khởi động lại máy ảo

Sau khi chọn khởi động lại máy ảo, hệ thống sẽ hiện thị popup xác nhận > chọn vào 'có' để thực hiện khởi động lại máy ảo.

Màn hình sau khi thực hiện khởi động lại máy ảo

b. Trên region miền Nam

Để thực hiện khởi động lại máy ảo trên region miền Nam, Khách hàng thực hiện như sau:

-  Đường dẫn: Chọn region miền Nam > Menu > Máy ảo > Danh sách máy ảo
-  Mô tả chức năng

1. Bước 1: Chọn region miền Nam bên góc phải > Bên menu trái chọn máy ảo > Chọn danh sách máy ảo:
2. Bước 2: Tại phần danh sách máy ảo, chọn tên máy ảo cần khởi động lại

3. Bước 3: Tại màn hình chi tiết máy ảo > Chọn khởi động lại máy ảo

Sau khi chọn khởi động lại máy ảo, hệ thống sẽ hiện thị popup xác nhận > chọn vào 'có' để thực hiện khởi động lại máy ảo.

Màn hình sau khi thực hiện khởi động lại máy ảo

## 1.3.4 Kết nối console vào giao diện máy ảo

a. Trên Region miền Bắc

Để thực hiện kết nối các giao diện máy ảo, khách hàng thực hiện như sau:

-  Đường dẫn: Chọn Region miền Bắc > Máy ảo > Danh sách máy ảo
-  Mô tả chức năng
1. Bước 1: Chọn Region miền Bắc bên góc phải > Bên menu trái chọn máy ảo > Chọn danh sách máy ảo

2. Bước 2: Tại phần danh sách máy ảo, chọn tên máy ảo cần kết nối console
3. Bước 3: Tại màn hình chi tiết máy ảo > Chọn VNC

+ Bước 4: Tại màn hình VNC chọn nút Send CtrlAltDel

+ Bước 5: Thực hiện đăng nhập vào máy

b. Trên Region miền Nam

Để thực hiện kết nối vào giao diện máy ảo, khách hàng thực hiện như sau:

-  Đường dẫn: Chọn Region miền Nam > Máy ảo > Danh sách máy ảo
-  Mô tả chức năng

1. Bước 1: Chọn Region miền Nam > Bên menu trái chọn máy ảo > Chọn danh sách máy ảo
2. Bước 2: Tại phần danh sách máy ảo ,chọn tên máy ảo cần kết nối console

3. Bước 3: Tại màn hình chi tiết máy ảo > Chọn VNC

+ Bước 4: Tại màn hình VNC chọn nút Send CtrlAltDel

+ Bước 5: Thực hiện đăng nhập vào máy

## 1.3.5 Xem performance máy ảo

a. Trên region miền Bắc

Để thực hiện xem performance máy ảo, khách hàng thực hiện như sau:

-  Đường dẫn: Chọn Region miền Bắc > Máy ảo > Danh sách máy ảo
-  Mô tả chức năng
1. Bước 1: Chọn region miền Bắc > Bên menu trái chọn máy ảo > Chọn danh sách máy ảo

2. Bước 2: Tại phần danh sách máy ảo, chọn tên máy ảo
3. Bước 3: Tại màn hình chi tiết máy ảo > Chọn giám sát

4. Bước 4: Màn hình hiển thị biểu đồ chi tiết giám sát máy ảo

b. Trên Region miền Nam

Để thực hiện xem performance máy ảo, khách hàng thực hiện như sau:

-  Đường dẫn: Chọn Region miền Nam > Máy ảo > Danh sách máy ảo
-  Mô tả chức năng
1. Bước 1: Chọn Region miền Nam > Bên menu trái chọn máy ảo > Chọn Danh sách máy ảo:

2. Bước 2: Tại phần Danh sách máy ảo, chọn tên máy ảo cần kết nối console
3. Bước 3: Tại màn hình chi tiết máy ảo > Chọn Giám sát máy ảo

4. Bước 4: Màn hình hiển thị biểu đồ chi tiết giám sát máy ảo

## 1.3.6 Điều chỉnh gói cấu hình

a. Trên Region miền Bắc

Để thực hiện xem điều chỉnh gói cấu hình máy ảo, khách hàng thực hiện như sau:

-  Đường dẫn: Chọn Region miền Bắc > Máy ảo > Danh sách máy ảo
-  Mô tả chức năng
1. Bước 1: Chọn Region miền Bắc > Bên menu trái chọn máy ảo > Chọn danh sách máy ảo

2. Bước 2: Tại màn hình danh sách máy ảo: chọn Nâng cấp gói cấu hình
3. Bước 3: Chọn gói cấu hình cao hơn

4. Bước 4: Chọn Hoàn thành: tại màn hình hoàn thành khách hàng có thể chọn thời gian sử dụng mong muốn > chọn vào nút 'Hoàn thành'

b. Trên Region miền Nam

Để thực hiện xem điều chỉnh gói cấu hình máy ảo, khách hàng thực hiện như sau:

-  Đường dẫn: Chọn Region miền Nam > Máy ảo > Danh sách máy ảo
-  Mô tả chức năng
1. Bước 1: Chọn Region miền Nam > Bên menu trái chọn máy ảo > Chọn danh sách máy ảo:

2. Bước 2: Tại màn hình danh sách máy ảo: chọn Nâng cấp gói cấu hình
3. Bước 3: Chọn gói cấu hình cao hơn

4. Bước 4: Chọn Hoàn thành: tại mục hoàn thành khách hàng có thể chọn thời gian sử dụng mong muốn > chọn vào nút 'Hoàn thành'

## 1.3.7 Thay đổi tên máy ảo

a. Trên Region miền Bắc

Để thực hiện thay đổi máy ảo, khách hàng thực hiện như sau:

-  Đường dẫn: Chọn Region miền Bắc > Máy ảo > Danh sách máy ảo
-  Mô tả chức năng

1. Bước 1: Chọn Region miền Bắc > Bên menu trái chọn máy ảo > Chọn danh sách máy ảo
2. Bước 2: Tại màn hình máy ảo chọn Cập nhật tên máy ảo

3. Bước 3: Nhập tên máy ảo cần sửa
4. Bước 4: Chọn lưu thông tin

Màn hình sau khi lưu thông tin

b. Trên Region miền Nam

Để thực hiện thay đổi máy ảo, khách hàng thực hiện như sau:

-  Đường dẫn: Chọn Region miền Nam > Máy ảo > Danh sách máy ảo
-  Mô tả chức năng

1. Bước 1: Chọn Region miền Nam > Bên menu trái chọn máy ảo > Chọn Danh sách máy ảo
2. Bước 2: Tại màn hình máy ảo chọn Cập nhật tên máy ảo

3. Bước 3: Nhập tên máy ảo cần sửa
4. Bước 4: Chọn lưu thông tin

Màn hình sau khi lưu thông tin

## 1.4 Nâng cấp máy ảo

a. Trên Region miền Bắc

Để thực hiện nâng cấp máy ảo, khách hàng thực hiện như sau:

-  Đường dẫn: Chọn Region miền Bắc > Máy ảo > Danh sách máy ảo

-  Mô tả chức năng
1. Bước 1: Bên menu trái chọn máy ảo > Chọn Danh sách máy ảo
2. Bước 2: Tại màn hình danh sách máy ảo: chọn Nâng cấp cấu hình

3. Bước 3: Thực hiện: Thay đổi RAM, thay đổi số vCPU

Sau khi nâng cấp máy ảo hệ thống tự động trừ phí của khách

4. Bước 4: Chọn nút 'Thực hiện nâng cấp' hàng

b. Trên Region miền Nam

Để thực hiện nâng cấp máy ảo, khách hàng thực hiện như sau:

-  Đường dẫn: Chọn Region miền Nam > Máy ảo > Danh sách máy ảo
-  Mô tả chức năng

1. Bước 1: Chọn Region miền Nam bên góc phải > Bên menu trái chọn máy ảo > Chọn Danh sách máy ảo

3. Bước 3: Thực hiện thay đổi RAM, thay đổi số vCPU
4. Bước 4: Chọn nút 'Thực hiện nâng cấp'

Sau khi nâng cấp máy ảo hệ thống tự dộng trừ phí của khách hàng

## 1.5 Giám sát hiệu năng máy ảo

a. Trên Region miền Bắc

Để thực hiện giám sát hiệu năng máy ảo, khách hàng thực hiện như sau:

-  Đường dẫn: Chọn Region miền Bắc > Máy ảo > Danh sách máy ảo
-  Mô tả chức năng

1. Bước 1: Chọn Region miền Bắc > Bên menu trái chọn máy ảo > Chọn Danh sách máy ảo
2. Bước 2: Tại màn hình danh sách máy ảo > Chọn tên máy ảo

3. Bước 3: Tại màn hình chi tiết máy ảo chọn 'Nhận hiệu năng máy ảo'
4. Bước 4: Thiết lập ngưỡng cảnh báo : nhập các thông số cảnh báo CPU và RAM
5. Bước 5: Chọn nút 'Lưu thông tin'

b. Trên Region miền Nam

Để thực hiện giám sát hiệu năng máy ảo, khách hàng thực hiện như sau:

-  Đường dẫn: Chọn Region miền Nam > Chọn menu bên góc trái > Chọn Máy ảo > Danh sách Máy ảo

-  Mô tả chức năng
1. Bước 1: Chọn Region miền Nam > Bên menu trái chọn máy ảo > Chọn Danh sách máy ảo
2. Bước 2: Tại màn hình danh sách máy ảo > Chọn tên máy ảo

3. Bước 3: Tại màn hình chi tiết máy ảo chọn 'Nhận hiệu năng máy ảo'
4. Bước 4: Thiết lập ngưỡng cảnh báo : nhập các thông số cảnh báo CPU và RAM
5. Bước 5: Chọn 'Lưu thông tin'
- 2. Vận hành dịch vụ lưu trữ (Volume)
- 2.1 Đăng nhập thông tin tài khoản

a. Trên Region miền Bắc

Để thực hiện tạo mới volume, khách hàng thực hiện như sau:

-  Đường dẫn: Chọn Region miền Bắc > Chọn menu bên góc trái > Chọn Volume > Danh sách Volume > Thêm volume
-  Mô tả chức năng
1. Bước 1: Chọn region miền Bắc > Chọn menu bên góc trái > Chọn volume > Chọn > Chọn Danh sách volume
2. Bước 2: Tại màn hình Danh sách máy ảo > thực hiện chọn nút 'Thêm volume'

3. Bước 3: Nhập thông tin tạo mới volume
- a) Chọn 1 tên máy ảo trong danh sách máy ảo dùng để gắn vào volume
- b) 2 loại volume là SSD và HD
- c) Kéo thay đổi chỉ số dung lượng mua thêm và số tháng sử dụng
4. Bước 4: Chọn nút tạo volume

b. Trên Region miền Nam

Để thực hiện tạo mới volume, khách hàng thực hiện như sau:

-  Đường dẫn: Chọn Region miền Nam > Chọn menu bên góc trái > Chọn Volume > Danh sách Volume > Thêm volume
-  Mô tả chức năng
1. Bước 1: Chọn region miền Nam > Chọn menu góc bên trái > Chọn Volume > Chọn Danh sách Volume

2. Bước 2: Tại màn hình danh sách volume, chọn thêm volume để
- tạo mới volume

3. Bước 3: Nhập thông tin tạo mới
- a) Chọn 1 tên máy ảo trong danh sách máy ảo dùng để gắn vào volume
- b) 2 loại volume là SSD và HD
- c) Kéo thay đổi chỉ số dung lượng mua thêm và số tháng sử dụng
4. Bước 4: Chọn nút tạo Volume
5. Bước 5: Hiển thị màn hình khi tạo volume mới

## 2.2 Chỉnh sửa thông tin Volume

a. Trên Region miền Bắc

Để thực hiện chỉnh sửa thông tin volume, khách hàng thực hiện như sau:

-  Đường dẫn:  Chọn  Region  miền  Bắc  >  Chọn  menu  bên  góc  trái  >  Chọn Volume > Danh sách Volume
-  Mô tả chức năng
1. Bước 1: chọn Region miền Bắc > Chọn menu bên góc trái > Chọn Volume > Danh sách Volume
2. Bước 2: tại màn hình danh sách Volume > Chọn tên Volume cần chỉnh sửa > chọn chọn nút 'sửa'

3. Bước 3: Thay đổi tên Volume
4. Bước 4: Chọn nút 'Sửa volume'

b. Trên Region miền Nam

Để thực hiện chỉnh sửa thông tin volume, khách hàng thực hiện như sau:

-  Đường dẫn: Chọn Region miền Nam > Chọn menu bên góc trái > Chọn Volume > Danh sách Volume
-  Mô tả chức năng
1. Bước 1: chọn Region miền Nam > Chọn menu bên góc trái > Chọn Volume > Danh sách Volume

2. Bước 2: tại màn hình danh sách Volume > Chọn tên Volume cần chỉnh sửa > chọn chọn nút 'sửa'
3. Bước 3: Thay đổi tên Volume
4. Bước 4: Chọn nút 'Sửa volume'

## 2.3 Gắn/ gỡ volume với máy ảo

## 2.3.1 Gỡ volume với máy ảo

a. Trên Region miền Bắc

Để thực hiện gỡ volume trên region miền Bắc, khách hàng thực hiện như sau:

-  Đường dẫn: Chọn Region miền Bắc > Chọn menu bên góc trái > Chọn Volume > Danh sách Volume
-  Mô tả chức năng
1. Bước 1: chọn Region miền Bắc > Chọn menu bên góc trái > Chọn Volume > Chọn Danh sách Volume
2. Bước 2: Tại màn hình Danh sách Volume > Chọn tên Volume muốn thực hiện gỡ với máy ảo > chọn nút 'Gỡ'

3. Bước 3: hiện thông tin volume, chọn nút 'gỡ Volume'

b. Trên Region miền Nam

Để thực hiện gỡ volume trên region miền Nam, khách hàng thực hiện như sau:

-  Đường dẫn: Chọn Region miền Nam > Chọn menu bên góc trái > Chọn Volume > Danh sách Volume
-  Mô tả chức năng
1. Bước 1: chọn Region miền Nam > Chọn menu bên góc trái > Chọn Volume > Chọn Danh sách Volume

2. Bước 2: Tại màn hình Danh sách Volume > Chọn tên Volume muốn thực hiện gỡ máy ảo > chọn nút 'Gỡ'

3. Bước 3: hiện thông tin volume, chọn nút 'Gỡ Volume'

## 2.3.2 Gắn volume với máy ảo

a. Trên Region miền Bắc

Để thực hiện việc gắn cho máy ảo, khách hàng thực hiện như sau:

-  Đường dẫn: Chọn Region miền Bắc > Chọn menu bên góc trái > Chọn Volume > Danh sách Volume

-  Mô tả chức năng
1. Bước 1: Chọn Region miền Bắc > Chọn menu bên góc trái > Chọn Volume > Danh sách Volume
2. Bước 2: Tại  màn  hình  Danh  sách  Volume,  chọn  tên  volume muốn gắn cho máy ảo > Chọn nút 'Gán cho'

3. Bước 3: Chọn Danh sách máy ảo > Chọn nút 'Gán Volume'

b. Trên Region miền Nam

Để thực hiện việc gắn cho máy ảo, khách hàng thực hiện như sau:

-  Đường dẫn: Chọn Region miền Nam> Chọn menu bên góc trái > Chọn Volume > Danh sách Volume
-  Mô tả chức năng
1. Bước 1: Chọn Region miền Nam > Chọn menu bên góc trái > Chọn Volume > Danh sách Volume

2. Bước 2: Tại  màn  hình  Danh  sách  Volume,  chọn  tên  volume muốn gắn cho máy ảo > Chọn nút 'Gán cho'
3. Bước 3: Chọn Danh sách máy ảo > Chọn nút 'Gán Volume'

## 2.4 Xóa volume

a. Trên Region miền Bắc

Để thực hiện xóa volume, khách hàng thực hiện như sau:

- Đường dẫn: Chọn Region miền Bắc > Chọn menu bên góc trái > Chọn Volume > Danh sách Volume

-  Mô tả chức năng
1. Bước 1: chọn Region miền Bắc > Chọn menu bên góc trái > Chọn volume > Danh sách volume
2. Bước 2: Tại màn hình Danh sách volume, Chọn nút 'Xóa'

+ Bước 3: Chọn nút 'Đồng ý' để xóa volume

b. Trên Region miền Nam

Để thực hiện xóa volume, khách hàng thực hiện như sau:

-  Đường dẫn: Chọn Region miền Nam> Chọn menu bên góc trái > Chọn Volume > Danh sách Volume
-  Mô tả chức năng
1. Bước 1: chọn Region miền Nam > Chọn menu bên góc trái > Chọn volume > Danh sách volume

2. Bước 2: Tại màn hình Danh sách volume , chọn nút 'Xóa'

+ Bước 3: Chọn nút 'Đồng ý'

Nếu volume chưa được gỡ với máy ảo sẽ không thực hiện được và hiện yêu cầu gỡ trước khi xóa, khách hàng thực hiện gỡ volume

Thực hiện gỡ như các bước ở 2.3.1 rồi thao tác xóa volume

## 3. Vận hành dịch vụ Cloud Storage

## 3.1 Tạo backup bucket

a. Trên Region miền Bắc

Để thực hiện việc tạo backup bucket, khách hàng thực hiện như sau:

-  Đường dẫn: Chọn Region miền Bắc > Chọn menu bên góc trái > Chọn Backup bucket > Chọn Quản lý Backup bucket
-  Mô tả chức năng
1. Bước 1: Chọn Region miền Bắc > Chọn menu góc trái > Chọn Backup Bucket > Chọn Quản lý Backup Bucket

2. Bước 2: Tại màn hình Quản lý Backup Bucket, chọn Thêm

Backup Bucket

3. Bước 3: Nhập thông tin tên backup bucket, di chuyển thanh trượt đến vị trí tháng sử dụng, dung lượng, Giới hạn thư mục, File trong container mong muốn
4. Bước 4: Sau khi thực hiện thao táo xong, chọn nút 'Tiến hành thanh toán'
5. Bước 5: Chọn nút 'Đồng ý' để thực hiện việc tạo Backup bucket

b. Trên Region miền Nam

Để thực hiện tạo Backup bucket, khách hàng thực hiện như sau:

-  Đường dẫn: Chọn Region miền Nam > Chọn menu bên góc trái > Chọn Backup Bucket > Quản lý Backup bucket
-  Mô tả chức năng
1. Bước 1: Chọn Region miền Nam > Chọn menu góc trái > Chọn Backup Bucket > Chọn Quản lý Backup Bucket
2. Bước 2: Tại màn hình Quản lý Backup Bucket, chọn Thêm Backup Bucket

3. Bước 3: Nhập thông tin tên backup bucket, di chuyển thanh trượt đến vị trí tháng sử dụng, dung lượng, Giới hạn thư mục, File trong container mong muốn
4. Bước 4: Sau khi thực hiện thao táo xong, chọn nút 'Tiến hành thanh toán'
5. Bước 5: Chọn nút 'Đồng ý' để thực hiện việc tạo Backup bucket

## 3.2 Sửa thông tin backup bucket

a. Trên Region miền Bắc

Để thực hiện sửa thông tin backup bucket, khách hàng thực hiện như sau:

-  Đường dẫn: Chọn Region miền Bắc > Chọn menu bên góc trái > Chọn Backup Bucket > Quản lý Backup bucket
-  Mô tả chức năng
1. Bước 1: Chọn Region miền Bắc > Chọn menu bên trái > Chọn Backup bucket > Chọn Quản lý Backup Bucket
2. Bước 2: Tại màn hình Quản lý Backup bucket , chọn tên Backup bucket muốn chỉnh sửa > chọn nút 'Sửa'

3. Bước 3: Cho phép đưa các email có quyền truy cập vào các đối tượng của bạn trong vùng chứa, chọn nút 'Lưu thông tin'

b. Trên Region miền Nam

Để thực hiện thông tin backup bucket, khách hàng thực hiện như sau:

-  Đường dẫn: Chọn Region miền Nam > Chọn menu bên góc trái > Chọn Backup Bucket > Quản lý Backup bucket
-  Mô tả chức năng

1. Bước 1: Chọn Region miền Nam > Chọn menu bên góc trái > Chọn Backup bucket > Chọn Quan lý Backup bucket
2. Bước 2: Tại màn hình Quản lý Backup bucket, chọn tên Backup bucket muốn chỉnh sửa > Chọn nút 'Sửa'

3. Bước 3: Cho phép đưa các email có quyền truy cập vào các đối tượng của bạn trong vùng chứa, chọn nút 'Lưu thông tin'

## 3.3 Xóa Backup bucket

a. Trên Region miền Bắc

Để thực hiện xóa Backup Bucket, khách hàng thực hiện như sau:

-  Đường dẫn: Chọn Region miền Bắc > Thanh menu bên góc trái > Chọn Backup Bucket > Chọn Quản lý Backup Bucket
-  Mô tả chức năng

1. Bước 1: Chọn Region miền Bắc > Thanh menu bên góc trái > Chọn Backup Bucket > Chọn Quản lý Backup Bucket

2. Bước 2: Tại màn hình Quản lý Backup Bucket, chọn tên Backup Bucket muốn xóa > Chọn nút 'Xóa'

3. Bước 3: Xác nhận xóa Backup Bucket > Chọn nút 'Đồng ý'

b. Trên Region miền Nam

Để thực hiện xóa Backup Bucket, khách hàng thực hiện như sau:

-  Đường dẫn: Chọn Region miền Nam > Thanh menu bên góc trái > Chọn Backup Bucket > Chọn Quản lý Backup Bucket
-  Mô tả chức năng
1. Bước 1: Chọn Region miền Nam > Thanh menu bên góc trái > Chọn Backup Bucket > Chọn Quản lý Backup Bucket

2. Bước 2: Tại màn hình Quản lý Backup Bucket, chọn tên Backup Bucket muốn xóa > Chọn nút 'Xóa'

## 3.4 Xác thực, cấp phép đọc ghi back bucket

a. Trên Region miền Bắc

Để thực hiện xác thực và cấp phép đọc ghi backup bucket, Khách hàng thực hiện như sau:

-  Đường dẫn: Chọn Region miền Bắc > Thanh menu bên góc trái > Chọn Backup Bucket > Chọn Quản lý Backup Bucket

-  Mô tả chức năng
1. Bước 1: Chọn Region miền Bắc > Chọn thanh menu bên góc trái > Chọn Backup Bucket > Chọn Quản lý Backup Bucket
2. Bước 2: Tại màn hình Quản lý Backup Bucket > Chọn nút 'Sửa'

3. Bước 3: Cập nhật thông tin chọn nút tích để cho phép đọc ghi và chỉ có người được gắn email là được phép truy cập và đọc ghi backup bucket
4. Bước 4: Chọn nút 'Lưu thông tin'

b. Trên Region miền Nam

Để thực hiện xác thực và cấp phép đọc ghi backup bucket, Khách hàng thực hiện như sau:

-  Đường dẫn: Chọn Region miền Nam > Thanh menu bên góc trái > Chọn Backup Bucket > Chọn Quản lý Backup Bucket
-  Mô tả chức năng

1. Bước 1: Chọn Region miền Nam > Chọn thanh menu bên góc trái > Chọn Backup Bucket > Chọn Quản lý Backup Bucket

2. Bước 2: Tại màn hình Quản lý Backup Bucket > Chọn nút 'Sửa'

3. Bước 3: Cập nhật thông tin chọn nút ở ô vuông để cho phép đọc ghi và chỉ có người được gắn email là được phép truy cập và đọc ghi backup bucket
4. Bước 4: Chọn nút 'Lưu thông tin'

## 4. Quản lý thanh toán

## 4.4 Quản lý lịch nạp tiền

Để thực hiện kiểm tra lịch sử nạp tiền, khách hàng thực hiện như sau:

-  Đường dẫn: Thanh menu bên góc trái > Chọn Thanh toán > Chọn lịch sử nạp tiền
-  Mô tả chức năng

1. Bước 1: Thanh menu bên góc trái > Chọn Thanh toán > Chọn lịch sử nạp tiền

+ Bước 2: Tại màn hình hiển thị danh sách lịch sử nạp tiền thành công

## 4.5 Nạp tiền vào tài khoản khách hàng

Để thực hiện nạp tiền cho khách hàng, thực hiện như sau:

-  Đường dẫn: Thanh menu bên góc trái > Chọn Máy ảo > Chọn Tạo máy ảo cho khách hàng
-  Mô tả chức năng

1. Bước 1: Thanh menu bên góc trái > Chọn máy ảo > Chọn Tạo máy ảo cho khách hàng
2. Bước 2: Tại màn hình Tìm kiếm khách hàng > Nhập email khách hàng > chọn nút 'Kiểm tra'

3. Bước 3: Tại màn hình thông tin khách hàng > Chọn nút chọn 'Nạp tiền'
4. Bước 4: Nhập số tiền thanh toán, chọn ngân hàng thanh toán > chọn nút 'Thanh Toán'

5. Bước 5: Nhập thông tin thanh toán ngân hàng, chọn nút 'Tiếp tục'
6. Bước 6: Sau khi thanh toán thành công, thông báo thanh toán thành công sẽ được gửi về email