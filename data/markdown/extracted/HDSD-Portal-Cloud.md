<!-- image -->

## TÀI LIỆU HƯỚNG DẪN SỬ DỤNG

Tên dự án phần mềm:

Mã hiệu dự án:

PORTAL\_MOBIFONE

Mã hiệu tài liệu:

PORTAL\_User\_Guide

Phiên bản:

1.0

<!-- image -->

## MỤC LỤC

| I. TỔNG QUAN HỆ THỐNG....................................................................................................3            | I. TỔNG QUAN HỆ THỐNG....................................................................................................3            | I. TỔNG QUAN HỆ THỐNG....................................................................................................3   |
|---------------------------------------------------------------------------------------------------------------------------------------|---------------------------------------------------------------------------------------------------------------------------------------|------------------------------------------------------------------------------------------------------------------------------|
| 1.                                                                                                                                    | 1.                                                                                                                                    | đích và ý nghĩa của Tài liệu......................................................................................3          |
| 2. Phạm vi áp                                                                                                                         | 2. Phạm vi áp                                                                                                                         | dụng ..............................................................................................................3         |
| 3. Các thuật ngữ và viết tắt...................................................................................................4      | 3. Các thuật ngữ và viết tắt...................................................................................................4      |                                                                                                                              |
| 4. Cấu trúc tài liệu................................................................................................................4 | 4. Cấu trúc tài liệu................................................................................................................4 |                                                                                                                              |
| II. GIỚI THIỆU CÁC CHỨC NĂNG......................................................................................4                   | II. GIỚI THIỆU CÁC CHỨC NĂNG......................................................................................4                   |                                                                                                                              |
| 1. Các chức năng của hệ thống phân quyền cho người dùng.................................................4                             | 1. Các chức năng của hệ thống phân quyền cho người dùng.................................................4                             |                                                                                                                              |
| 2. Đối tượng sử dụng ...........................................................................................................9     | 2. Đối tượng sử dụng ...........................................................................................................9     |                                                                                                                              |
| III. HƯỚNG DẪN SỬ DỤNG CÁC CHỨC NĂNG ...............................................................10                                | III. HƯỚNG DẪN SỬ DỤNG CÁC CHỨC NĂNG ...............................................................10                                |                                                                                                                              |
| 1.                                                                                                                                    | Vận hành dịch vụ máy ảo...............................................................................................10              | Vận hành dịch vụ máy ảo...............................................................................................10     |
| 1.1                                                                                                                                   | 1.1                                                                                                                                   | nhập thông tin tài khoản ....................................................................................10              |
| 1.2                                                                                                                                   | 1.2                                                                                                                                   | máy ảo .................................................................................................................12   |
| 1.3                                                                                                                                   | 1.3                                                                                                                                   | hành dịch vụ máy ảo ...........................................................................................23            |
| 1.4                                                                                                                                   | 1.4                                                                                                                                   | cấp máy ảo ........................................................................................................56        |
| 1.5 Giám sát hiệu                                                                                                                     | 1.5 Giám sát hiệu                                                                                                                     | năng máy ảo .........................................................................................60                      |
| 2. Vận hành                                                                                                                           | 2. Vận hành                                                                                                                           | dịch vụ lưu trữ (Volume)................................................................................64                   |
| 2.1 Đăng nhập                                                                                                                         | 2.1 Đăng nhập                                                                                                                         | thông tin tài khoản ....................................................................................64                   |
| 2.2 Chỉnh sửa thông tin Volume                                                                                                        | 2.2 Chỉnh sửa thông tin Volume                                                                                                        | .......................................................................................69                                    |
| 2.3 Gắn/                                                                                                                              | 2.3 Gắn/                                                                                                                              | gỡ volume với máy ảo ........................................................................................71              |
| 2.4 Xóa volume ................................................................................................................77     | 2.4 Xóa volume ................................................................................................................77     |                                                                                                                              |
| 3. Vận hành dịch vụ                                                                                                                   | 3. Vận hành dịch vụ                                                                                                                   | Cloud Storage....................................................................................81                          |
| 3.1 Tạo backup bucket                                                                                                                 | 3.1 Tạo backup bucket                                                                                                                 | .....................................................................................................81                      |
| 3.2 Sửa thông tin backup bucket .......................................................................................85             | 3.2 Sửa thông tin backup bucket .......................................................................................85             |                                                                                                                              |
| 3.3                                                                                                                                   | 3.3                                                                                                                                   | Backup bucket ....................................................................................................89         |
| 3.4                                                                                                                                   | 3.4                                                                                                                                   | thực, cấp phép đọc ghi back bucket .....................................................................92                   |
| 4. Quản                                                                                                                               | 4. Quản                                                                                                                               | thanh toán.........................................................................................................96        |
| 4.4                                                                                                                                   | 4.4                                                                                                                                   | lý lịch nạp tiền ..................................................................................................96        |
| 4.5                                                                                                                                   | Nạp tiền vào tài khoản khách hàng .............................................................................97                     | Nạp tiền vào tài khoản khách hàng .............................................................................97            |

<!-- image -->

## I. TỔNG QUAN HỆ THỐNG

## 1. Mục đích và ý nghĩa của Tài liệu

Tài liệu được xây dựng nhằm mục đích giúp người dùng hiểu và sử dụng sản phẩm Portal Cloud một cách dễ dàng và hiệu quả.

## 2. Phạm vi áp dụng

Tài liệu này được áp dụng cho Hệ thống vận hành dịch vụ và quản lý thanh toán với các tính năng chính:

- + Quản lý tài khoản/ Khách hàng đăng nhập tài khoản online
- + Vận hành dịch vụ máy ảo/ Tạo máy ảo
- + Vận hành dịch vụ máy ảo/ Vận hành dịch vụ máy ảo
- + Vận hành dịch vụ máy ảo/ Nâng cấp cấu hình máy ảo
- + Giám sát hiệu năng máy ảo/ Đăng ký nhận thông tin hiệu năng máy ảo
- + Vận hành dịch vụ lưu trữ (Volume)/ Tạo volume mới
- + Vận hành dịch vụ lưu trữ(Volume)/ Chỉnh sửa thông tin volume
- + Vận hành dịch vụ lưu trữ (Volume)/ Gắn/gỡ volume với máy ảo
- + Vận hành dịch vụ lưu trữ (Volume)/ Xóa volume
- + Vận hành dịch vụ cloud storage/ Tạo backup bucket
- + Vận hành dịch vụ cloud storage/ Sửa thông tin backup bucket
- + Vận hành dịch vụ cloud storage/ Xác thực, cấp phép đọc ghi backup bucket
- + Quản lý thanh toán/ Quản lý lịch sử nạp tiền
- + Quản lý thanh toán/ Nạp tiền vào tài khoản khách hàng

<!-- image -->

## 3. Các thuật ngữ và viết tắt

| Thuật ngữ   | Giải thích thuật ngữ                                                                                                                                                                                                                                                                                                                                  |
|-------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| TH          | Trường hợp                                                                                                                                                                                                                                                                                                                                            |
| Region      | Miền (Miền Bắc, Miền Nam). Hệ thống Portal Cloud dùng để mua bán các dịch vụ Cloud bao gồm tạo máy ảo, volume, backup bucket... và các dịch vụ Cloud này có hạ tầng ở 2 miền Bắc và Nam. Khi truy cập trang Web để sử dụng dịch vụ, khách hàng có thể chọn sử dụng dịch vụ Cloud ở hạ tầng miền Bắc hoặc Nam tùy theo Region được lựa chọn tương ứng. |

## 4. Cấu trúc tài liệu

Tài liệu này gồm 3 phần, được bố trí như sau:

Phần 1: Tổng quan

Giới thiệu về mục đích, cấu trúc, các thuật ngữ viết tắt trong tài liệu

Phần 2: Giới thiệu các chức năng

Các chức năng của hệ thống được phân quyền cho người dùng sử dụng Đối tượng sử dụng hệ thống

Phần 3: Hướng dẫn sử dụng các chức năng được nêu ở mục 2

## II. GIỚI THIỆU CÁC CHỨC NĂNG

## 1. Các chức năng của hệ thống phân quyền cho người dùng

|   STT | Tính năng                          | Yêu cầu sau sửa chữa                                                                                                                                                                                                                                   |
|-------|------------------------------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
|     1 | Vận hành dịch vụ máy ảo/Tạo máy ảo | - Khôi phục lại chức năng đang bị lỗi đáp ứng tối thiểu như thiết kế chức năng của hệ thống: cho phép khách hàng mới chủ động khởi tạo máy ảo một cách dễ dàng, hệ thống thiết kế dưới dạng thực hiện từng bước giúp đơn giản hóa quá trình thiết lập. |

<!-- image -->

