export async function reserveStock(sku: string, qty: number) {
  const res = await fetch(`${process.env.INVENTORY_URL}/v1/reservations`, {
    method: "POST",
    headers: { "content-type": "application/json" },
    body: JSON.stringify({ sku, qty }),
  });
  return res.json();
}
