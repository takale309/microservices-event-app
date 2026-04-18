# Angular + .NET Microservices Demo

Dự án demo gồm:
- **Frontend**: Angular 21 standalone app
- **Backend**: 4 microservices .NET 10
  - `AccountService`: CRUD account
  - `EventService`: quản lý event và đăng ký event cho account
  - `PaymentService`: quản lý gia hạn account và thanh toán tham gia event
  - `EmailService`: giả lập gửi email thông báo

## Kiến trúc

```text
Angular UI
   |
   |-- Account API  -> AccountService
   |-- Event API    -> EventService ----> EmailService
   |-- Payment API  -> PaymentService --> EmailService
```

> Bản này ưu tiên **dễ học, dễ chạy local**. Dữ liệu đang dùng **in-memory** để bạn tập trung vào kiến trúc microservice trước. Sau này có thể thay bằng SQL Server/PostgreSQL, thêm API Gateway, RabbitMQ, JWT, Redis.

## Phiên bản tham chiếu
- Angular 21 là phiên bản hiện hành tham chiếu cho dự án này.
- .NET 10 là bản LTS tham chiếu cho backend trong dự án này.

## Cấu trúc thư mục

```text
microservices-event-app/
├─ frontend/
│  └─ angular-micro-ui/
├─ backend/
│  ├─ AccountService/
│  ├─ EventService/
│  ├─ PaymentService/
│  └─ EmailService/
├─ docker-compose.yml
└─ README.md
```

## Chức năng chính

### 1) AccountService
- Tạo account
- Lấy danh sách account
- Lấy chi tiết account
- Cập nhật account
- Xóa account
- Gia hạn ngày hết hạn account (được PaymentService gọi)

### 2) EventService
- Tạo event
- Lấy danh sách event
- Đăng ký event cho account
- Xem danh sách đăng ký
- Sau khi đăng ký thành công sẽ gọi EmailService gửi mail xác nhận tham gia event

### 3) PaymentService
- Thanh toán gia hạn account
- Thanh toán tham gia event
- Xem lịch sử payment
- Gọi sang AccountService để gia hạn account
- Gọi sang EmailService để gửi mail sau thanh toán/gia hạn

### 4) EmailService
- API giả lập gửi mail
- Log nội dung mail ra console
- Có thể thay bằng SMTP/SendGrid/MailKit sau này

## Chạy bằng Docker Compose

### Yêu cầu
- Docker Desktop

### Lệnh chạy
```bash
docker compose up --build
```

### Port
- Angular UI: `http://localhost:4200`
- AccountService: `http://localhost:5001`
- EventService: `http://localhost:5002`
- PaymentService: `http://localhost:5003`
- EmailService: `http://localhost:5004`

## Chạy từng phần không dùng Docker

### Backend
Mỗi service chạy ở 1 terminal riêng:

```bash
cd backend/AccountService && dotnet run
cd backend/EventService && dotnet run
cd backend/PaymentService && dotnet run
cd backend/EmailService && dotnet run
```

### Frontend
```bash
cd frontend/angular-micro-ui
npm install
npm start
```

## API mẫu

### AccountService
- `GET /api/accounts`
- `GET /api/accounts/{id}`
- `POST /api/accounts`
- `PUT /api/accounts/{id}`
- `DELETE /api/accounts/{id}`
- `POST /api/accounts/{id}/renew`

### EventService
- `GET /api/events`
- `POST /api/events`
- `POST /api/events/register`
- `GET /api/events/registrations`

### PaymentService
- `GET /api/payments`
- `POST /api/payments/account-renewal`
- `POST /api/payments/event-registration`

### EmailService
- `POST /api/emails/account-renewal`
- `POST /api/emails/event-registration`

## Luồng nghiệp vụ chính

### Đăng ký event
1. User thao tác trên Angular UI
2. Angular gọi `EventService`
3. `EventService` lưu đăng ký
4. `EventService` gọi `EmailService`
5. `EmailService` log nội dung mail xác nhận

### Gia hạn account
1. User thao tác trên Angular UI
2. Angular gọi `PaymentService`
3. `PaymentService` tạo payment record
4. `PaymentService` gọi `AccountService` để gia hạn account
5. `PaymentService` gọi `EmailService` gửi mail gia hạn thành công

## Nâng cấp nên làm tiếp
- Thêm **API Gateway** bằng YARP/Ocelot
- Thêm **JWT auth** cho account đăng nhập
- Thêm **database riêng cho từng service**
- Thêm **RabbitMQ/Kafka** cho event-driven communication
- Thêm **outbox pattern**
- Tách `Shared.Contracts` thành NuGet/private package
- Thêm unit test + integration test
