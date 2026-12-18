const BASE = import.meta.env.VITE_API_BASE_URL ?? "/api";

function authHeaders(token: string): Record<string, string> {
  return { Authorization: `Bearer ${token}` };
}

async function jsonFetch<T>(url: string, token?: string, init?: RequestInit): Promise<T> {
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    ...(token ? authHeaders(token) : {}),
  };
  const r = await fetch(`${BASE}${url}`, { ...init, headers });
  if (r.ok) return r.json() as Promise<T>;
  if (r.status === 401 && token) {
    localStorage.removeItem("yaz_token");
    window.location.reload();
    throw new Error("Sesión expirada. Inicia sesión de nuevo.");
  }
  let detail = `${url} → ${r.status}`;
  try {
    const data = await r.json();
    if (typeof data?.detail === "string") detail = data.detail;
    else if (Array.isArray(data?.detail)) detail = data.detail[0]?.msg ?? detail;
  } catch {
    /* ignore */
  }
  throw new Error(detail);
}

export type Health = {
  status: string;
  app: string;
  version: string;
  env: string;
  ai_provider: string;
  autonomy_mode: string;
};

export const getHealth = () => jsonFetch<Health>("/health");

export type Summary = {
  products_analyzed: number;
  affiliate_links: number;
  conversions: number;
  commission_pending: number;
  commission_approved: number;
  tasks_queued: number;
};

export const getSummary = (token: string) => jsonFetch<Summary>("/dashboard/summary", token);

export type Account = { id: string; platform: string; status: string };

export const listAccounts = (token: string) => jsonFetch<Account[]>("/accounts", token);

export const getMercadoLibreOAuthStatus = (token: string) =>
  jsonFetch<{ configured: boolean }>("/oauth/mercadolibre/status", token);

export const startMercadoLibreOAuth = (token: string) =>
  jsonFetch<{ authorization_url: string }>("/oauth/mercadolibre/authorize", token);

export async function connectAccount(
  token: string,
  platform: string,
  credentials: Record<string, string>
): Promise<{ id: string; platform: string; status: string; note?: string }> {
  return jsonFetch("/accounts", token, {
    method: "POST",
    body: JSON.stringify({ platform, external_id: "", credentials }),
  });
}

export type InboxItem = {
  id: string;
  platform: string;
  title: string;
  score: number;
  affiliate_url: string;
};

export const listInbox = (token: string) => jsonFetch<InboxItem[]>("/research/inbox", token);

export type Me = { id: string; email: string; role: string };

export const getMe = (token: string) => jsonFetch<Me>("/auth/me", token);

export async function register(email: string, password: string): Promise<string> {
  const data = await jsonFetch<{ access_token: string }>("/auth/register", undefined, {
    method: "POST",
    body: JSON.stringify({ email, password }),
  });
  return data.access_token;
}

export async function login(email: string, password: string): Promise<string> {
  const data = await jsonFetch<{ access_token: string }>("/auth/login", undefined, {
    method: "POST",
    body: JSON.stringify({ email, password }),
  });
  return data.access_token;
}

export type ResearchResult = { selected: number; discarded: number; source: string };

export function runResearch(token: string, minScore = 50): Promise<ResearchResult> {
  return jsonFetch<ResearchResult>("/research/run", token, {
    method: "POST",
    body: JSON.stringify({
      source: "test",
      min_score: minScore,
      candidates: [
        {
          platform: "test",
          title: "Curso de Robot",
          demand: 0.9,
          commission: 0.8,
          conversion: 0.7,
          competition: 0.6,
          quality: 0.8,
          risk: 0.9,
        },
      ],
    }),
  });
}

export type CreativeResult = { id: string; content: string; disclosure: string; llm_note: string };

export function generateCreative(token: string): Promise<CreativeResult> {
  return jsonFetch<CreativeResult>("/creative/generate", token, {
    method: "POST",
    body: JSON.stringify({ product: { title: "Curso de Robot" }, platform: "tiktok" }),
  });
}

export type PublishResult = { id: string; channel: string; mode: string; package: string; note: string };

export function preparePost(token: string): Promise<PublishResult> {
  return jsonFetch<PublishResult>("/publish/prepare", token, {
    method: "POST",
    body: JSON.stringify({
      channel: "tiktok",
      content: "¡Mira este curso!",
      affiliate_url: "https://hotmart.net/ejemplo",
    }),
  });
}

export type Automation = { id: string; name: string; mode: string; enabled: boolean };

export async function listAutomations(token: string): Promise<{ automations: Automation[]; killed: boolean }> {
  return jsonFetch("/automation", token);
}