| STT   | Tính năng                                       | Yêu cầu sau sửa chữa                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          |
|-------|-------------------------------------------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
|       |                                                 | - Giao diện chọn Region/Zone khi tạo máy ảo. - Tạo được máy ảo trên tối thiểu 02 Cluster Cloud khác cài đặt phần mềm Open Stack phiên bản Train thuộc hệ thuộc Public Cloud của MobiFone (02 cluster trang bị năm 2021) tương ứng theo lựa chọn Region/Zone của khách hàng. theo các bước: • Chọn loại máy ảo, nhập tên máy ảo • Tự động đề xuất khu vực dựa trên vị trí của khách hàng • Chọn gói cấu hình máy ảo • Lựa chọn sử dụng IP public hay không • Chọn dung lượng volume gốc • Chọn hệ điều hành • Chọn keypair • Nhập public key sẵn có • Review thông tin • Tự động thanh toán • Sinh máy ảo theo các thông tin được nhập - Cho phép khi tạo máy ảo sẽ lựa chọn được nhiều hệ điều hành phiên bản khác nhau mà theo nhu cầu người dùng muốn cài đặt. - Cho phép khi thao tác tạo máy ảo sử dụng các thanh trượt/kéo thả để thuận tiện cho người dùng thay đổi các yêu cầu về số CPU/RAM/Dung lượng ổ cứng. Có hiển thị bảng giá khi lựa chọn cấu hình. - Các thao tác người dùng thực hiện bằng giao diện đồ họa. |
| 2     | Vận hành dịch vụ máy ảo/Vận hành dịch vụ máy ảo | - Khôi phục lại chức năng đang bị lỗi đáp ứng tối thiểu như thiết kế chức năng của hệ thống - Thực hiện thành công các thao tác đối với máy ảo trên tối thiểu 02 Cluster Cloud khác cài đặt phần mềm Open Stack phiên bản Train thuộc hệ thuộc Public Cloud của MobiFone (02 cluster trang bị năm 2021) tương ứng theo lựa chọn Region/Zone của khách hàng, gồm tối thiểu các thao tác sau: + Bật máy ảo + Tắt máy ảo + Khởi động lại máy ảo + Kết nối console vào giao diện máy ảo + Xem performance máy ảo + Điều chỉnh gói cấu hình + Thay đổi tên máy ảo + Gắn, gỡ volume + Thay đổi security group                                                                                                                                                                                                                                                                                                                                                                                                                       |

<!-- image -->

|   STT | Tính năng                                                         | Yêu cầu sau sửa chữa                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                         |
|-------|-------------------------------------------------------------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
|     3 | Vận hành dịch vụ máy ảo/Nâng cấp cấu hình máy ảo                  | - Cho phép khi thao tác thay đổi cấu hinh máy ảo sử dụng các thanh trượt/kéo thả để thuận tiện cho người dùng thay đổi các yêu cầu về số CPU/RAM/Dung lượng ổ cứng. Có hiển thị bảng giá khi lựa chọn cấu hình thay đổi. - Các thao tác người dùng thực hiện bằng giao diện đồ họa. - Tác động vào hạ tầng Cloud bằng các hàm API. - Khôi phục lại chức năng đang bị lỗi đáp ứng tối thiểu như thiết kế chức năng của hệ thống: Chức năng cho phép khách hàng thay đổi (nâng lên) gói cấu hình máy ảo mới, đồng thời giữ nguyên máy ảo hiện hành và được áp dụng gói cấu hình mới. - Thực hiện thành công các thao tác nâng cấp cấu hình máy ảo trên tối thiểu 02 Cluster Cloud khác cài đặt phần mềm Open Stack phiên bản Train thuộc hệ thuộc Public Cloud của MobiFone (02 cluster trang bị năm 2021) tương ứng theo lựa chọn Region/Zone của khách hàng, gồm tối thiểu các thao tác sau: |
|     4 | Giám sát hiệu năng máy ảo/Đăng ký nhận thông tin hiệu năng máy ảo | - Thực hiện thành công các thao tác quản lý Đăng ký nhận thông tin máy ảo trên tối thiểu 02 Cluster Cloud khác cài đặt phần mềm Open Stack phiên bản Train thuộc hệ thuộc Public Cloud của MobiFone (02 cluster trang bị năm 2021) tương ứng theo lựa chọn Region/Zone của khách hàng, gồm tối thiểu các thao tác sau: + Đăng ký nhận thông tin hiệu năng máy ảo: + Chọn nhận thông tin hiệu năng máy ảo + Nhập thông số ngưỡng đạt cảnh báo + Đăng ký thành công (không tính phí) - Các thao tác người dùng thực hiện bằng giao diện đồ họa. - Tác động vào hạ tầng Cloud bằng các hàm API. - Có giao diện đăng ký dịch vụ Managed Service - Có tùy chọn dịch vụ: cảnh báo qua email/SMS/cảnh báo qua điện thoại - Tương tác với người dùng qua giao diện đồ họa - Tương tác với các hệ thống Cloud/Giám sát qua API.                                                                       |
|     5 | Vận hành dịch vụ lưu trữ (Volume)/Tạo volume mới                  | - Thực hiện thành công các thao tác Tạo volume mới trên tối thiểu 02 Cluster Cloud khác cài đặt phần mềm Open Stack phiên bản Train thuộc hệ thuộc Public Cloud của                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          |

<!-- image -->

| STT   | Tính năng                                                    | Yêu cầu sau sửa chữa                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      |
|-------|--------------------------------------------------------------|-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
|       |                                                              | MobiFone (02 cluster trang bị năm 2021) tương ứng theo lựa chọn Region/Zone của khách hàng, gồm tối thiểu các thao tác sau: +Nhập thông tin volume +Tự động đề xuất khu vực dựa trên vị trí của khách hàng +Tự động chọn ngày bắt đầu, ngày kết thúc dự kiến +Tự động hiển thị giá theo dung lượng volume +Tự động thanh toán - Các thao tác người dùng thực hiện bằng giao diện đồ họa. - Tác động vào hạ tầng Cloud bằng các hàm API.                                                                                                                   |
| 6     | Vận hành dịch vụ lưu trữ (Volume)/Chỉnh sửa thông tin volume | - Thực hiện thành công các thao tác Chỉnh sửa thông tin Volume trên tối thiểu 02 Cluster Cloud khác cài đặt phần mềm Open Stack phiên bản Train thuộc hệ thuộc Public Cloud của MobiFone (02 cluster trang bị năm 2021) tương ứng theo lựa chọn Region/Zone của khách hàng, gồm tối thiểu các thao tác sau: • Nhập thông tin chỉnh sửa volume • Chỉnh sửa dung lượng volume • Chỉnh sửa thời gian sử dụng volume • Tự động cập nhật giá • Tự động cập nhật ngày hết hạn • Tiến hành thanh toán - Các thao tác người dùng thực hiện bằng giao diện đồ họa. |
| 7     | Vận hành dịch vụ lưu trữ (Volume)/Gắn/gỡ volume với máy ảo   | - Tác động vào hạ tầng Cloud bằng các hàm API. - Thực hiện thành công các thao tác Gắn/gỡ volume với máy ảo trên tối thiểu 02 Cluster Cloud khác cài đặt phần mềm Open Stack phiên bản Train thuộc hệ thuộc Public Cloud của MobiFone (02 cluster trang bị năm 2021) tương ứng theo lựa chọn Region/Zone của khách hàng, gồm tối thiểu các thao tác sau: + Lựa chọn máy ảo + Gắn/gõ volume với máy ảo - Các thao tác người dùng thực hiện bằng giao diện đồ họa. - Tác động vào hạ tầng Cloud bằng các hàm API.                                           |
| 8     | Vận hành dịch vụ lưu trữ (Volume)/Xoá volume                 | - Thực hiện thành công các thao tác Xóa volume với máy ảo trên tối thiểu 02 Cluster Cloud khác cài đặt phần mềm Open Stack phiên bản Train thuộc hệ thuộc Public Cloud của MobiFone (02 cluster trang bị năm 2021) tương ứng theo lựa chọn Region/Zone của khách hàng, gồm tối thiểu các thao tác sau: • Kiểm tra trạng thái volume trước khi xoá • Xoá volume                                                                                                                                                                                            |

<!-- image -->

