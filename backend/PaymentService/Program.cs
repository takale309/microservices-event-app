using System.Collections.Concurrent;

var builder = WebApplication.CreateBuilder(args);

builder.Services.AddEndpointsApiExplorer();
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
