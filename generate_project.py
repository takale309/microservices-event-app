from pathlib import Path
root = Path('/mnt/data/microservices-event-app')
files = {
'README.md': r'''# Angular + .NET Microservices Demo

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
- Angular 21 là phiên bản hiện hành trên angular.dev. citeturn0search4turn0search6
- .NET 10 đang là bản LTS hiện hành và được hỗ trợ đến 14/11/2028. citeturn0search1turn0search5turn0search13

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
''',
'docker-compose.yml': r'''version: '3.9'
services:
  accountservice:
    build:
      context: ./backend/AccountService
    ports:
      - "5001:8080"

  eventservice:
    build:
      context: ./backend/EventService
    environment:
      - Services__EmailService=http://emailservice:8080
    ports:
      - "5002:8080"
    depends_on:
      - emailservice

  paymentservice:
    build:
      context: ./backend/PaymentService
    environment:
      - Services__AccountService=http://accountservice:8080
      - Services__EmailService=http://emailservice:8080
    ports:
      - "5003:8080"
    depends_on:
      - accountservice
      - emailservice

  emailservice:
    build:
      context: ./backend/EmailService
    ports:
      - "5004:8080"

  angularui:
    build:
      context: ./frontend/angular-micro-ui
    ports:
      - "4200:80"
    depends_on:
      - accountservice
      - eventservice
      - paymentservice
''',
'backend/AccountService/AccountService.csproj': r'''<Project Sdk="Microsoft.NET.Sdk.Web">
  <PropertyGroup>
    <TargetFramework>net10.0</TargetFramework>
    <Nullable>enable</Nullable>
    <ImplicitUsings>enable</ImplicitUsings>
  </PropertyGroup>
</Project>
''',
'backend/AccountService/Program.cs': r'''using System.Collections.Concurrent;

var builder = WebApplication.CreateBuilder(args);

builder.Services.AddEndpointsApiExplorer();
builder.Services.AddSwaggerGen();
builder.Services.AddCors(options =>
{
    options.AddDefaultPolicy(policy => policy
        .AllowAnyHeader()
        .AllowAnyMethod()
        .AllowAnyOrigin());
});
builder.Services.AddSingleton<AccountRepository>();

var app = builder.Build();
app.UseSwagger();
app.UseSwaggerUI();
app.UseCors();

app.MapGet("/api/accounts", (AccountRepository repo) => Results.Ok(repo.GetAll()));

app.MapGet("/api/accounts/{id:guid}", (Guid id, AccountRepository repo) =>
{
    var account = repo.GetById(id);
    return account is null ? Results.NotFound() : Results.Ok(account);
});

app.MapPost("/api/accounts", (CreateAccountRequest request, AccountRepository repo) =>
{
    var account = new Account(
        Guid.NewGuid(),
        request.FullName,
        request.Email,
        request.Phone,
        DateTime.UtcNow,
        DateTime.UtcNow.AddMonths(1),
        true);

    repo.Add(account);
    return Results.Created($"/api/accounts/{account.Id}", account);
});

app.MapPut("/api/accounts/{id:guid}", (Guid id, UpdateAccountRequest request, AccountRepository repo) =>
{
    var updated = repo.Update(id, request);
    return updated is null ? Results.NotFound() : Results.Ok(updated);
});

app.MapDelete("/api/accounts/{id:guid}", (Guid id, AccountRepository repo) =>
{
    var deleted = repo.Delete(id);
    return deleted ? Results.NoContent() : Results.NotFound();
});

app.MapPost("/api/accounts/{id:guid}/renew", (Guid id, RenewAccountRequest request, AccountRepository repo) =>
{
    var renewed = repo.Renew(id, request.Months);
    return renewed is null ? Results.NotFound() : Results.Ok(renewed);
});

Seed(app.Services.GetRequiredService<AccountRepository>());
app.Run();

static void Seed(AccountRepository repo)
{
    repo.Add(new Account(Guid.NewGuid(), "Nguyen Van A", "vana@example.com", "0900000001", DateTime.UtcNow.AddMonths(-1), DateTime.UtcNow.AddMonths(2), true));
    repo.Add(new Account(Guid.NewGuid(), "Tran Thi B", "thib@example.com", "0900000002", DateTime.UtcNow.AddMonths(-2), DateTime.UtcNow.AddMonths(1), true));
}

record Account(Guid Id, string FullName, string Email, string Phone, DateTime CreatedAt, DateTime ExpiredAt, bool IsActive);
record CreateAccountRequest(string FullName, string Email, string Phone);
record UpdateAccountRequest(string FullName, string Email, string Phone, bool IsActive);
record RenewAccountRequest(int Months);

sealed class AccountRepository
{
    private readonly ConcurrentDictionary<Guid, Account> _accounts = new();

    public IEnumerable<Account> GetAll() => _accounts.Values.OrderBy(x => x.FullName);
    public Account? GetById(Guid id) => _accounts.TryGetValue(id, out var account) ? account : null;
    public void Add(Account account) => _accounts[account.Id] = account;

    public Account? Update(Guid id, UpdateAccountRequest request)
    {
        if (!_accounts.TryGetValue(id, out var current)) return null;
        var updated = current with
        {
            FullName = request.FullName,
            Email = request.Email,
            Phone = request.Phone,
            IsActive = request.IsActive
        };
        _accounts[id] = updated;
        return updated;
    }

    public bool Delete(Guid id) => _accounts.TryRemove(id, out _);

    public Account? Renew(Guid id, int months)
    {
        if (!_accounts.TryGetValue(id, out var current)) return null;
        var baseDate = current.ExpiredAt > DateTime.UtcNow ? current.ExpiredAt : DateTime.UtcNow;
        var renewed = current with { ExpiredAt = baseDate.AddMonths(months), IsActive = true };
        _accounts[id] = renewed;
        return renewed;
    }
}
''',
'backend/AccountService/appsettings.json': r'''{
  "Logging": {
    "LogLevel": {
      "Default": "Information",
      "Microsoft.AspNetCore": "Warning"
    }
  },
  "AllowedHosts": "*"
}
''',
'backend/AccountService/Properties/launchSettings.json': r'''{
  "$schema": "http://json.schemastore.org/launchsettings.json",
  "profiles": {
    "http": {
      "commandName": "Project",
      "launchBrowser": true,
      "applicationUrl": "http://localhost:5001",
      "environmentVariables": {
        "ASPNETCORE_ENVIRONMENT": "Development"
      }
    }
  }
}
''',
'backend/AccountService/Dockerfile': r'''FROM mcr.microsoft.com/dotnet/sdk:10.0 AS build
WORKDIR /src
COPY . .
RUN dotnet publish AccountService.csproj -c Release -o /app/publish

FROM mcr.microsoft.com/dotnet/aspnet:10.0
WORKDIR /app
COPY --from=build /app/publish .
EXPOSE 8080
ENV ASPNETCORE_URLS=http://+:8080
ENTRYPOINT ["dotnet", "AccountService.dll"]
''',
'backend/EmailService/EmailService.csproj': r'''<Project Sdk="Microsoft.NET.Sdk.Web">
  <PropertyGroup>
    <TargetFramework>net10.0</TargetFramework>
    <Nullable>enable</Nullable>
    <ImplicitUsings>enable</ImplicitUsings>
  </PropertyGroup>
</Project>
''',
'backend/EmailService/Program.cs': r'''var builder = WebApplication.CreateBuilder(args);

builder.Services.AddEndpointsApiExplorer();
builder.Services.AddSwaggerGen();
builder.Services.AddCors(options =>
{
    options.AddDefaultPolicy(policy => policy
        .AllowAnyHeader()
        .AllowAnyMethod()
        .AllowAnyOrigin());
});

var app = builder.Build();
app.UseSwagger();
app.UseSwaggerUI();
app.UseCors();

app.MapPost("/api/emails/account-renewal", (AccountRenewalEmailRequest request, ILoggerFactory loggerFactory) =>
{
    var logger = loggerFactory.CreateLogger("EmailService");
    logger.LogInformation("[ACCOUNT RENEWAL EMAIL] To={Email}, Name={FullName}, Months={Months}", request.Email, request.FullName, request.Months);
    return Results.Ok(new { message = "Account renewal email sent (mock)." });
});

app.MapPost("/api/emails/event-registration", (EventRegistrationEmailRequest request, ILoggerFactory loggerFactory) =>
{
    var logger = loggerFactory.CreateLogger("EmailService");
    logger.LogInformation("[EVENT REGISTRATION EMAIL] To={Email}, Name={FullName}, Event={EventName}", request.Email, request.FullName, request.EventName);
    return Results.Ok(new { message = "Event registration email sent (mock)." });
});

app.Run();

record AccountRenewalEmailRequest(string Email, string FullName, int Months);
record EventRegistrationEmailRequest(string Email, string FullName, string EventName, DateTime EventDate);
''',
'backend/EmailService/appsettings.json': r'''{
  "Logging": {
    "LogLevel": {
      "Default": "Information",
      "Microsoft.AspNetCore": "Warning"
    }
  },
  "AllowedHosts": "*"
}
''',
'backend/EmailService/Properties/launchSettings.json': r'''{
  "$schema": "http://json.schemastore.org/launchsettings.json",
  "profiles": {
    "http": {
      "commandName": "Project",
      "launchBrowser": true,
      "applicationUrl": "http://localhost:5004",
      "environmentVariables": {
        "ASPNETCORE_ENVIRONMENT": "Development"
      }
    }
  }
}
''',
'backend/EmailService/Dockerfile': r'''FROM mcr.microsoft.com/dotnet/sdk:10.0 AS build
WORKDIR /src
COPY . .
RUN dotnet publish EmailService.csproj -c Release -o /app/publish

FROM mcr.microsoft.com/dotnet/aspnet:10.0
WORKDIR /app
COPY --from=build /app/publish .
EXPOSE 8080
ENV ASPNETCORE_URLS=http://+:8080
ENTRYPOINT ["dotnet", "EmailService.dll"]
''',
'backend/EventService/EventService.csproj': r'''<Project Sdk="Microsoft.NET.Sdk.Web">
  <PropertyGroup>
    <TargetFramework>net10.0</TargetFramework>
    <Nullable>enable</Nullable>
    <ImplicitUsings>enable</ImplicitUsings>
  </PropertyGroup>
</Project>
''',
'backend/EventService/Program.cs': r'''using System.Collections.Concurrent;

var builder = WebApplication.CreateBuilder(args);

builder.Services.AddEndpointsApiExplorer();
builder.Services.AddSwaggerGen();
builder.Services.AddCors(options =>
{
    options.AddDefaultPolicy(policy => policy
        .AllowAnyHeader()
        .AllowAnyMethod()
        .AllowAnyOrigin());
});
builder.Services.AddSingleton<EventRepository>();
builder.Services.AddHttpClient("email", client =>
{
    var emailBaseUrl = builder.Configuration["Services:EmailService"] ?? "http://localhost:5004";
    client.BaseAddress = new Uri(emailBaseUrl);
});

var app = builder.Build();
app.UseSwagger();
app.UseSwaggerUI();
app.UseCors();

app.MapGet("/api/events", (EventRepository repo) => Results.Ok(repo.GetEvents()));
app.MapGet("/api/events/registrations", (EventRepository repo) => Results.Ok(repo.GetRegistrations()));

app.MapPost("/api/events", (CreateEventRequest request, EventRepository repo) =>
{
    var evt = new EventItem(Guid.NewGuid(), request.Name, request.Description, request.EventDate, request.Fee);
    repo.AddEvent(evt);
    return Results.Created($"/api/events/{evt.Id}", evt);
});

app.MapPost("/api/events/register", async (RegisterEventRequest request, EventRepository repo, IHttpClientFactory httpClientFactory) =>
{
    var evt = repo.GetEventById(request.EventId);
    if (evt is null) return Results.NotFound(new { message = "Event not found." });

    var registration = new EventRegistration(Guid.NewGuid(), request.AccountId, request.FullName, request.Email, request.EventId, evt.Name, DateTime.UtcNow, false);
    repo.AddRegistration(registration);

    var client = httpClientFactory.CreateClient("email");
    await client.PostAsJsonAsync("/api/emails/event-registration", new
    {
        request.Email,
        request.FullName,
        EventName = evt.Name,
        evt.EventDate
    });

    return Results.Ok(registration);
});

Seed(app.Services.GetRequiredService<EventRepository>());
app.Run();

static void Seed(EventRepository repo)
{
    repo.AddEvent(new EventItem(Guid.NewGuid(), "Tech Meetup 2026", "Networking for developers", DateTime.UtcNow.AddDays(10), 150_000));
    repo.AddEvent(new EventItem(Guid.NewGuid(), "Angular Workshop", "Hands-on Angular training", DateTime.UtcNow.AddDays(20), 300_000));
}

record EventItem(Guid Id, string Name, string Description, DateTime EventDate, decimal Fee);
record EventRegistration(Guid Id, Guid AccountId, string FullName, string Email, Guid EventId, string EventName, DateTime RegisteredAt, bool IsPaid);
record CreateEventRequest(string Name, string Description, DateTime EventDate, decimal Fee);
record RegisterEventRequest(Guid AccountId, string FullName, string Email, Guid EventId);

sealed class EventRepository
{
    private readonly ConcurrentDictionary<Guid, EventItem> _events = new();
    private readonly ConcurrentDictionary<Guid, EventRegistration> _registrations = new();

    public IEnumerable<EventItem> GetEvents() => _events.Values.OrderBy(x => x.EventDate);
    public EventItem? GetEventById(Guid id) => _events.TryGetValue(id, out var evt) ? evt : null;
    public void AddEvent(EventItem evt) => _events[evt.Id] = evt;

    public IEnumerable<EventRegistration> GetRegistrations() => _registrations.Values.OrderByDescending(x => x.RegisteredAt);
    public void AddRegistration(EventRegistration registration) => _registrations[registration.Id] = registration;
}
''',
'backend/EventService/appsettings.json': r'''{
  "Logging": {
    "LogLevel": {
      "Default": "Information",
      "Microsoft.AspNetCore": "Warning"
    }
  },
  "Services": {
    "EmailService": "http://localhost:5004"
  },
  "AllowedHosts": "*"
}
''',
'backend/EventService/Properties/launchSettings.json': r'''{
  "$schema": "http://json.schemastore.org/launchsettings.json",
  "profiles": {
    "http": {
      "commandName": "Project",
      "launchBrowser": true,
      "applicationUrl": "http://localhost:5002",
      "environmentVariables": {
        "ASPNETCORE_ENVIRONMENT": "Development"
      }
    }
  }
}
''',
'backend/EventService/Dockerfile': r'''FROM mcr.microsoft.com/dotnet/sdk:10.0 AS build
WORKDIR /src
COPY . .
RUN dotnet publish EventService.csproj -c Release -o /app/publish

FROM mcr.microsoft.com/dotnet/aspnet:10.0
WORKDIR /app
COPY --from=build /app/publish .
EXPOSE 8080
ENV ASPNETCORE_URLS=http://+:8080
ENTRYPOINT ["dotnet", "EventService.dll"]
''',
'backend/PaymentService/PaymentService.csproj': r'''<Project Sdk="Microsoft.NET.Sdk.Web">
  <PropertyGroup>
    <TargetFramework>net10.0</TargetFramework>
    <Nullable>enable</Nullable>
    <ImplicitUsings>enable</ImplicitUsings>
  </PropertyGroup>
</Project>
''',
'backend/PaymentService/Program.cs': r'''using System.Collections.Concurrent;

var builder = WebApplication.CreateBuilder(args);

builder.Services.AddEndpointsApiExplorer();
builder.Services.AddSwaggerGen();
builder.Services.AddCors(options =>
{
    options.AddDefaultPolicy(policy => policy
        .AllowAnyHeader()
        .AllowAnyMethod()
        .AllowAnyOrigin());
});
builder.Services.AddSingleton<PaymentRepository>();
builder.Services.AddHttpClient("account", client =>
{
    var baseUrl = builder.Configuration["Services:AccountService"] ?? "http://localhost:5001";
    client.BaseAddress = new Uri(baseUrl);
});
builder.Services.AddHttpClient("email", client =>
{
    var baseUrl = builder.Configuration["Services:EmailService"] ?? "http://localhost:5004";
    client.BaseAddress = new Uri(baseUrl);
});

var app = builder.Build();
app.UseSwagger();
app.UseSwaggerUI();
app.UseCors();

app.MapGet("/api/payments", (PaymentRepository repo) => Results.Ok(repo.GetAll()));

app.MapPost("/api/payments/account-renewal", async (AccountRenewalPaymentRequest request, PaymentRepository repo, IHttpClientFactory clientFactory) =>
{
    var payment = new Payment(
        Guid.NewGuid(),
        request.AccountId,
        request.Email,
        request.FullName,
        "ACCOUNT_RENEWAL",
        request.Amount,
        DateTime.UtcNow,
        "SUCCESS",
        $"Renew {request.Months} month(s)");

    repo.Add(payment);

    var accountClient = clientFactory.CreateClient("account");
    var accountResponse = await accountClient.PostAsJsonAsync($"/api/accounts/{request.AccountId}/renew", new { request.Months });
    if (!accountResponse.IsSuccessStatusCode)
    {
        return Results.BadRequest(new { message = "Cannot renew account because AccountService returned an error." });
    }

    var emailClient = clientFactory.CreateClient("email");
    await emailClient.PostAsJsonAsync("/api/emails/account-renewal", new
    {
        request.Email,
        request.FullName,
        request.Months
    });

    return Results.Ok(payment);
});

app.MapPost("/api/payments/event-registration", async (EventPaymentRequest request, PaymentRepository repo, IHttpClientFactory clientFactory) =>
{
    var payment = new Payment(
        Guid.NewGuid(),
        request.AccountId,
        request.Email,
        request.FullName,
        "EVENT_PAYMENT",
        request.Amount,
        DateTime.UtcNow,
        "SUCCESS",
        $"Pay event: {request.EventName}");

    repo.Add(payment);

    var emailClient = clientFactory.CreateClient("email");
    await emailClient.PostAsJsonAsync("/api/emails/event-registration", new
    {
        request.Email,
        request.FullName,
        request.EventName,
        request.EventDate
    });

    return Results.Ok(payment);
});

app.Run();

record Payment(Guid Id, Guid AccountId, string Email, string FullName, string PaymentType, decimal Amount, DateTime PaidAt, string Status, string Description);
record AccountRenewalPaymentRequest(Guid AccountId, string Email, string FullName, int Months, decimal Amount);
record EventPaymentRequest(Guid AccountId, string Email, string FullName, string EventName, DateTime EventDate, decimal Amount);

sealed class PaymentRepository
{
    private readonly ConcurrentDictionary<Guid, Payment> _payments = new();
    public IEnumerable<Payment> GetAll() => _payments.Values.OrderByDescending(x => x.PaidAt);
    public void Add(Payment payment) => _payments[payment.Id] = payment;
}
''',
'backend/PaymentService/appsettings.json': r'''{
  "Logging": {
    "LogLevel": {
      "Default": "Information",
      "Microsoft.AspNetCore": "Warning"
    }
  },
  "Services": {
    "AccountService": "http://localhost:5001",
    "EmailService": "http://localhost:5004"
  },
  "AllowedHosts": "*"
}
''',
'backend/PaymentService/Properties/launchSettings.json': r'''{
  "$schema": "http://json.schemastore.org/launchsettings.json",
  "profiles": {
    "http": {
      "commandName": "Project",
      "launchBrowser": true,
      "applicationUrl": "http://localhost:5003",
      "environmentVariables": {
        "ASPNETCORE_ENVIRONMENT": "Development"
      }
    }
  }
}
''',
'backend/PaymentService/Dockerfile': r'''FROM mcr.microsoft.com/dotnet/sdk:10.0 AS build
WORKDIR /src
COPY . .
RUN dotnet publish PaymentService.csproj -c Release -o /app/publish

FROM mcr.microsoft.com/dotnet/aspnet:10.0
WORKDIR /app
COPY --from=build /app/publish .
EXPOSE 8080
ENV ASPNETCORE_URLS=http://+:8080
ENTRYPOINT ["dotnet", "PaymentService.dll"]
''',
'frontend/angular-micro-ui/package.json': r'''{
  "name": "angular-micro-ui",
  "version": "0.0.1",
  "private": true,
  "scripts": {
    "start": "ng serve --host 0.0.0.0 --port 4200",
    "build": "ng build"
  },
  "dependencies": {
    "@angular/animations": "^21.2.0",
    "@angular/common": "^21.2.0",
    "@angular/compiler": "^21.2.0",
    "@angular/core": "^21.2.0",
    "@angular/forms": "^21.2.0",
    "@angular/platform-browser": "^21.2.0",
    "@angular/platform-browser-dynamic": "^21.2.0",
    "@angular/router": "^21.2.0",
    "rxjs": "^7.8.0",
    "tslib": "^2.8.0",
    "zone.js": "^0.15.0"
  },
  "devDependencies": {
    "@angular-devkit/build-angular": "^21.2.0",
    "@angular/cli": "^21.2.0",
    "@angular/compiler-cli": "^21.2.0",
    "typescript": "^5.9.0"
  }
}
''',
'frontend/angular-micro-ui/angular.json': r'''{
  "$schema": "./node_modules/@angular/cli/lib/config/schema.json",
  "version": 1,
  "newProjectRoot": "projects",
  "projects": {
    "angular-micro-ui": {
      "projectType": "application",
      "root": "",
      "sourceRoot": "src",
      "prefix": "app",
      "architect": {
        "build": {
          "builder": "@angular/build:application",
          "options": {
            "browser": "src/main.ts",
            "tsConfig": "tsconfig.app.json",
            "assets": [{ "glob": "**/*", "input": "public" }],
            "styles": ["src/styles.css"]
          }
        },
        "serve": {
          "builder": "@angular/build:dev-server",
          "options": {
            "buildTarget": "angular-micro-ui:build"
          }
        }
      }
    }
  },
  "cli": {
    "analytics": false
  }
}
''',
'frontend/angular-micro-ui/tsconfig.json': r'''{
  "compileOnSave": false,
  "compilerOptions": {
    "baseUrl": "./",
    "outDir": "./dist/out-tsc",
    "strict": true,
    "noImplicitOverride": true,
    "noPropertyAccessFromIndexSignature": false,
    "noImplicitReturns": true,
    "noFallthroughCasesInSwitch": true,
    "skipLibCheck": true,
    "isolatedModules": true,
    "experimentalDecorators": true,
    "importHelpers": true,
    "target": "ES2022",
    "module": "ES2022",
    "useDefineForClassFields": false,
    "moduleResolution": "bundler",
    "lib": ["ES2022", "dom"]
  },
  "angularCompilerOptions": {
    "strictInjectionParameters": true,
    "strictInputAccessModifiers": true,
    "strictTemplates": true
  }
}
''',
'frontend/angular-micro-ui/tsconfig.app.json': r'''{
  "extends": "./tsconfig.json",
  "compilerOptions": {
    "outDir": "./out-tsc/app",
    "types": []
  },
  "files": ["src/main.ts"],
  "include": ["src/**/*.d.ts"]
}
''',
'frontend/angular-micro-ui/src/index.html': r'''<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8" />
    <title>Angular Micro UI</title>
    <base href="/" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
  </head>
  <body>
    <app-root></app-root>
  </body>
</html>
''',
'frontend/angular-micro-ui/src/main.ts': r'''import { bootstrapApplication } from '@angular/platform-browser';
import { provideHttpClient } from '@angular/common/http';
import { AppComponent } from './app/app.component';

bootstrapApplication(AppComponent, {
  providers: [provideHttpClient()]
}).catch(err => console.error(err));
''',
'frontend/angular-micro-ui/src/styles.css': r'''* { box-sizing: border-box; font-family: Arial, Helvetica, sans-serif; }
body { margin: 0; background: #f5f7fb; color: #1f2937; }
.container { max-width: 1200px; margin: 0 auto; padding: 24px; }
.grid { display: grid; gap: 16px; }
.grid-2 { grid-template-columns: repeat(auto-fit, minmax(320px, 1fr)); }
.card { background: white; padding: 16px; border-radius: 12px; box-shadow: 0 8px 30px rgba(0,0,0,0.06); }
h1, h2, h3 { margin-top: 0; }
label { display: block; font-weight: 600; margin-bottom: 6px; }
input, textarea, select, button { width: 100%; padding: 10px 12px; border-radius: 8px; border: 1px solid #d1d5db; }
button { background: #2563eb; color: white; font-weight: 600; cursor: pointer; border: none; }
button:hover { opacity: 0.92; }
.table { width: 100%; border-collapse: collapse; }
.table th, .table td { padding: 10px; border-bottom: 1px solid #e5e7eb; text-align: left; font-size: 14px; }
.small { font-size: 12px; color: #6b7280; }
.header { background: #111827; color: white; padding: 20px 24px; }
.badge { display: inline-block; padding: 4px 8px; border-radius: 999px; background: #e0e7ff; color: #3730a3; font-size: 12px; }
''',
'frontend/angular-micro-ui/src/app/models.ts': r'''export interface Account {
  id: string;
  fullName: string;
  email: string;
  phone: string;
  createdAt: string;
  expiredAt: string;
  isActive: boolean;
}

export interface EventItem {
  id: string;
  name: string;
  description: string;
  eventDate: string;
  fee: number;
}

export interface EventRegistration {
  id: string;
  accountId: string;
  fullName: string;
  email: string;
  eventId: string;
  eventName: string;
  registeredAt: string;
  isPaid: boolean;
}

export interface Payment {
  id: string;
  accountId: string;
  email: string;
  fullName: string;
  paymentType: string;
  amount: number;
  paidAt: string;
  status: string;
  description: string;
}
''',
'frontend/angular-micro-ui/src/app/api.service.ts': r'''import { Injectable, inject } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import { Account, EventItem, EventRegistration, Payment } from './models';

@Injectable({ providedIn: 'root' })
export class ApiService {
  private http = inject(HttpClient);

  private accountUrl = 'http://localhost:5001/api/accounts';
  private eventUrl = 'http://localhost:5002/api/events';
  private paymentUrl = 'http://localhost:5003/api/payments';

  getAccounts(): Observable<Account[]> {
    return this.http.get<Account[]>(this.accountUrl);
  }

  createAccount(payload: { fullName: string; email: string; phone: string }): Observable<Account> {
    return this.http.post<Account>(this.accountUrl, payload);
  }

  renewAccount(payload: { accountId: string; fullName: string; email: string; months: number; amount: number }) {
    return this.http.post(`${this.paymentUrl}/account-renewal`, payload);
  }

  getEvents(): Observable<EventItem[]> {
    return this.http.get<EventItem[]>(this.eventUrl);
  }

  createEvent(payload: { name: string; description: string; eventDate: string; fee: number }): Observable<EventItem> {
    return this.http.post<EventItem>(this.eventUrl, payload);
  }

  registerEvent(payload: { accountId: string; fullName: string; email: string; eventId: string }) {
    return this.http.post(`${this.eventUrl}/register`, payload);
  }

  getRegistrations(): Observable<EventRegistration[]> {
    return this.http.get<EventRegistration[]>(`${this.eventUrl}/registrations`);
  }

  payEvent(payload: { accountId: string; fullName: string; email: string; eventName: string; eventDate: string; amount: number }) {
    return this.http.post(`${this.paymentUrl}/event-registration`, payload);
  }

  getPayments(): Observable<Payment[]> {
    return this.http.get<Payment[]>(this.paymentUrl);
  }
}
''',
'frontend/angular-micro-ui/src/app/app.component.ts': r'''import { Component, inject } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';
import { ApiService } from './api.service';
import { Account, EventItem, EventRegistration, Payment } from './models';

@Component({
  selector: 'app-root',
  standalone: true,
  imports: [CommonModule, ReactiveFormsModule],
  templateUrl: './app.component.html'
})
export class AppComponent {
  private fb = inject(FormBuilder);
  private api = inject(ApiService);

  accounts: Account[] = [];
  events: EventItem[] = [];
  registrations: EventRegistration[] = [];
  payments: Payment[] = [];
  message = 'Ready';

  accountForm = this.fb.group({
    fullName: ['', Validators.required],
    email: ['', [Validators.required, Validators.email]],
    phone: ['', Validators.required]
  });

  eventForm = this.fb.group({
    name: ['', Validators.required],
    description: ['', Validators.required],
    eventDate: ['', Validators.required],
    fee: [0, Validators.required]
  });

  registerForm = this.fb.group({
    accountId: ['', Validators.required],
    eventId: ['', Validators.required]
  });

  renewForm = this.fb.group({
    accountId: ['', Validators.required],
    months: [1, Validators.required],
    amount: [100000, Validators.required]
  });

  payEventForm = this.fb.group({
    accountId: ['', Validators.required],
    eventId: ['', Validators.required]
  });

  constructor() {
    this.loadAll();
  }

  loadAll() {
    this.api.getAccounts().subscribe(x => this.accounts = x);
    this.api.getEvents().subscribe(x => this.events = x);
    this.api.getRegistrations().subscribe(x => this.registrations = x);
    this.api.getPayments().subscribe(x => this.payments = x);
  }

  createAccount() {
    if (this.accountForm.invalid) return;
    this.api.createAccount(this.accountForm.getRawValue() as any).subscribe(_ => {
      this.message = 'Tạo account thành công';
      this.accountForm.reset();
      this.loadAll();
    });
  }

  createEvent() {
    if (this.eventForm.invalid) return;
    this.api.createEvent(this.eventForm.getRawValue() as any).subscribe(_ => {
      this.message = 'Tạo event thành công';
      this.eventForm.reset({ fee: 0 });
      this.loadAll();
    });
  }

  registerEvent() {
    if (this.registerForm.invalid) return;
    const account = this.accounts.find(x => x.id === this.registerForm.value.accountId);
    if (!account) return;

    this.api.registerEvent({
      accountId: account.id,
      fullName: account.fullName,
      email: account.email,
      eventId: this.registerForm.value.eventId!
    }).subscribe(_ => {
      this.message = 'Đăng ký event thành công, EmailService đã được gọi';
      this.loadAll();
    });
  }

  renewAccount() {
    if (this.renewForm.invalid) return;
    const account = this.accounts.find(x => x.id === this.renewForm.value.accountId);
    if (!account) return;

    this.api.renewAccount({
      accountId: account.id,
      fullName: account.fullName,
      email: account.email,
      months: Number(this.renewForm.value.months),
      amount: Number(this.renewForm.value.amount)
    }).subscribe(_ => {
      this.message = 'Gia hạn account thành công';
      this.loadAll();
    });
  }

  payEvent() {
    if (this.payEventForm.invalid) return;
    const account = this.accounts.find(x => x.id === this.payEventForm.value.accountId);
    const event = this.events.find(x => x.id === this.payEventForm.value.eventId);
    if (!account || !event) return;

    this.api.payEvent({
      accountId: account.id,
      fullName: account.fullName,
      email: account.email,
      eventName: event.name,
      eventDate: event.eventDate,
      amount: event.fee
    }).subscribe(_ => {
      this.message = 'Thanh toán event thành công';
      this.loadAll();
    });
  }
}
''',
'frontend/angular-micro-ui/src/app/app.component.html': r'''<div class="header">
  <h1>Angular + .NET Microservices Demo</h1>
  <div class="small">AccountService · EventService · PaymentService · EmailService</div>
</div>

<div class="container grid">
  <div class="card">
    <strong>Trạng thái:</strong> {{ message }}
  </div>

  <div class="grid grid-2">
    <div class="card">
      <h2>Tạo Account</h2>
      <div class="grid">
        <div>
          <label>Họ tên</label>
          <input [formControl]="$any(accountForm.controls.fullName)" />
        </div>
        <div>
          <label>Email</label>
          <input [formControl]="$any(accountForm.controls.email)" />
        </div>
        <div>
          <label>Số điện thoại</label>
          <input [formControl]="$any(accountForm.controls.phone)" />
        </div>
        <button (click)="createAccount()">Tạo account</button>
      </div>
    </div>

    <div class="card">
      <h2>Tạo Event</h2>
      <div class="grid">
        <div>
          <label>Tên event</label>
          <input [formControl]="$any(eventForm.controls.name)" />
        </div>
        <div>
          <label>Mô tả</label>
          <textarea [formControl]="$any(eventForm.controls.description)"></textarea>
        </div>
        <div>
          <label>Ngày event</label>
          <input type="datetime-local" [formControl]="$any(eventForm.controls.eventDate)" />
        </div>
        <div>
          <label>Phí tham gia</label>
          <input type="number" [formControl]="$any(eventForm.controls.fee)" />
        </div>
        <button (click)="createEvent()">Tạo event</button>
      </div>
    </div>
  </div>

  <div class="grid grid-2">
    <div class="card">
      <h2>Đăng ký Event</h2>
      <div class="grid">
        <div>
          <label>Chọn account</label>
          <select [formControl]="$any(registerForm.controls.accountId)">
            <option value="">-- Chọn account --</option>
            @for (account of accounts; track account.id) {
              <option [value]="account.id">{{ account.fullName }} - {{ account.email }}</option>
            }
          </select>
        </div>
        <div>
          <label>Chọn event</label>
          <select [formControl]="$any(registerForm.controls.eventId)">
            <option value="">-- Chọn event --</option>
            @for (event of events; track event.id) {
              <option [value]="event.id">{{ event.name }}</option>
            }
          </select>
        </div>
        <button (click)="registerEvent()">Đăng ký event</button>
      </div>
    </div>

    <div class="card">
      <h2>Gia hạn Account</h2>
      <div class="grid">
        <div>
          <label>Chọn account</label>
          <select [formControl]="$any(renewForm.controls.accountId)">
            <option value="">-- Chọn account --</option>
            @for (account of accounts; track account.id) {
              <option [value]="account.id">{{ account.fullName }}</option>
            }
          </select>
        </div>
        <div>
          <label>Số tháng</label>
          <input type="number" [formControl]="$any(renewForm.controls.months)" />
        </div>
        <div>
          <label>Số tiền</label>
          <input type="number" [formControl]="$any(renewForm.controls.amount)" />
        </div>
        <button (click)="renewAccount()">Thanh toán gia hạn</button>
      </div>
    </div>
  </div>

  <div class="card">
    <h2>Thanh toán tham gia Event</h2>
    <div class="grid grid-2">
      <div>
        <label>Chọn account</label>
        <select [formControl]="$any(payEventForm.controls.accountId)">
          <option value="">-- Chọn account --</option>
          @for (account of accounts; track account.id) {
            <option [value]="account.id">{{ account.fullName }}</option>
          }
        </select>
      </div>
      <div>
        <label>Chọn event</label>
        <select [formControl]="$any(payEventForm.controls.eventId)">
          <option value="">-- Chọn event --</option>
          @for (event of events; track event.id) {
            <option [value]="event.id">{{ event.name }} - {{ event.fee | number }} VND</option>
          }
        </select>
      </div>
    </div>
    <div style="margin-top: 12px;">
      <button (click)="payEvent()">Thanh toán event</button>
    </div>
  </div>

  <div class="grid grid-2">
    <div class="card">
      <h2>Danh sách Account</h2>
      <table class="table">
        <thead>
          <tr><th>Họ tên</th><th>Email</th><th>Hết hạn</th></tr>
        </thead>
        <tbody>
          @for (account of accounts; track account.id) {
            <tr>
              <td>{{ account.fullName }}</td>
              <td>{{ account.email }}</td>
              <td>{{ account.expiredAt | date:'dd/MM/yyyy HH:mm' }}</td>
            </tr>
          }
        </tbody>
      </table>
    </div>

    <div class="card">
      <h2>Danh sách Event</h2>
      <table class="table">
        <thead>
          <tr><th>Tên</th><th>Ngày</th><th>Phí</th></tr>
        </thead>
        <tbody>
          @for (event of events; track event.id) {
            <tr>
              <td>{{ event.name }}</td>
              <td>{{ event.eventDate | date:'dd/MM/yyyy HH:mm' }}</td>
              <td>{{ event.fee | number }} VND</td>
            </tr>
          }
        </tbody>
      </table>
    </div>
  </div>

  <div class="grid grid-2">
    <div class="card">
      <h2>Lịch sử đăng ký event</h2>
      <table class="table">
        <thead>
          <tr><th>Account</th><th>Event</th><th>Thời gian</th></tr>
        </thead>
        <tbody>
          @for (item of registrations; track item.id) {
            <tr>
              <td>{{ item.fullName }}</td>
              <td>{{ item.eventName }}</td>
              <td>{{ item.registeredAt | date:'dd/MM/yyyy HH:mm' }}</td>
            </tr>
          }
        </tbody>
      </table>
    </div>

    <div class="card">
      <h2>Lịch sử payment</h2>
      <table class="table">
        <thead>
          <tr><th>Loại</th><th>Account</th><th>Số tiền</th></tr>
        </thead>
        <tbody>
          @for (item of payments; track item.id) {
            <tr>
              <td><span class="badge">{{ item.paymentType }}</span></td>
              <td>{{ item.fullName }}</td>
              <td>{{ item.amount | number }} VND</td>
            </tr>
          }
        </tbody>
      </table>
    </div>
  </div>
</div>
''',
'frontend/angular-micro-ui/Dockerfile': r'''FROM node:22-alpine AS build
WORKDIR /app
COPY package.json ./
RUN npm install
COPY . .
RUN npm run build

FROM nginx:alpine
COPY --from=build /app/dist/angular-micro-ui/browser /usr/share/nginx/html
EXPOSE 80
'''
}

for rel, content in files.items():
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding='utf-8')
print(f"Wrote {len(files)} files")
