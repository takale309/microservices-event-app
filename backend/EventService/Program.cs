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
builder.Services.AddSingleton<EventRepository>();
builder.Services.AddHttpClient("email", client =>
{
    var emailBaseUrl = builder.Configuration["Services:EmailService"] ?? "http://localhost:5004";
    client.BaseAddress = new Uri(emailBaseUrl);
});

var app = builder.Build();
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
