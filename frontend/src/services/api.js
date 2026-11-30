const BASE =
  import.meta.env.VITE_API_BASE_URL ||
  "http://localhost:8000/api/v1";

async function request(path, options = {}) {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), 150000);

  try {
    const response = await fetch(`${BASE}${path}`, {
      ...options,
      headers: {
        "Content-Type": "application/json",
        ...options.headers,
      },
      signal: controller.signal,
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(
        typeof data.detail === "string"
          ? data.detail
          : "Request failed"
      );
    }

    return data;
  } catch (error) {
    if (error.name === "AbortError") {
      throw new Error(
        "Request timed out. Check the ledger before retrying."
      );
    }
    throw error;
  } finally {
    clearTimeout(timer);
  }
}

export const api = {
  getCustomers: () => request("/customers"),

  getTransactions: () => request("/transactions"),

  getBalance: (id) =>
    request(`/customers/${id}/balance`),

  createCustomer: (name) =>
    request("/customers", {
      method: "POST",
      body: JSON.stringify({ name }),
    }),

  sendMessage: (sessionId, transcript) =>
    request("/conversation/message", {
      method: "POST",
      body: JSON.stringify({
        session_id: sessionId,
        transcript,
      }),
    }),
};
