import { Component, inject } from '@angular/core';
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