| STT   | Tính năng                                                             | Yêu cầu sau sửa chữa                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     |
|-------|-----------------------------------------------------------------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
|       |                                                                       | - Các thao tác người dùng thực hiện bằng giao diện đồ họa. - Tác động vào hạ tầng Cloud bằng các hàm API.                                                                                                                                                                                                                                                                                                                                                                                                |
| 9     | Vận hành dịch vụ cloud storage/Tạo backup bucket                      | Khôi phục lại chức năng đang bị lỗi đáp ứng tối thiểu như thiết kế chức năng của hệ thống: Chức năng cho phép khách hàng tạo mới backup bucket. Giao diện tạo Bucket (Container) với các thông tin: Tên, Dung lượng, Giới hạn thư mục/file trong Container, set tickbox Cho phép đọc với danh sách User có thể đọc trong Listbox. Các thao tác thực hiện: + Nhập thông tin backup bucket + Tự động cập nhật giá + Tự động cập nhật ngày hết hạn + Tạo API kết nối vào backup bucket + Tự động thanh toán |
| 10    | Vận hành dịch vụ cloud storage/Sửa thông tin backup bucket            | Khôi phục lại chức năng đang bị lỗi đáp ứng tối thiểu như thiết kế chức năng của hệ thống: Chức năng cho phép khách hàng chỉnh sửa thông tin backup bucket đã có.                                                                                                                                                                                                                                                                                                                                        |
| 11    | Vận hành dịch vụ cloud storage/Hiển thị danh sách backup bucket       | Khôi phục lại chức năng đang bị lỗi đáp ứng tối thiểu như thiết kế chức năng của hệ thống: Cho phép khách hàng tìm kiếm, xem và quản lý danh sách các backup bucket đã tạo trên hệ thống. Hiển thị các bucket theo bảng với các cột: Tên, Tổng số Object trong Container, Dung lượng, các Action có thể thao tác gồm Thêm Container, tải file lên Bucket, Sửa, Xóa Bucket, tìm kiếm theo tên bucket                                                                                                      |
| 12    | Vận hành dịch vụ cloud storage/Xoá backup bucket                      | Khôi phục lại chức năng đang bị lỗi đáp ứng tối thiểu như thiết kế chức năng của hệ thống: Chức năng cho phép khách hàng thực hiện xóa backup bucket trên danh sách. Các thao tác thực hiện: + Xoá backup bucket + Thông báo yêu cầu xác nhận                                                                                                                                                                                                                                                            |
| 13    | Vận hành dịch vụ cloud storage/Xác thực, cấp phép đọc ghi back bucket | Khôi phục lại chức năng đang bị lỗi đáp ứng tối thiểu như thiết kế chức năng của hệ thống: Chức năng cho phép khách hàng cấp quyền đọc ghi backup bucket cho tài khoản người dùng khác. Các thao tác bao gồm: + Xác thực thông tin kết nối + Xác nhận quyền đọc/ghi bucket                                                                                                                                                                                                                               |
| 14    | Quản lý thanh toán/Quản lý lịch sử nạp tiền                           | Khôi phục lại chức năng đang bị lỗi đáp ứng tối thiểu như thiết kế chức năng của hệ thống: Hệ thống cho phép khách hàng xem lịch sử các lần nạp tiền (nạp điểm) vào tài khoản của khách hàng.                                                                                                                                                                                                                                                                                                            |

<!-- image -->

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

<!-- image -->

- 6 Kế toán

Xuất báo cáo doanh thu từ các dịch vụ đã bán cho khách hàng.

## III. HƯỚNG DẪN SỬ DỤNG CÁC CHỨC NĂNG

## 1. Vận hành dịch vụ máy ảo

## 1.1 Đăng nhập thông tin tài khoản

-  Đường dẫn: Truy cập trang chủ Portal Cloud &gt; Đăng nhập
-  Mô tả chức năng
- -Sau khi khách hàng đã đăng ký tài khoản thành công, khách hàng thực hiện đăng nhập tài khoản của mình đã đăng ký vào hệ thống
- -TH: Đối với Khách hàng không chọn xác thực bằng email hay sms.
- + Bước 1: Tại màn hình trang chủ portal Khách hàng chọn Đăng nhập
- + Bước 2: Tại màn hình đăng nhập , khách hàng thực hiện nhập địa chỉ email và mật khẩu đăng ký.
- + Bước 3: Chọn nút 'Đăng nhập'

Hình 1 Màn hình chính

<!-- image -->

<!-- image -->

## - Portal Cloud

Hình 2 Màn hình đăng nhập

<!-- image -->

- -TH2: Đối với khách hàng có đăng ký xác thực tài khoản bằng email hoặc sms.
- + Bước 1: Sau khi đăng nhập thông tin user và password, chọn nút đăng nhập &gt; hệ thống sẽ gửi mã xác nhận qua email/ sms
- Tại màn hình gửi mã xác nhận chọn phương thức xác thực &gt; chọn nút 'Đồng ý'
- + Bước 2: Nhập mã xác thực

Hình 3 Gửi mã xác thực

<!-- image -->

<!-- image -->

- + Bước 3: Sau khi nhập mã xác thực xong chọn Submit

Hình 4 Nhập mã xác nhận và gửi đi

<!-- image -->

## 1.2 Tạo máy ảo

## a. Tạo máy ảo trên region miền Bắc

-  Đường dẫn: Chọn Region miền Bắc &gt; Máy ảo &gt; Danh sách máy ảo &gt; Thêm mới máy ảo
-  Mô tả chức năng
- + Bước 1: Chọn region miền Bắc:
- + Bước 2: Menu &gt; Máy ảo &gt; Danh sách máy ảo

Hình 5 Đường dẫn

<!-- image -->

<!-- image -->

- + Bước 3: Tại màn hình Danh sách máy ảo &gt; Thực hiện chọn nút 'Thêm mới máy ảo'
- + Bước 4: Tại màn hình tạo máy ảo:
- -Chọn máy ảo:

Hình 6 Tạo máy ảo

<!-- image -->

## Boot từ Volume

Hình 7 Chọn loại máy ảo

<!-- image -->

- -Nhập thông tin máy ảo:

Lưu ý: Tại phần đăng nhập thông tin máy ảo nhập tên máy máy ảo có thể tích chọn địa chỉ IP là có hoặc không.

<!-- image -->

## - Portal Cloud

Hình 8 Nhập thông tin máy ảo

<!-- image -->

- -Chọn cấu hình

Hình 9 Cấu hình

<!-- image -->

<!-- image -->

- -Chọn cấu hình Volume
- -Chọn hệ điều hành:

Hình 10 Volume

<!-- image -->

Lưu ý: hệ điều hành có 2 loại là Window và Linux

- + TH1: Nếu chọn Windows

Hình 11 Hệ điều hành windows

<!-- image -->

<!-- image -->

- + TH2:  Nếu chọn Linux: thì sẽ có thêm Keypair
- -Chọn Keypair: cho phép người dùng SHH vào máy chủ linux

Hình 12 Hệ điều hành linux

<!-- image -->

Hình 13 Keypair

<!-- image -->

<!-- image -->

- -Hoàn thành: tại phần hoàn thành: Khách hàng có thể chọn thời gian sử dụng là 1; 6; 12 hoặc 24 tháng và khách hàng có thể nhập mã ưu đãi sử dụng.

Hình 14 Hoàn thành

<!-- image -->

Lưu ý: nếu khách hàng chưa nạp tiền vào tài khoản thì khách hàng phải thực hiện nạp tiền vào khoản trước khi mua máy ảo.

Nếu khách hàng chưa nạp tiền / số dư không đủ thì hệ thống sẽ có cảnh báo yêu cầu nạp tiền

## b. Chức năng tạo máy ảo trên region miền Nam

-  Đường dẫn: Chọn region miền Nam &gt; Menu &gt; Máy ảo &gt; Danh sách máy ảo.
-  Mô tả chức năng

<!-- image -->

- + Bước 1: Chọn region Miền Nam
- + Bước 2: Menu &gt; Máy ảo &gt; Danh sách máy ảo
- + Bước 3: Tại màn hình Danh sách máy ảo chọn chọn 'thêm mới máy ảo'

Hình 15 Đường dẫn

<!-- image -->

<!-- image -->

<!-- image -->

- + Bước 4: Tại màn hình tạo máy ảo:
- -Chọn loại máy ảo

## Boot từ Volume

Hình 17 Chọn loại máy ảo

<!-- image -->

- -Nhập thông tin máy ảo

Lưu ý: Tại phần thông tin máy ảo nhập tên máy ảo, có thể tích chọn địa chỉ IP là có hoặc không

Hình 18

<!-- image -->

Nhập thông tin máy ảo

<!-- image -->

- -Chọn cấu hình
- -Chọn cấu hình Volume
- -Chọn hệ điều hành

Hình 19 Chọn cấu hình

<!-- image -->

Hình 20 Thanh kéo vị trí dung lượng volume

<!-- image -->

Lưu ý: hệ điều hành có 2 loại là Window và Linux

<!-- image -->

## + TH1: Nếu chọn Window

Hình 21 Chọn hệ điều hành windows

<!-- image -->

## + TH2: Nếu chọn là Linux: thì sẽ có thêm phần tạo Keypair

Hình 22 Chọn hệ điều hành linux

<!-- image -->

<!-- image -->

