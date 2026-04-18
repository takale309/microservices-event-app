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
builder.Services.AddSingleton<AccountRepository>();

var app = builder.Build();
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
