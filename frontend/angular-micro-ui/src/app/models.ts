export interface Account {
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