- -Chọn cấu hình Keypair
- -Hoàn thành: tại phần hoàn thành: Khách hàng có thể chọn thời gian sử dụng là 1; 6; 12 hoặc 24 tháng và khách hàng có thể nhập mã ưu đãi sử dụng.

Hình 23 Keypair

<!-- image -->

Hình 24 Hoàn thành

<!-- image -->

Lưu ý: nếu khách hàng chưa nạp tiền vào tài khoản thì khách hàng phải thực hiện nạp tiền vào khoản trước khi mua máy ảo.

Nếu khách hàng chưa nạp tiền / số dư không đủ thì hệ thống sẽ có cảnh báo yêu cầu nạp tiền

<!-- image -->

## 1.3 Vận hành dịch vụ máy ảo

## 1.3.1 Tắt máy ảo

## a. Trên region miền Bắc

Để thực hiện tắt máy ảo, Khách hàng thực hiện như sau:

-  Đường dẫn: Chọn region miền Bắc &gt; Menu &gt; Máy ảo &gt; Danh sách máy ảo
-  Mô tả chức năng
- + Bước 1 : Chọn region miền Bắc &gt; Bên menu trái chọn máy ảo &gt; Chọn danh sách máy ảo:

Hình 25 Đường dẫn

<!-- image -->

<!-- image -->

- + Bước 2 : Tại phần danh sách máy ảo, chọn tên máy ảo tắt

Hình 26

<!-- image -->

Danh sách máy ảo

- + Bước 3: Tại màn hình chi tiết máy ảo &gt; Chọn tắt máy ảo

Hình 27 Chi tiết máy ảo

<!-- image -->

<!-- image -->

Sau khi chọn tắt máy ảo, hệ thống sẽ hiển thị popup xác nhận &gt; chọn vào 'có' để thực hiện tắt máy ảo.

<!-- image -->

Hình 28

Tắt máy ảo

Màn hình sau khi thực hiện tắt máy ảo, trạng thái của máy ảo sẽ chuyển sang trạng thái off.

Hình 29 Trạng thái chuyển thành OFF, tắt máy ảo thành công

<!-- image -->

## b. Trên region miền Nam

Để thực hiện tắt máy ảo trên region miền Nam, Khách hàng thực hiện như sau:

<!-- image -->

-  Đường dẫn: Chọn region miền Nam &gt; Menu &gt; Máy ảo &gt; Danh sách máy ảo
-  Mô tả chức năng
- + Bước 1: Chọn region miền Nam bên góc phải &gt; Bên menu trái chọn máy ảo &gt; Chọn danh sách máy ảo:
- + Bước 2: Tại phần danh sách máy ảo, chọn tên máy ảo cần tắt

Hình 30 Đường dẫn

<!-- image -->

Hình 31 Danh sách máy ảo

<!-- image -->

<!-- image -->

- + Bước 3: Tại màn hình chi tiết máy ảo &gt; Chọn tắt máy ảo

Hình 32 Chi tiết máy ảo

<!-- image -->

Sau khi chọn tắt máy ảo, hệ thống sẽ hiện thị popup xác nhận &gt; chọn vào 'có' để thực hiện tắt máy ảo.

Hình 33 Tiến hành tắt máy ảo

<!-- image -->

<!-- image -->

Màn hình sau khi thực hiện tắt máy ảo, trạng thái của máy ảo sẽ chuyển sang trạng thái off

Hình 34 Trạng thái chuyển thành OFF, tắt máy ảo thành công

<!-- image -->

## 1.3.2 Bật máy ảo

## a. Trên region miền Bắc

Để thực hiện bật máy ảo trên region miền Bắc, Khách hàng thực hiện như sau:

-  Đường dẫn: Chọn region miền Bắc &gt; Menu &gt; Máy ảo &gt; Danh sách máy ảo
-  Mô tả chức năng

<!-- image -->

- + Bước 1: Chọn region miền Bắc bên góc phải &gt; Bên menu trái chọn máy ảo &gt; Chọn danh sách máy ảo:
- + Bước 2: Tại phần danh sách máy ảo, chọn tên máy ảo cần bật

Hình 35 Đường dẫn

<!-- image -->

Hình 36 Chi tiết máy ảo

<!-- image -->

<!-- image -->

- + Bước 3: Tại màn hình chi tiết máy ảo &gt; Chọn bật máy ảo

Hình 37 Chi tiết máy ảo

<!-- image -->

Sau khi chọn bật máy ảo, hệ thống sẽ hiện thị popup xác nhận &gt; chọn vào 'có' để thực hiện tắt máy ảo.

Hình 38 Bật máy ảo

<!-- image -->

Màn hình sau khi thực hiện bật máy ảo, trạng thái của máy ảo sẽ chuyển sang trạng thái online

<!-- image -->

KHOI DAY TIeM NANG

## b. Trên region miền Nam

Để thực hiện bật máy ảo trên region miền Nam, Khách hàng thực hiện như sau:

-  Đường dẫn: Chọn region miền Nam &gt; Menu &gt; Máy ảo &gt; Danh sách máy ảo
-  Mô tả chức năng
- + Bước 1: Chọn region miền Nam bên góc phải &gt; Bên menu trái chọn máy ảo &gt; Chọn danh sách máy ảo:

<!-- image -->

Hình 39

Đường dẫn

+ Bước 2: Tại phần danh sách máy ảo, chọn tên máy ảo cần tắt

Hình 40 Danh sách máy ảo

<!-- image -->

+ Bước 3: Tại màn hình chi tiết máy ảo &gt; Chọn bật máy ảo

<!-- image -->

Hình 41

<!-- image -->

Chọn nút 'Bật máy ảo'

Sau khi chọn bật máy ảo, hệ thống sẽ hiện thị popup xác nhận &gt; chọn vào 'có' để thực hiện tắt máy ảo.

Hình 42 Bật máy ảo

<!-- image -->

<!-- image -->

Màn hình sau khi thực hiện bật máy ảo, trạng thái của máy ảo sẽ chuyển sang trạng thái online

Hình 43 Trạng thái hiển thị Online bật máy ảo thành công

<!-- image -->

## 1.3.3 Khởi động lại máy ảo

## a. Trên region miền Bắc

Để thực hiện khởi động lại máy ảo trên region miền Bắc, Khách hàng thực hiện như sau:

-  Đường dẫn: Chọn region miền Bắc &gt; Menu &gt; Máy ảo &gt; Danh sách máy ảo
-  Mô tả chức năng

<!-- image -->

- + Bước 1: Chọn region miền Bắc bên góc phải &gt; Bên menu trái chọn máy ảo &gt; Chọn danh sách máy ảo:
- + Bước 2: Tại phần danh sách máy ảo, chọn tên máy ảo cần khởi động lại

Hình 44 Chọn Region, tại mục máy ảo chọn Danh sách máy ảo

<!-- image -->

Hình 45 Chọn tên máy ảo cần khởi động lại

<!-- image -->

<!-- image -->

- + Bước 3: Tại màn hình chi tiết máy ảo &gt; Chọn khởi động lại máy ảo

Hình 46 Chi tiết máy ảo

<!-- image -->

Sau khi chọn khởi động lại máy ảo, hệ thống sẽ hiện thị popup xác nhận &gt; chọn vào 'có' để thực hiện khởi động lại máy ảo.

Hình 47 Chọn có để khởi động lại máy ảo

<!-- image -->

<!-- image -->

Màn hình sau khi thực hiện khởi động lại máy ảo

Hình 48 Màn hình sau khi khởi động lại máy ảo

<!-- image -->

## b. Trên region miền Nam

Để thực hiện khởi động lại máy ảo trên region miền Nam, Khách hàng thực hiện như sau:

-  Đường dẫn: Chọn region miền Nam &gt; Menu &gt; Máy ảo &gt; Danh sách máy ảo
-  Mô tả chức năng

<!-- image -->

- + Bước 1: Chọn region miền Nam bên góc phải &gt; Bên menu trái chọn máy ảo &gt; Chọn danh sách máy ảo:
- + Bước 2: Tại phần danh sách máy ảo, chọn tên máy ảo cần khởi động lại

Hình 49 Đường dẫn

<!-- image -->

Hình 50 Danh sách máy ảo

<!-- image -->

<!-- image -->

- + Bước 3: Tại màn hình chi tiết máy ảo &gt; Chọn khởi động lại máy ảo

Hình 51 Chi tiết máy ảo

<!-- image -->

Sau khi chọn khởi động lại máy ảo, hệ thống sẽ hiện thị popup xác nhận &gt; chọn vào 'có' để thực hiện khởi động lại máy ảo.

Hình 52 Khởi động lại máy ảo

<!-- image -->

<!-- image -->

## Màn hình sau khi thực hiện khởi động lại máy ảo

Hình 53 Màn hình sau khi khởi động lại máy ảo

<!-- image -->

