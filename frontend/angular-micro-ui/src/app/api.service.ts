import { Injectable, inject } from '@angular/core';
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
