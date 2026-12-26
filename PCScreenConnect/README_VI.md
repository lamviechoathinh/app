# PC Screen Connect

Ứng dụng Windows phát toàn bộ màn hình PC và ứng dụng Android chỉ xem/trình chiếu.

## Trải nghiệm trên điện thoại
- Khi kết nối thành công, ứng dụng tự chuyển sang ngang và ẩn thanh trạng thái, thanh điều hướng cùng giao diện trình duyệt.
- Màn hình chỉ còn hình ảnh desktop từ PC, không có nút nổi hay nút thừa.
- Chạm nhanh hai lần trên màn hình để thoát chế độ trình chiếu và quay lại màn hình kết nối.
- Nhấn nút Back của Android cũng thoát chế độ trình chiếu.
- Điện thoại không điều khiển chuột/bàn phím PC.

## Build EXE và APK bằng GitHub Actions
1. Giải nén ZIP.
2. Tạo repository GitHub mới và upload **toàn bộ nội dung bên trong thư mục `PCScreenConnect`** lên repository.
3. Mở tab **Actions**, bật Actions nếu GitHub yêu cầu.
4. Chạy workflow **Build PCScreenConnect EXE and APK**.
5. Khi cả hai job hoàn tất thành công, tải hai Artifacts:
   - `PCScreenConnect-Windows-EXE` chứa `PCScreenConnect.exe`.
   - `PCScreenConnect-Android-APK` chứa `app-debug.apk` (đổi tên thành `PCScreenConnect.apk` nếu muốn).

Workflow chạy trên GitHub-hosted Windows và Ubuntu runners; không cần Android Studio trên điện thoại để tạo APK.

## Kết nối
### Cùng Wi-Fi
- Cho PC và điện thoại vào cùng Wi-Fi.
- Mở `PCScreenConnect.exe` trên PC.
- Trong APK, nhập địa chỉ dạng `http://IP-PC:8765` và PIN 6 chữ số hiện trên PC.

### Qua Internet
- Cài Tailscale trên cả PC và điện thoại, đăng nhập cùng một tailnet.
- Dùng IP Tailscale của PC cùng cổng `8765` trong APK.
- Không mở trực tiếp cổng 8765 ra Internet công cộng.

## Lưu ý
- Máy chủ gửi hình ảnh MJPEG từ toàn bộ desktop ảo Windows (các màn hình được Windows nhận diện).
- Không truyền âm thanh, không điều khiển PC.
- PIN đổi mỗi lần khởi chạy máy chủ.
- Khi truy cập qua LAN, luồng dùng HTTP; nên chỉ dùng trên mạng tin cậy. Truy cập từ xa nên đi qua Tailscale.
- Đây là mã nguồn và workflow build; file EXE/APK chỉ có sau khi GitHub Actions chạy thành công.