## 1.3.4 Kết nối console vào giao diện máy ảo

## a. Trên Region miền Bắc

Để thực hiện kết nối các giao diện máy ảo, khách hàng thực hiện như sau:

-  Đường dẫn: Chọn Region miền Bắc &gt; Máy ảo &gt; Danh sách máy ảo
-  Mô tả chức năng
- + Bước 1 : Chọn Region miền Bắc bên góc phải &gt; Bên menu trái chọn máy ảo &gt; Chọn danh sách máy ảo

Hình 54 Đường dẫn

<!-- image -->

<!-- image -->

- + Bước 2: Tại phần danh sách máy ảo, chọn tên máy ảo cần kết nối console
- + Bước 3: Tại màn hình chi tiết máy ảo &gt; Chọn VNC

Hình 55 Chọn tên máy ảo kết nối console

<!-- image -->

<!-- image -->

<!-- image -->

## + Bước 4: Tại màn hình VNC chọn nút Send CtrlAltDel

Hình 57 Tại màn hình VNC chọn 'send CtrlAltDel'

<!-- image -->

## + Bước 5: Thực hiện đăng nhập vào máy

Hình 58 Màn hình kết nối console

<!-- image -->

## b. Trên Region miền Nam

Để thực hiện kết nối vào giao diện máy ảo, khách hàng thực hiện như sau:

-  Đường dẫn: Chọn Region miền Nam &gt; Máy ảo &gt; Danh sách máy ảo
-  Mô tả chức năng

<!-- image -->

- + Bước 1: Chọn Region miền Nam &gt; Bên menu trái chọn máy ảo &gt; Chọn danh sách máy ảo
- + Bước 2: Tại phần danh sách máy ảo ,chọn tên máy ảo cần kết nối console

Hình 59 Đường dẫn

<!-- image -->

Hình 60 Danh sách máy ảo

<!-- image -->

+ Bước 3: Tại màn hình chi tiết máy ảo &gt; Chọn VNC

<!-- image -->

Hình 61 Chi tiết máy ảo

<!-- image -->

## + Bước 4: Tại màn hình VNC chọn nút Send CtrlAltDel

Hình 62 Đã kết nối với QEMU và tiến hành đăng nhập

<!-- image -->

<!-- image -->

## + Bước 5: Thực hiện đăng nhập vào máy

Hình 63 Đăng nhập vào máy

<!-- image -->

## 1.3.5 Xem performance máy ảo

## a. Trên region miền Bắc

Để thực hiện xem performance máy ảo, khách hàng thực hiện như sau:

-  Đường dẫn: Chọn Region miền Bắc &gt; Máy ảo &gt; Danh sách máy ảo
-  Mô tả chức năng
- + Bước 1: Chọn region miền Bắc &gt; Bên menu trái chọn máy ảo &gt; Chọn danh sách máy ảo

<!-- image -->

Hình 64

Đường dẫn

<!-- image -->

- + Bước 2: Tại phần danh sách máy ảo, chọn tên máy ảo
- + Bước 3: Tại màn hình chi tiết máy ảo &gt; Chọn giám sát

Hình 65 Danh sách máy ảo

<!-- image -->

Hình 66

<!-- image -->

Chi tiết máy ảo

<!-- image -->

- + Bước 4: Màn hình hiển thị biểu đồ chi tiết giám sát máy ảo

Hình 67 Biểu đồ tải CPU

<!-- image -->

## b. Trên Region miền Nam

Để thực hiện xem performance máy ảo, khách hàng thực hiện như sau:

-  Đường dẫn: Chọn Region miền Nam &gt; Máy ảo &gt; Danh sách máy ảo
-  Mô tả chức năng
- + Bước 1: Chọn Region miền Nam &gt; Bên menu trái chọn máy ảo &gt; Chọn Danh sách máy ảo:

Hình 68 Đường dẫn

<!-- image -->

<!-- image -->

- + Bước 2: Tại phần Danh sách máy ảo, chọn tên máy ảo cần kết nối console
- + Bước 3: Tại màn hình chi tiết máy ảo &gt; Chọn Giám sát máy ảo

Hình 69 Danh sách máy ảo

<!-- image -->

Hình 70 Chi tiết máy ảo

<!-- image -->

<!-- image -->

- + Bước 4: Màn hình hiển thị biểu đồ chi tiết giám sát máy ảo

Hình 71 Biểu đồ tải CPU

<!-- image -->

## 1.3.6 Điều chỉnh gói cấu hình

## a. Trên Region miền Bắc

Để thực hiện xem điều chỉnh gói cấu hình máy ảo, khách hàng thực hiện như sau:

-  Đường dẫn: Chọn Region miền Bắc &gt; Máy ảo &gt; Danh sách máy ảo
-  Mô tả chức năng
- + Bước 1: Chọn Region miền Bắc &gt; Bên menu trái chọn máy ảo &gt; Chọn danh sách máy ảo

<!-- image -->

<!-- image -->

- + Bước 2: Tại màn hình danh sách máy ảo: chọn Nâng cấp gói cấu hình
- + Bước 3: Chọn gói cấu hình cao hơn

Hình 73 Danh sách máy ảo

<!-- image -->

Hình 74 Thay đổi gói cấu hình cao hơn

<!-- image -->

<!-- image -->

- + Bước 4: Chọn Hoàn thành: tại màn hình hoàn thành khách hàng có thể chọn thời gian sử dụng mong muốn &gt; chọn vào nút 'Hoàn thành'

Hình 75 Chọn nút 'Hoàn thành'

<!-- image -->

## b. Trên Region miền Nam

Để thực hiện xem điều chỉnh gói cấu hình máy ảo, khách hàng thực hiện như sau:

-  Đường dẫn: Chọn Region miền Nam &gt; Máy ảo &gt; Danh sách máy ảo
-  Mô tả chức năng
- + Bước 1: Chọn Region miền Nam &gt; Bên menu trái chọn máy ảo &gt; Chọn danh sách máy ảo:

Hình 76 Đường dẫn

<!-- image -->

<!-- image -->

- + Bước 2: Tại màn hình danh sách máy ảo: chọn Nâng cấp gói cấu hình
- + Bước 3: Chọn gói cấu hình cao hơn

Hình 77 Danh sách máy ảo

<!-- image -->

Hình 78 Thay đổi gói cấu hình cao hơn

<!-- image -->

<!-- image -->

- + Bước 4: Chọn Hoàn thành: tại mục hoàn thành khách hàng có thể chọn thời gian sử dụng mong muốn &gt; chọn vào nút 'Hoàn thành'

<!-- image -->

Hình 79

Hoàn thành

## 1.3.7 Thay đổi tên máy ảo

## a. Trên Region miền Bắc

Để thực hiện thay đổi máy ảo, khách hàng thực hiện như sau:

-  Đường dẫn: Chọn Region miền Bắc &gt; Máy ảo &gt; Danh sách máy ảo
-  Mô tả chức năng

<!-- image -->

- + Bước 1: Chọn Region miền Bắc &gt; Bên menu trái chọn máy ảo &gt; Chọn danh sách máy ảo
- + Bước 2: Tại màn hình máy ảo chọn Cập nhật tên máy ảo

Hình 80 Đường dẫn

<!-- image -->

Hình 81

<!-- image -->

Danh sách máy ảo

<!-- image -->

- + Bước 3: Nhập tên máy ảo cần sửa
- + Bước 4: Chọn lưu thông tin

Hình 82 Cập nhật máy ảo

<!-- image -->

## Màn hình sau khi lưu thông tin

Hình 83 Thông tin máy ảo cập nhật thành công

<!-- image -->

## b. Trên Region miền Nam

Để thực hiện thay đổi máy ảo, khách hàng thực hiện như sau:

-  Đường dẫn: Chọn Region miền Nam &gt; Máy ảo &gt; Danh sách máy ảo
-  Mô tả chức năng

<!-- image -->

- +
- Bước 1: Chọn Region miền Nam &gt; Bên menu trái chọn máy ảo &gt; Chọn Danh sách máy ảo
- + Bước 2: Tại màn hình máy ảo chọn Cập nhật tên máy ảo

Hình 84 Đường dẫn

<!-- image -->

Hình 85 Danh sách máy ảo

<!-- image -->

<!-- image -->

- + Bước 3: Nhập tên máy ảo cần sửa
- + Bước 4: Chọn lưu thông tin

Hình 86

<!-- image -->

Cập nhật máy ảo

## Màn hình sau khi lưu thông tin

Hình 87 Thông tin máy ảo cập nhật thành công

<!-- image -->

## 1.4 Nâng cấp máy ảo

## a. Trên Region miền Bắc

Để thực hiện nâng cấp máy ảo, khách hàng thực hiện như sau:

-  Đường dẫn: Chọn Region miền Bắc &gt; Máy ảo &gt; Danh sách máy ảo

