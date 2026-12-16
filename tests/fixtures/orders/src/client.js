export function cancellationNotice(event) {
  return event.kind === 'cancelled' ? `Order ${event.order_id} cancelled` : null;
}
