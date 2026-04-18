var builder = WebApplication.CreateBuilder(args);

builder.Services.AddEndpointsApiExplorer();
builder.Services.AddCors(options =>
{
    options.AddDefaultPolicy(policy => policy
        .AllowAnyHeader()
        .AllowAnyMethod()
        .AllowAnyOrigin());
});

var app = builder.Build();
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