<!-- image -->

-  Mô tả chức năng
- + Bước 1: Bên menu trái chọn máy ảo &gt; Chọn Danh sách máy ảo
- + Bước 2: Tại màn hình danh sách máy ảo: chọn Nâng cấp cấu hình

Hình 88 Đường dẫn

<!-- image -->

Hình 89

<!-- image -->

Danh sách máy ảo

<!-- image -->

- + Bước 3: Thực hiện: Thay đổi RAM, thay đổi số vCPU
- +

Sau khi nâng cấp máy ảo hệ thống tự động trừ phí của khách

- Bước 4: Chọn nút 'Thực hiện nâng cấp' hàng

Hình 90 Nâng cấp cấu hình máy ảo

<!-- image -->

## b. Trên Region miền Nam

Để thực hiện nâng cấp máy ảo, khách hàng thực hiện như sau:

-  Đường dẫn: Chọn Region miền Nam &gt; Máy ảo &gt; Danh sách máy ảo
-  Mô tả chức năng

<!-- image -->

- + Bước 1: Chọn Region miền Nam bên góc phải &gt; Bên menu trái chọn máy ảo &gt; Chọn Danh sách máy ảo

Hình 91 Đường dẫn + Bước 2: Tại màn hình danh sách máy ảo: Nâng cấp cấu hình

<!-- image -->

Hình 92 Danh sách máy ảo

<!-- image -->

<!-- image -->

- + Bước 3: Thực hiện thay đổi RAM, thay đổi số vCPU
- + Bước 4: Chọn nút 'Thực hiện nâng cấp'

Hình 93 Nâng cấp cấu hình máy ảo

<!-- image -->

Sau khi nâng cấp máy ảo hệ thống tự dộng trừ phí của khách hàng

## 1.5 Giám sát hiệu năng máy ảo

## a. Trên Region miền Bắc

Để thực hiện giám sát hiệu năng máy ảo, khách hàng thực hiện như sau:

-  Đường dẫn: Chọn Region miền Bắc &gt; Máy ảo &gt; Danh sách máy ảo
-  Mô tả chức năng

<!-- image -->

- + Bước 1: Chọn Region miền Bắc &gt; Bên menu trái chọn máy ảo &gt; Chọn Danh sách máy ảo
- + Bước 2: Tại màn hình danh sách máy ảo &gt; Chọn tên máy ảo

Hình 94 Đường dẫn

<!-- image -->

Hình 95 Danh sách máy ảo

<!-- image -->

<!-- image -->

- + Bước 3: Tại màn hình chi tiết máy ảo chọn 'Nhận hiệu năng máy ảo'
- + Bước 4: Thiết lập ngưỡng cảnh báo : nhập các thông số cảnh báo CPU và RAM
- + Bước 5: Chọn nút 'Lưu thông tin'

Hình 96 Chi tiết máy ảo

<!-- image -->

Hình 97 Thiết lập ngưỡng cảnh báo

<!-- image -->

## b. Trên Region miền Nam

Để thực hiện giám sát hiệu năng máy ảo, khách hàng thực hiện như sau:

-  Đường dẫn: Chọn Region miền Nam &gt; Chọn menu bên góc trái &gt; Chọn Máy ảo &gt; Danh sách Máy ảo

<!-- image -->

-  Mô tả chức năng
- + Bước 1: Chọn Region miền Nam &gt; Bên menu trái chọn máy ảo &gt; Chọn Danh sách máy ảo
- + Bước 2: Tại màn hình danh sách máy ảo &gt; Chọn tên máy ảo

Hình 98 Đường dẫn

<!-- image -->

Hình 99 Danh sách máy ảo

<!-- image -->

<!-- image -->

- + Bước 3: Tại màn hình chi tiết máy ảo chọn 'Nhận hiệu năng máy ảo'
- + Bước 4: Thiết lập ngưỡng cảnh báo : nhập các thông số cảnh báo CPU và RAM
- + Bước 5: Chọn 'Lưu thông tin'
- 2. Vận hành dịch vụ lưu trữ (Volume)
- 2.1 Đăng nhập thông tin tài khoản

Hình 100 Chi tiết máy ảo

<!-- image -->

Hình 101 Thiết lập ngưỡng cảnh báo

<!-- image -->

<!-- image -->

KHOI DAY TIeM NANG

## a. Trên Region miền Bắc

Để thực hiện tạo mới volume, khách hàng thực hiện như sau:

-  Đường dẫn: Chọn Region miền Bắc &gt; Chọn menu bên góc trái &gt; Chọn Volume &gt; Danh sách Volume &gt; Thêm volume
-  Mô tả chức năng
- + Bước 1: Chọn region miền Bắc &gt; Chọn menu bên góc trái &gt; Chọn volume &gt; Chọn &gt; Chọn Danh sách volume
- + Bước 2: Tại màn hình Danh sách máy ảo &gt; thực hiện chọn nút 'Thêm volume'

Hình 102 Đường dẫn

<!-- image -->

Hình 103 Tại màn hình danh sách volume, chọn 'Thêm volume'

<!-- image -->

<!-- image -->

- + Bước 3: Nhập thông tin tạo mới volume
- a) Chọn 1 tên máy ảo trong danh sách máy ảo dùng để gắn vào volume
- b) 2 loại volume là SSD và HD
- c) Kéo thay đổi chỉ số dung lượng mua thêm và số tháng sử dụng
- + Bước 4: Chọn nút tạo volume

Hình 104 Tạo mới volume

<!-- image -->

## b. Trên Region miền Nam

Để thực hiện tạo mới volume, khách hàng thực hiện như sau:

-  Đường dẫn: Chọn Region miền Nam &gt; Chọn menu bên góc trái &gt; Chọn Volume &gt; Danh sách Volume &gt; Thêm volume
-  Mô tả chức năng
- + Bước 1: Chọn region miền Nam &gt; Chọn menu góc bên trái &gt; Chọn Volume &gt; Chọn Danh sách Volume

<!-- image -->

## - Portal Cloud

KHOI DAY TIeM NANG

Hình 105 Đường dẫn

<!-- image -->

- Bước 2: Tại màn hình danh sách volume, chọn thêm volume để
- + tạo mới volume

Hình 106 Tại danh sách volume, chọn 'Thêm volume'

<!-- image -->

<!-- image -->

- + Bước 3: Nhập thông tin tạo mới
- a) Chọn 1 tên máy ảo trong danh sách máy ảo dùng để gắn vào volume
- b) 2 loại volume là SSD và HD
- c) Kéo thay đổi chỉ số dung lượng mua thêm và số tháng sử dụng
- + Bước 4: Chọn nút tạo Volume
- Bước 5: Hiển thị màn hình khi tạo volume mới

Hình 107 Tạo mới volume +

<!-- image -->

Hình 108 Màn hình hiển thị khi tạo volume mới

<!-- image -->

<!-- image -->

## 2.2 Chỉnh sửa thông tin Volume

## a. Trên Region miền Bắc

Để thực hiện chỉnh sửa thông tin volume, khách hàng thực hiện như sau:

-  Đường dẫn:  Chọn  Region  miền  Bắc  &gt;  Chọn  menu  bên  góc  trái  &gt;  Chọn Volume &gt; Danh sách Volume
-  Mô tả chức năng
- + Bước 1: chọn Region miền Bắc &gt; Chọn menu bên góc trái &gt; Chọn Volume &gt; Danh sách Volume
- + Bước 2: tại màn hình danh sách Volume &gt; Chọn tên Volume cần chỉnh sửa &gt; chọn chọn nút 'sửa'

Hình 109 Đường dẫn

<!-- image -->

Hình 110 Danh sách volume

<!-- image -->

<!-- image -->

- + Bước 3: Thay đổi tên Volume
- + Bước 4: Chọn nút 'Sửa volume'

Hình 111 Sửa volume

<!-- image -->

## b. Trên Region miền Nam

Để thực hiện chỉnh sửa thông tin volume, khách hàng thực hiện như sau:

-  Đường dẫn: Chọn Region miền Nam &gt; Chọn menu bên góc trái &gt; Chọn Volume &gt; Danh sách Volume
-  Mô tả chức năng
- + Bước 1: chọn Region miền Nam &gt; Chọn menu bên góc trái &gt; Chọn Volume &gt; Danh sách Volume

Hình 112 Đường dẫn

<!-- image -->

<!-- image -->

- + Bước 2: tại màn hình danh sách Volume &gt; Chọn tên Volume cần chỉnh sửa &gt; chọn chọn nút 'sửa'
- + Bước 3: Thay đổi tên Volume
- + Bước 4: Chọn nút 'Sửa volume'

Hình 113 Danh sách volume

<!-- image -->

Hình 114 Sửa volume

<!-- image -->

## 2.3 Gắn/ gỡ volume với máy ảo