export async function createAutomation(token: string, intervalMinutes = 60): Promise<Automation> {
  return jsonFetch("/automation", token, {
    method: "POST",
    body: JSON.stringify({
      name: "Robot de afiliados",
      mode: "supervised",
      rules: { interval_minutes: intervalMinutes, min_score: 50 },
    }),
  });
}

export async function toggleAutomation(token: string, id: string, enabled: boolean): Promise<{ ok: boolean }> {
  return jsonFetch(`/automation/${id}`, token, {
    method: "PATCH",
    body: JSON.stringify({ enabled }),
  });
}

export async function runTick(token: string): Promise<{ ran: number }> {
  return jsonFetch("/automation/tick", token, { method: "POST" });
}

export async function generateRealLinks(
  token: string,
): Promise<{ created: number; note?: string; campaign?: string }> {
  return jsonFetch("/research/real-links", token, { method: "POST" });
}

export type LiveItem = {
  id: string;
  platform?: string;
  title: string;
  price: number;
  currency_id?: string;
  url: string;
  sold_quantity: number | null;
  score: number;
  status?: string;
};

export async function searchLive(
  token: string,
  q: string,
  limit = 10
): Promise<{ query: string; source: string; count: number; items: LiveItem[] }> {
  return jsonFetch(`/research/search-live?q=${encodeURIComponent(q)}&limit=${limit}`, token, {
    method: "POST",
  });
}

export type PetCategory = "perros" | "gatos";

export type PetCatalogInput = {
  name: string;
  category: PetCategory;
  supplier: string;
  supplier_cost_clp: number;
  supplier_shipping_clp: number | null;
  stock: number | null;
  dispatch_days: number | null;
  source_url: string;
};

export type PetCatalogItem = PetCatalogInput & {
  id: string;
  imported_at: string | null;
};

export type PetCompareInput = PetCatalogInput & {
  query: string;
  sale_price_clp: number | null;
  marketplace_fee_pct: number;
  return_reserve_pct: number;
  advertising_cost_clp: number;
};

export type PetCompetitor = {
  platform: string;
  external_code: string;
  title: string;
  url: string;
  price: number | null;
  currency_id: string;
  sold_quantity: number | null;
  available_quantity: number | null;
  condition: string;
  thumbnail: string;
};

export type PetEconomics = {
  sale_price_clp: number | null;
  price_basis: string;
  supplier_cost_clp: number;
  supplier_shipping_clp: number | null;
  advertising_cost_clp: number;
  marketplace_fee_pct: number;
  return_reserve_pct: number;
  marketplace_fee_clp: number | null;
  return_reserve_clp: number | null;
  total_cost_clp: number | null;
  estimated_profit_clp: number | null;
  estimated_margin_pct: number | null;
  break_even_price_clp: number | null;
  note: string;
};

export type PetCompareResult = {
  product_name: string;
  category: PetCategory;
  query: string;
  supplier: string;
  supplier_stock: number | null;
  dispatch_days: number | null;
  market_source: string;
  market_checked_at: string;
  competitor_count: number;
  median_competitor_price_clp: number | null;
  economics: PetEconomics;
  missing_data: string[];
  competitors: PetCompetitor[];
  disclaimer: string;
};

export const listPetCatalog = (token: string) =>
  jsonFetch<PetCatalogItem[]>("/research/pet-catalog", token);

export async function importPetCatalog(token: string, items: PetCatalogInput[]) {
  return jsonFetch<{ count: number; items: PetCatalogItem[] }>("/research/pet-catalog/import", token, {
    method: "POST",
    body: JSON.stringify({ items }),
  });
}

export const deletePetCatalogItem = (token: string, id: string) =>
  jsonFetch<{ ok: boolean }>(`/research/pet-catalog/${encodeURIComponent(id)}`, token, {
    method: "DELETE",
  });

export const comparePetProduct = (token: string, payload: PetCompareInput) =>
  jsonFetch<PetCompareResult>("/research/pet-compare", token, {
    method: "POST",
    body: JSON.stringify(payload),
  });

export type FilterRules = {
  min_price: number;
  max_price: number;
  min_sold: number;
  min_score: number;
  commission_min: number;
  commission_max: number;
  require_verifiable: boolean;
};

export const getFilter = (token: string) => jsonFetch<FilterRules>("/filter", token);

export const saveFilter = (token: string, rules: Partial<FilterRules>) =>
  jsonFetch<FilterRules>("/filter", token, { method: "PUT", body: JSON.stringify(rules) });