## 2.3.1 Gỡ volume với máy ảo

## a. Trên Region miền Bắc

Để thực hiện gỡ volume trên region miền Bắc, khách hàng thực hiện như sau:

<!-- image -->

-  Đường dẫn: Chọn Region miền Bắc &gt; Chọn menu bên góc trái &gt; Chọn Volume &gt; Danh sách Volume
-  Mô tả chức năng
- + Bước 1: chọn Region miền Bắc &gt; Chọn menu bên góc trái &gt; Chọn Volume &gt; Chọn Danh sách Volume
- + Bước 2: Tại màn hình Danh sách Volume &gt; Chọn tên Volume muốn thực hiện gỡ với máy ảo &gt; chọn nút 'Gỡ'

Hình 115 Đường dẫn

<!-- image -->

Hình 116

<!-- image -->

Danh sách máy ảo

<!-- image -->

- + Bước 3: hiện thông tin volume, chọn nút 'gỡ Volume'

Hình 117 Gỡ volume khỏi máy ảo

<!-- image -->

## b. Trên Region miền Nam

Để thực hiện gỡ volume trên region miền Nam, khách hàng thực hiện như sau:

-  Đường dẫn: Chọn Region miền Nam &gt; Chọn menu bên góc trái &gt; Chọn Volume &gt; Danh sách Volume
-  Mô tả chức năng
- + Bước 1: chọn Region miền Nam &gt; Chọn menu bên góc trái &gt; Chọn Volume &gt; Chọn Danh sách Volume

<!-- image -->

Hình 118

Đường dẫn

<!-- image -->

- + Bước 2: Tại màn hình Danh sách Volume &gt; Chọn tên Volume muốn thực hiện gỡ máy ảo &gt; chọn nút 'Gỡ'

<!-- image -->

Hình 119

Danh sách volume

- + Bước 3: hiện thông tin volume, chọn nút 'Gỡ Volume'

Hình 120 Gỡ volume khỏi máy ảo

<!-- image -->

## 2.3.2 Gắn volume với máy ảo

## a. Trên Region miền Bắc

Để thực hiện việc gắn cho máy ảo, khách hàng thực hiện như sau:

-  Đường dẫn: Chọn Region miền Bắc &gt; Chọn menu bên góc trái &gt; Chọn Volume &gt; Danh sách Volume

<!-- image -->

-  Mô tả chức năng
- + Bước 1: Chọn Region miền Bắc &gt; Chọn menu bên góc trái &gt; Chọn Volume &gt; Danh sách Volume
- + Bước  2:  Tại  màn  hình  Danh  sách  Volume,  chọn  tên  volume muốn gắn cho máy ảo &gt; Chọn nút 'Gán cho'

Hình 121 Đường dẫn

<!-- image -->

Hình 122 Danh sách volume

<!-- image -->

<!-- image -->

- + Bước 3: Chọn Danh sách máy ảo &gt; Chọn nút 'Gán Volume'

Hình 123 Gán volume cho máy ảo

<!-- image -->

## b. Trên Region miền Nam

Để thực hiện việc gắn cho máy ảo, khách hàng thực hiện như sau:

-  Đường dẫn: Chọn Region miền Nam&gt; Chọn menu bên góc trái &gt; Chọn Volume &gt; Danh sách Volume
-  Mô tả chức năng
- + Bước 1: Chọn Region miền Nam &gt; Chọn menu bên góc trái &gt; Chọn Volume &gt; Danh sách Volume

<!-- image -->

Hình 124

Đường dẫn

<!-- image -->

- + Bước  2:  Tại  màn  hình  Danh  sách  Volume,  chọn  tên  volume muốn gắn cho máy ảo &gt; Chọn nút 'Gán cho'
- + Bước 3: Chọn Danh sách máy ảo &gt; Chọn nút 'Gán Volume'

Hình 125 Danh sách volume

<!-- image -->

Hình 126 Gán volume cho máy ảo

<!-- image -->

## 2.4 Xóa volume

## a. Trên Region miền Bắc

Để thực hiện xóa volume, khách hàng thực hiện như sau:

- 
- Đường dẫn: Chọn Region miền Bắc &gt; Chọn menu bên góc trái &gt; Chọn Volume &gt; Danh sách Volume

<!-- image -->

-  Mô tả chức năng
- + Bước 1: chọn Region miền Bắc &gt; Chọn menu bên góc trái &gt; Chọn volume &gt; Danh sách volume
- + Bước 2: Tại màn hình Danh sách volume, Chọn nút 'Xóa'

Hình 127 Đường dẫn

<!-- image -->

Hình 128

<!-- image -->

Danh sách volume

<!-- image -->

## + Bước 3: Chọn nút 'Đồng ý' để xóa volume

Hình 129

<!-- image -->

Xóa volume

## b. Trên Region miền Nam

Để thực hiện xóa volume, khách hàng thực hiện như sau:

-  Đường dẫn: Chọn Region miền Nam&gt; Chọn menu bên góc trái &gt; Chọn Volume &gt; Danh sách Volume
-  Mô tả chức năng
- + Bước 1: chọn Region miền Nam &gt; Chọn menu bên góc trái &gt; Chọn volume &gt; Danh sách volume

<!-- image -->

<!-- image -->

## - Portal Cloud

- + Bước 2: Tại màn hình Danh sách volume , chọn nút 'Xóa'

Hình 131 Danh sách volume

<!-- image -->

## + Bước 3: Chọn nút 'Đồng ý'

Hình 132 Xóa volume

<!-- image -->

<!-- image -->

Nếu volume chưa được gỡ với máy ảo sẽ không thực hiện được và hiện yêu cầu gỡ trước khi xóa, khách hàng thực hiện gỡ volume

Hình 133 Xóa volume báo lỗi khi chưa gỡ máy ảo

<!-- image -->

Thực hiện gỡ như các bước ở 2.3.1 rồi thao tác xóa volume

## 3. Vận hành dịch vụ Cloud Storage

## 3.1 Tạo backup bucket

## a. Trên Region miền Bắc

Để thực hiện việc tạo backup bucket, khách hàng thực hiện như sau:

-  Đường dẫn: Chọn Region miền Bắc &gt; Chọn menu bên góc trái &gt; Chọn Backup bucket &gt; Chọn Quản lý Backup bucket
-  Mô tả chức năng
- + Bước 1: Chọn Region miền Bắc &gt; Chọn menu góc trái &gt; Chọn Backup Bucket &gt; Chọn Quản lý Backup Bucket

<!-- image -->

## - Portal Cloud

Hình 134 Đường dẫn

<!-- image -->

- + Bước 2: Tại màn hình Quản lý Backup Bucket, chọn Thêm

## Backup Bucket

Hình 135 Tạo mới backup bucket

<!-- image -->

<!-- image -->

- + Bước 3: Nhập thông tin tên backup bucket, di chuyển thanh trượt đến vị trí tháng sử dụng, dung lượng, Giới hạn thư mục, File trong container mong muốn
- + Bước 4: Sau khi thực hiện thao táo xong, chọn nút 'Tiến hành thanh toán'
- + Bước 5: Chọn nút 'Đồng ý' để thực hiện việc tạo Backup bucket

Hình 136 Tạo backup bucket và tiến hành thanh toán

<!-- image -->

Hình 137 Thực hiện mua backup bucket

<!-- image -->

<!-- image -->

KHOI DAY TIeM NANG

## b. Trên Region miền Nam

Để thực hiện tạo Backup bucket, khách hàng thực hiện như sau:

-  Đường dẫn: Chọn Region miền Nam &gt; Chọn menu bên góc trái &gt; Chọn Backup Bucket &gt; Quản lý Backup bucket
-  Mô tả chức năng
- + Bước 1: Chọn Region miền Nam &gt; Chọn menu góc trái &gt; Chọn Backup Bucket &gt; Chọn Quản lý Backup Bucket
- + Bước 2: Tại màn hình Quản lý Backup Bucket, chọn Thêm Backup Bucket

Hình 138 Đường dẫn

<!-- image -->

Hình 139 Danh sách Backup bucket chọn 'Thêm backup bucket'

<!-- image -->

<!-- image -->

- + Bước 3: Nhập thông tin tên backup bucket, di chuyển thanh trượt đến vị trí tháng sử dụng, dung lượng, Giới hạn thư mục, File trong container mong muốn
- + Bước 4: Sau khi thực hiện thao táo xong, chọn nút 'Tiến hành thanh toán'
- + Bước 5: Chọn nút 'Đồng ý' để thực hiện việc tạo Backup bucket

Hình 140 Nhập thông tin backup bucket và tiến hành thanh toán

<!-- image -->

Hình 141 Thực hiện mua backup bucket

<!-- image -->

## 3.2 Sửa thông tin backup bucket

## a. Trên Region miền Bắc

Để thực hiện sửa thông tin backup bucket, khách hàng thực hiện như sau:

<!-- image -->

-  Đường dẫn: Chọn Region miền Bắc &gt; Chọn menu bên góc trái &gt; Chọn Backup Bucket &gt; Quản lý Backup bucket
-  Mô tả chức năng
- + Bước 1: Chọn Region miền Bắc &gt; Chọn menu bên trái &gt; Chọn Backup bucket &gt; Chọn Quản lý Backup Bucket
- + Bước 2: Tại màn hình Quản lý Backup bucket , chọn tên Backup bucket muốn chỉnh sửa &gt; chọn nút 'Sửa'

Hình 142 Đường dẫn

<!-- image -->

Hình 143 Sửa volume

<!-- image -->

<!-- image -->

- + Bước 3: Cho phép đưa các email có quyền truy cập vào các đối tượng của bạn trong vùng chứa, chọn nút 'Lưu thông tin'

Hình 144 Cập nhật Backup bucket

<!-- image -->

## b. Trên Region miền Nam

Để thực hiện thông tin backup bucket, khách hàng thực hiện như sau:

-  Đường dẫn: Chọn Region miền Nam &gt; Chọn menu bên góc trái &gt; Chọn Backup Bucket &gt; Quản lý Backup bucket
-  Mô tả chức năng

<!-- image -->

- + Bước 1: Chọn Region miền Nam &gt; Chọn menu bên góc trái &gt; Chọn Backup bucket &gt; Chọn Quan lý Backup bucket
- + Bước 2: Tại màn hình Quản lý Backup bucket, chọn tên Backup bucket muốn chỉnh sửa &gt; Chọn nút 'Sửa'

Hình 145 Đường dẫn

<!-- image -->

Hình 146 Sửa volume

<!-- image -->

<!-- image -->

- + Bước 3: Cho phép đưa các email có quyền truy cập vào các đối tượng của bạn trong vùng chứa, chọn nút 'Lưu thông tin'

Hình 147 Cập nhật backup bucket

<!-- image -->

## 3.3 Xóa Backup bucket

## a. Trên Region miền Bắc

Để thực hiện xóa Backup Bucket, khách hàng thực hiện như sau:

-  Đường dẫn: Chọn Region miền Bắc &gt; Thanh menu bên góc trái &gt; Chọn Backup Bucket &gt; Chọn Quản lý Backup Bucket
-  Mô tả chức năng

<!-- image -->

- + Bước 1: Chọn Region miền Bắc &gt; Thanh menu bên góc trái &gt; Chọn Backup Bucket &gt; Chọn Quản lý Backup Bucket

Hình 148

<!-- image -->

Đường dẫn

- + Bước 2: Tại màn hình Quản lý Backup Bucket, chọn tên Backup Bucket muốn xóa &gt; Chọn nút 'Xóa'

Hình 149 Tại Danh sách backup bucket, chọn xóa voume

<!-- image -->

<!-- image -->

- + Bước 3: Xác nhận xóa Backup Bucket &gt; Chọn nút 'Đồng ý'

Hình 150 Xác nhận xóa Backup bucket

<!-- image -->

## b. Trên Region miền Nam

Để thực hiện xóa Backup Bucket, khách hàng thực hiện như sau:

-  Đường dẫn: Chọn Region miền Nam &gt; Thanh menu bên góc trái &gt; Chọn Backup Bucket &gt; Chọn Quản lý Backup Bucket
-  Mô tả chức năng
- + Bước 1: Chọn Region miền Nam &gt; Thanh menu bên góc trái &gt; Chọn Backup Bucket &gt; Chọn Quản lý Backup Bucket

Hình 151

<!-- image -->

Đường dẫn

<!-- image -->

- + Bước 2: Tại màn hình Quản lý Backup Bucket, chọn tên Backup Bucket muốn xóa &gt; Chọn nút 'Xóa'

Hình 152 Tại danh sách Backup bucket, xóa volume + Bước 3: Xác nhận xóa Backup Bucket &gt; Chọn nút 'Đồng ý'

<!-- image -->

Hình 153 Xác nhận xóa Backup bucket

<!-- image -->

## 3.4 Xác thực, cấp phép đọc ghi back bucket

## a. Trên Region miền Bắc

Để thực hiện xác thực và cấp phép đọc ghi backup bucket, Khách hàng thực hiện như sau:

-  Đường dẫn: Chọn Region miền Bắc &gt; Thanh menu bên góc trái &gt; Chọn Backup Bucket &gt; Chọn Quản lý Backup Bucket

<!-- image -->

-  Mô tả chức năng
- +
- Bước 1: Chọn Region miền Bắc &gt; Chọn thanh menu bên góc trái &gt; Chọn Backup Bucket &gt; Chọn Quản lý Backup Bucket
- + Bước 2: Tại màn hình Quản lý Backup Bucket &gt; Chọn nút 'Sửa'

Hình 154 Đường dẫn

<!-- image -->

Hình 155 Danh sách Backup bucket

<!-- image -->

<!-- image -->

- + Bước 3: Cập nhật thông tin chọn nút tích để cho phép đọc ghi và chỉ có người được gắn email là được phép truy cập và đọc ghi backup bucket
- + Bước 4: Chọn nút 'Lưu thông tin'

Hình 156 Cập nhật Backup Bucket

<!-- image -->

## b. Trên Region miền Nam

Để thực hiện xác thực và cấp phép đọc ghi backup bucket, Khách hàng thực hiện như sau:

-  Đường dẫn: Chọn Region miền Nam &gt; Thanh menu bên góc trái &gt; Chọn Backup Bucket &gt; Chọn Quản lý Backup Bucket
-  Mô tả chức năng

<!-- image -->

- + Bước 1: Chọn Region miền Nam &gt; Chọn thanh menu bên góc trái &gt; Chọn Backup Bucket &gt; Chọn Quản lý Backup Bucket

Hình 157

<!-- image -->

Đường dẫn

- + Bước 2: Tại màn hình Quản lý Backup Bucket &gt; Chọn nút 'Sửa'

Hình 158

<!-- image -->

Tại Danh sách volume, chọn sửa volume

<!-- image -->

- + Bước 3: Cập nhật thông tin chọn nút ở ô vuông để cho phép đọc ghi và chỉ có người được gắn email là được phép truy cập và đọc ghi backup bucket
- + Bước 4: Chọn nút 'Lưu thông tin'

Hình 159 Cập nhật Backup bucket

<!-- image -->

## 4. Quản lý thanh toán

## 4.4 Quản lý lịch nạp tiền

Để thực hiện kiểm tra lịch sử nạp tiền, khách hàng thực hiện như sau:

-  Đường dẫn: Thanh menu bên góc trái &gt; Chọn Thanh toán &gt; Chọn lịch sử nạp tiền
-  Mô tả chức năng

<!-- image -->

- + Bước 1: Thanh menu bên góc trái &gt; Chọn Thanh toán &gt; Chọn lịch sử nạp tiền

Hình 160 Đường dẫn

<!-- image -->

## + Bước 2: Tại màn hình hiển thị danh sách lịch sử nạp tiền thành công

Hình 161 Lịch sử nạp tiền thành công

<!-- image -->

## 4.5 Nạp tiền vào tài khoản khách hàng

Để thực hiện nạp tiền cho khách hàng, thực hiện như sau:

-  Đường dẫn: Thanh menu bên góc trái &gt; Chọn Máy ảo &gt; Chọn Tạo máy ảo cho khách hàng
-  Mô tả chức năng

<!-- image -->

- + Bước 1: Thanh menu bên góc trái &gt; Chọn máy ảo &gt; Chọn Tạo máy ảo cho khách hàng
- + Bước 2: Tại màn hình Tìm kiếm khách hàng &gt; Nhập email khách hàng &gt; chọn nút 'Kiểm tra'

Hình 162 Đường dẫn

<!-- image -->

Hình 163 Tìm kiếm khách hàng

<!-- image -->

<!-- image -->

- + Bước 3: Tại màn hình thông tin khách hàng &gt; Chọn nút chọn 'Nạp tiền'
- + Bước 4: Nhập số tiền thanh toán, chọn ngân hàng thanh toán &gt; chọn nút 'Thanh Toán'

Hình 164 Thông tin khách hàng, chọn 'nạp tiền'

<!-- image -->

Hình 165 Nạp tiền thanh toán dịch vụ

<!-- image -->

<!-- image -->

- + Bước 5:  Nhập thông tin thanh toán ngân hàng, chọn nút 'Tiếp tục'
- + Bước 6: Sau khi thanh toán thành công, thông báo thanh toán thành công sẽ được gửi về email

Hình 166 Thông tin đơn hàng và hình thức thanh toán

<!-- image -->

Hình 167 Thông báo thanh toán thành công

<!-- image -->