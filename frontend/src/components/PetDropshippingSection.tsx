import { useEffect, useState } from "react";
import {
  comparePetProduct,
  deletePetCatalogItem,
  importPetCatalog,
  listPetCatalog,
  type PetCatalogInput,
  type PetCatalogItem,
  type PetCategory,
  type PetCompareInput,
  type PetCompareResult,
} from "../lib/api";

type FormState = {
  name: string;
  category: PetCategory;
  supplier: string;
  supplier_cost_clp: string;
  supplier_shipping_clp: string;
  stock: string;
  dispatch_days: string;
  source_url: string;
  query: string;
  sale_price_clp: string;
  marketplace_fee_pct: string;
  return_reserve_pct: string;
  advertising_cost_clp: string;
};

const initialForm: FormState = {
  name: "",
  category: "gatos",
  supplier: "Dropi",
  supplier_cost_clp: "",
  supplier_shipping_clp: "",
  stock: "",
  dispatch_days: "",
  source_url: "",
  query: "",
  sale_price_clp: "",
  marketplace_fee_pct: "0",
  return_reserve_pct: "0",
  advertising_cost_clp: "0",
};

const money = new Intl.NumberFormat("es-CL", {
  style: "currency",
  currency: "CLP",
  maximumFractionDigits: 0,
});
const formatClp = (value: number | null | undefined) =>
  value == null || !Number.isFinite(value) ? "Sin dato" : money.format(value);

function normalizeHeader(value: string): string {
  return value
    .trim()
    .toLocaleLowerCase("es-CL")
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .replace(/[^a-z0-9]+/g, "_")
    .replace(/^_|_$/g, "");
}

function parseCsv(text: string): string[][] {
  const rows: string[][] = [];
  let commaCount = 0;
  let semicolonCount = 0;
  let inHeaderQuotes = false;
  const firstLine = text.split(/\r?\n/, 1)[0] ?? "";
  for (let i = 0; i < firstLine.length; i += 1) {
    if (firstLine[i] === '"') inHeaderQuotes = !inHeaderQuotes;
    if (!inHeaderQuotes && firstLine[i] === ",") commaCount += 1;
    if (!inHeaderQuotes && firstLine[i] === ";") semicolonCount += 1;
  }
  const delimiter = semicolonCount > commaCount ? ";" : ",";
  let row: string[] = [];
  let cell = "";
  let quoted = false;
  for (let i = 0; i < text.length; i += 1) {
    const char = text[i];
    if (char === '"') {
      if (quoted && text[i + 1] === '"') {
        cell += '"';
        i += 1;
      } else {
        quoted = !quoted;
      }
    } else if (char === delimiter && !quoted) {
      row.push(cell.trim());
      cell = "";
    } else if ((char === "\n" || char === "\r") && !quoted) {
      if (char === "\r" && text[i + 1] === "\n") i += 1;
      row.push(cell.trim());
      if (row.some((part) => part !== "")) rows.push(row);
      row = [];
      cell = "";
    } else {
      cell += char;
    }
  }
  row.push(cell.trim());
  if (row.some((part) => part !== "")) rows.push(row);
  return rows;
}

function parseClp(value: string): number | null {
  let clean = value.trim().replace(/[^0-9,.-]/g, "");
  if (!clean) return null;
  const comma = clean.lastIndexOf(",");
  const dot = clean.lastIndexOf(".");
  if (comma >= 0 && dot >= 0) {
    if (comma > dot && clean.length - comma <= 3) {
      clean = clean.replace(/\./g, "").replace(",", ".");
    } else {
      clean = clean.replace(/,/g, "");
    }
  } else if (comma >= 0) {
    clean = clean.length - comma <= 3 ? clean.replace(",", ".") : clean.replace(/,/g, "");
  } else if (dot >= 0 && clean.length - dot > 3) {
    clean = clean.replace(/\./g, "");
  }
  const parsed = Number(clean);
  return Number.isFinite(parsed) ? Math.round(parsed) : null;
}

function parseOptionalInt(value: string): number | null {
  if (!value.trim()) return null;
  const n = Number(value.trim());
  return Number.isInteger(n) && n >= 0 ? n : null;
}

function parsePercent(value: string): number | null {
  if (!value.trim()) return 0;
  const parsed = Number(value.trim().replace(",", "."));
  return Number.isFinite(parsed) && parsed >= 0 && parsed <= 100 ? parsed : null;
}

function normalizeCategory(value: string): PetCategory | null {
  const category = normalizeHeader(value);
  if (category.includes("perro") || category.includes("dog")) return "perros";
  if (category.includes("gato") || category.includes("cat")) return "gatos";
  return null;
}

function columnIndex(headers: string[], aliases: string[]): number {
  return headers.findIndex((header) => aliases.includes(header));
}

function catalogFromCsv(text: string): PetCatalogInput[] {
  const table = parseCsv(text);
  if (table.length < 2) throw new Error("El CSV no tiene filas de productos.");
  const headers = table[0].map(normalizeHeader);
  const nameAt = columnIndex(headers, ["name", "nombre", "producto", "product_name"]);
  const categoryAt = columnIndex(headers, ["category", "categoria", "tipo"]);
  const costAt = columnIndex(headers, ["supplier_cost_clp", "costo_clp", "costo", "precio_proveedor", "precio_dropshipping", "price"]);
  const shippingAt = columnIndex(headers, ["supplier_shipping_clp", "envio_clp", "envio", "despacho", "costo_envio"]);
  const stockAt = columnIndex(headers, ["stock", "inventario", "disponible", "quantity"]);
  const daysAt = columnIndex(headers, ["dispatch_days", "dias_despacho", "dias_de_despacho", "plazo_dias"]);
  const urlAt = columnIndex(headers, ["source_url", "url", "link", "enlace"]);
  const supplierAt = columnIndex(headers, ["supplier", "proveedor"]);
  if (nameAt < 0 || categoryAt < 0 || costAt < 0) {
    throw new Error("El CSV debe incluir columnas para nombre, categoría (perros/gatos) y costo CLP. Usa la plantilla de ejemplo.");
  }

  const items: PetCatalogInput[] = [];
  const skipped: number[] = [];
  for (let index = 1; index < table.length; index += 1) {
    const row = table[index];
    const name = row[nameAt]?.trim() ?? "";
    const category = normalizeCategory(row[categoryAt] ?? "");
    const cost = parseClp(row[costAt] ?? "");
    if (!name || !category || cost == null || cost < 0) {
      skipped.push(index + 1);
      continue;
    }
    const shippingText = shippingAt >= 0 ? row[shippingAt] ?? "" : "";
    const stockText = stockAt >= 0 ? row[stockAt] ?? "" : "";
    const daysText = daysAt >= 0 ? row[daysAt] ?? "" : "";
    const shipping = shippingText.trim() ? parseClp(shippingText) : null;
    const stock = parseOptionalInt(stockText);
    const days = parseOptionalInt(daysText);
    if (
      (shippingText.trim() && (shipping == null || shipping < 0)) ||
      (stockText.trim() && stock == null) ||
      (daysText.trim() && (days == null || days > 365))
    ) {
      skipped.push(index + 1);
      continue;
    }
    items.push({
      name,
      category,
      supplier: supplierAt >= 0 && row[supplierAt]?.trim() ? row[supplierAt].trim() : "Dropi",
      supplier_cost_clp: cost,
      supplier_shipping_clp: shipping,
      stock,
      dispatch_days: days,
      source_url: urlAt >= 0 ? row[urlAt]?.trim() ?? "" : "",
    });
  }
  if (!items.length) throw new Error("No encontré filas válidas. Revisa nombre, categoría y costo.");
  if (items.length > 500) throw new Error("Importa máximo 500 productos por archivo.");
  if (skipped.length) {
    throw new Error(`No importé el archivo porque hay filas inválidas: ${skipped.slice(0, 8).join(", ")}${skipped.length > 8 ? "…" : ""}. Corrígelas y vuelve a importar.`);
  }
  return items;
}

function Field({
  label,
  value,
  onChange,
  placeholder,
  type = "text",
  min,
  max,
  step,
}: {
  label: string;
  value: string;
  onChange: (value: string) => void;
  placeholder?: string;
  type?: string;
  min?: string;
  max?: string;
  step?: string;
}) {
  return (
    <label className="block text-sm text-gold-200/70">
      {label}
      <input
        type={type}
        min={min}
        max={max}
        step={step}
        value={value}
        onChange={(event) => onChange(event.target.value)}
        placeholder={placeholder}
        className="mt-1 w-full rounded-xl border border-gold-500/20 bg-ink-700/60 px-3 py-2.5 text-sm text-gold-50 outline-none focus:border-gold-400"
      />
    </label>
  );
}

function StatCard({ label, value, detail }: { label: string; value: string; detail?: string }) {
  return (
    <div className="rounded-xl border border-gold-500/15 bg-ink-900/60 p-4">
      <p className="text-[11px] uppercase tracking-widest text-gold-300/60">{label}</p>
      <p className="mt-2 text-xl font-semibold text-gold-100">{value}</p>
      {detail && <p className="mt-1 text-xs text-gold-200/50">{detail}</p>}
    </div>
  );
}

export default function PetDropshippingSection({ token }: { token: string }) {
  const [form, setForm] = useState<FormState>(initialForm);
  const [catalog, setCatalog] = useState<PetCatalogItem[]>([]);
  const [result, setResult] = useState<PetCompareResult | null>(null);
  const [busy, setBusy] = useState(false);
  const [loadingCatalog, setLoadingCatalog] = useState(true);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  const set = (key: keyof FormState, value: string) =>
    setForm((current) => ({ ...current, [key]: value }));

  function upsertCatalog(items: PetCatalogItem[]) {
    setCatalog((current) => {
      const byId = new Map(current.map((item) => [item.id, item]));
      for (const item of items) byId.set(item.id, item);
      return Array.from(byId.values());
    });
  }

  useEffect(() => {
    listPetCatalog(token)
      .then(setCatalog)
      .catch((reason) => setError(String(reason)))
      .finally(() => setLoadingCatalog(false));
  }, [token]);

  function chooseCatalogItem(item: PetCatalogItem) {
    setForm((current) => ({
      ...current,
      name: item.name,
      category: item.category,
      supplier: item.supplier,
      supplier_cost_clp: String(item.supplier_cost_clp),
      supplier_shipping_clp: item.supplier_shipping_clp == null ? "" : String(item.supplier_shipping_clp),
      stock: item.stock == null ? "" : String(item.stock),
      dispatch_days: item.dispatch_days == null ? "" : String(item.dispatch_days),
      source_url: item.source_url,
      query: item.name,
    }));
    setResult(null);
    setMessage(`Cargué “${item.name}”. Revisa los datos antes de comparar.`);
    setError("");
  }

  async function handleCsv(file?: File) {
    if (!file) return;
    setError("");
    setMessage("");
    if (file.size > 5 * 1024 * 1024) {
      setError("El CSV debe pesar menos de 5 MB.");
      return;
    }
    try {
      const rows = catalogFromCsv(await file.text());
      const saved = await importPetCatalog(token, rows);
      upsertCatalog(saved.items);
      setMessage(`Importé o actualicé ${saved.count} producto(s). La ficha viene del CSV; confirma stock y despacho con el proveedor.`);
    } catch (reason) {
      setError(String(reason));
    }
  }

  async function removeCatalogItem(item: PetCatalogItem) {
    if (!window.confirm(`¿Quitar “${item.name}” del catálogo importado?`)) return;
    try {
      await deletePetCatalogItem(token, item.id);
      setCatalog((current) => current.filter((row) => row.id !== item.id));
      setMessage("Producto quitado del catálogo importado.");
    } catch (reason) {
      setError(String(reason));
    }
  }

  async function saveManualProduct() {
    setError("");
    setMessage("");
    const cost = parseClp(form.supplier_cost_clp);
    const shipping = form.supplier_shipping_clp.trim() ? parseClp(form.supplier_shipping_clp) : null;
    if (!form.name.trim() || cost == null || cost < 0) {
      setError("Para guardar, escribe el nombre y el costo del producto.");
      return;
    }
    if (form.supplier_shipping_clp.trim() && (shipping == null || shipping < 0)) {
      setError("Revisa el costo de despacho: debe ser un número positivo en CLP.");
      return;
    }
    const stock = parseOptionalInt(form.stock);
    const dispatchDays = parseOptionalInt(form.dispatch_days);
    if (form.stock.trim() && stock == null) {
      setError("El stock debe ser un entero igual o mayor que cero.");
      return;
    }
    if (form.dispatch_days.trim() && (dispatchDays == null || dispatchDays > 365)) {
      setError("Los días de despacho deben ser un entero entre 0 y 365.");
      return;
    }
    const item: PetCatalogInput = {
      name: form.name.trim(),
      category: form.category,
      supplier: form.supplier.trim() || "Dropi",
      supplier_cost_clp: cost,
      supplier_shipping_clp: shipping,
      stock,
      dispatch_days: dispatchDays,
      source_url: form.source_url.trim(),
    };
    setBusy(true);
    try {
      const saved = await importPetCatalog(token, [item]);
      upsertCatalog(saved.items);
      setMessage("Ficha guardada en tu catálogo local.");
    } catch (reason) {
      setError(String(reason));
    } finally {
      setBusy(false);
    }
  }

  async function compare() {
    setError("");
    setMessage("");
    setResult(null);
    const cost = parseClp(form.supplier_cost_clp);
    const shipping = form.supplier_shipping_clp.trim() ? parseClp(form.supplier_shipping_clp) : null;
    if (!form.name.trim()) {
      setError("Escribe el nombre del producto.");
      return;
    }
    if (cost == null || cost < 0) {
      setError("Ingresa el costo del producto en pesos chilenos.");
      return;
    }
    if (form.supplier_shipping_clp.trim() && (shipping == null || shipping < 0)) {
      setError("Revisa el costo de despacho: debe ser un número positivo en CLP.");
      return;
    }
    const stock = parseOptionalInt(form.stock);
    const dispatchDays = parseOptionalInt(form.dispatch_days);
    if (form.stock.trim() && stock == null) {
      setError("El stock debe ser un entero igual o mayor que cero.");
      return;
    }
    if (form.dispatch_days.trim() && (dispatchDays == null || dispatchDays > 365)) {
      setError("Los días de despacho deben ser un entero entre 0 y 365.");
      return;
    }
    const sale = form.sale_price_clp.trim() ? parseClp(form.sale_price_clp) : null;
    const ads = form.advertising_cost_clp.trim() ? parseClp(form.advertising_cost_clp) : 0;
    const feePct = parsePercent(form.marketplace_fee_pct);
    const reservePct = parsePercent(form.return_reserve_pct);
    if (form.sale_price_clp.trim() && (sale == null || sale <= 0)) {
      setError("El precio de venta debe ser mayor que cero.");
      return;
    }
    if (ads == null || ads < 0) {
      setError("El gasto de publicidad debe ser un número igual o mayor que cero.");
      return;
    }
    if (feePct == null || reservePct == null) {
      setError("Los cargos y la reserva deben estar entre 0 y 100 %.");
      return;
    }
    const payload: PetCompareInput = {
      name: form.name.trim(),
      category: form.category,
      supplier: form.supplier.trim() || "Dropi",
      supplier_cost_clp: cost,
      supplier_shipping_clp: shipping,
      stock,
      dispatch_days: dispatchDays,
      source_url: form.source_url.trim(),
      query: form.query.trim() || form.name.trim(),
      sale_price_clp: sale,
      marketplace_fee_pct: feePct,
      return_reserve_pct: reservePct,
      advertising_cost_clp: ads,
    };
    setBusy(true);
    try {
      const response = await comparePetProduct(token, payload);
      setResult(response);
      setMessage("Comparación terminada. Revisa la fuente y los datos faltantes antes de decidir.");
    } catch (reason) {
      setError(String(reason));
    } finally {
      setBusy(false);
    }
  }

  const resultTime = result?.market_checked_at
    ? new Date(result.market_checked_at).toLocaleString("es-CL")
    : "";

  return (
    <div className="space-y-5">
      <div className="grid gap-3 md:grid-cols-2">
        <div className="card p-4">
          <p className="text-xs uppercase tracking-widest text-gold-300/60">Proveedor</p>
          <p className="mt-1 font-semibold text-gold-100">Dropi · importación CSV o ficha manual</p>
          <p className="mt-1 text-xs leading-5 text-gold-200/55">
            La conexión API directa todavía no está configurada para tu cuenta. No invento stock, costos ni tiempos.
          </p>
        </div>
        <div className="card p-4">
          <p className="text-xs uppercase tracking-widest text-gold-300/60">Competencia</p>
          <p className="mt-1 font-semibold text-gold-100">Mercado Libre Chile · solo lectura</p>
          <p className="mt-1 text-xs leading-5 text-gold-200/55">
            Busca publicaciones del sitio MLC. Puede que algunos datos, como ventas o disponibilidad, no estén informados.
          </p>
        </div>
      </div>

      <div className="card p-5 md:p-6">
        <div className="mb-5 flex flex-wrap items-start justify-between gap-3">
          <div>
            <h3 className="font-serif text-xl gold-text">Comparar un producto de mascotas</h3>
            <p className="mt-1 max-w-3xl text-sm leading-6 text-gold-200/60">
              Ingresa el costo del proveedor, busca artículos parecidos en Mercado Libre y calcula un escenario. La mediana de competidores es una referencia, no una promesa de venta.
            </p>
          </div>
          <a
            href="/dropi_catalog_template.csv"
            download
            className="rounded-xl border border-gold-500/30 px-3 py-2 text-xs text-gold-200 hover:bg-ink-700"
          >
            Descargar plantilla CSV
          </a>
        </div>

        <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
          <Field label="Nombre del producto" value={form.name} onChange={(v) => set("name", v)} placeholder="Ej.: arenero cerrado para gato" />
          <label className="block text-sm text-gold-200/70">
            Categoría
            <select
              value={form.category}
              onChange={(event) => set("category", event.target.value as PetCategory)}
              className="mt-1 w-full rounded-xl border border-gold-500/20 bg-ink-700/60 px-3 py-2.5 text-sm text-gold-50 outline-none focus:border-gold-400"
            >
              <option value="gatos">Gatos</option>
              <option value="perros">Perros</option>
            </select>
          </label>
          <Field label="Proveedor" value={form.supplier} onChange={(v) => set("supplier", v)} placeholder="Dropi" />
          <Field label="Costo del producto (CLP)" value={form.supplier_cost_clp} onChange={(v) => set("supplier_cost_clp", v)} placeholder="Ej.: 6500" type="number" min="0" step="1" />
          <Field label="Despacho proveedor (CLP) · vacío si no sabes" value={form.supplier_shipping_clp} onChange={(v) => set("supplier_shipping_clp", v)} placeholder="Ej.: 0 si es gratis" type="number" min="0" step="1" />
          <Field label="Stock informado · opcional" value={form.stock} onChange={(v) => set("stock", v)} placeholder="Ej.: 12" type="number" min="0" step="1" />
          <Field label="Días de despacho · opcional" value={form.dispatch_days} onChange={(v) => set("dispatch_days", v)} placeholder="Ej.: 2" type="number" min="0" step="1" />
          <Field label="Precio de venta que quieres evaluar · opcional" value={form.sale_price_clp} onChange={(v) => set("sale_price_clp", v)} placeholder="Vacío = escenario con mediana MLC" type="number" min="1" step="1" />
          <Field label="Comisiones/cargos de venta (%)" value={form.marketplace_fee_pct} onChange={(v) => set("marketplace_fee_pct", v)} placeholder="0 si aún no sabes" type="number" min="0" max="100" step="0.1" />
          <Field label="Reserva para devoluciones/fallas (%)" value={form.return_reserve_pct} onChange={(v) => set("return_reserve_pct", v)} placeholder="0 si aún no sabes" type="number" min="0" max="100" step="0.1" />
          <Field label="Publicidad por venta (CLP)" value={form.advertising_cost_clp} onChange={(v) => set("advertising_cost_clp", v)} placeholder="0 si no aplica" type="number" min="0" step="1" />
          <Field label="Enlace de la ficha del proveedor · opcional" value={form.source_url} onChange={(v) => set("source_url", v)} placeholder="https://…" />
          <Field label="Palabras para buscar en MLC" value={form.query} onChange={(v) => set("query", v)} placeholder="Ej.: arenero cerrado gato" />
        </div>
        <div className="mt-4 flex flex-wrap items-center gap-3">
          <button className="btn-gold" disabled={busy} onClick={compare}>
            {busy ? "Consultando MLC…" : "Comparar con Mercado Libre"}
          </button>
          <button
            className="rounded-xl border border-gold-500/30 px-4 py-2.5 text-sm text-gold-200 hover:bg-ink-700 disabled:opacity-50"
            disabled={busy}
            onClick={() => void saveManualProduct()}
          >
            Guardar ficha proveedor
          </button>
          <p className="text-xs text-gold-200/45">No publica, no crea pedidos y no usa credenciales de producción.</p>
        </div>
        {message && <p className="mt-3 text-sm text-green-300/90">{message}</p>}
        {error && <p className="mt-3 text-sm text-red-300">{error}</p>}
      </div>

      <div className="card p-5 md:p-6">
        <div className="flex flex-wrap items-end justify-between gap-3">
          <div>
            <h3 className="font-serif text-xl gold-text">Catálogo de proveedor</h3>
            <p className="mt-1 text-sm text-gold-200/55">
              Importa una lista CSV o agrega manualmente. El archivo se procesa en tu navegador y se guarda en la base local de la app.
            </p>
          </div>
          <label className="cursor-pointer rounded-xl border border-gold-500/30 px-4 py-2.5 text-sm text-gold-200 hover:bg-ink-700">
            Importar CSV
            <input
              type="file"
              accept=".csv,text/csv"
              className="sr-only"
              onChange={(event) => {
                void handleCsv(event.target.files?.[0]);
                event.currentTarget.value = "";
              }}
            />
          </label>
        </div>
        <p className="mt-3 rounded-lg border border-gold-500/10 bg-ink-900/50 p-3 text-xs leading-5 text-gold-200/60">
          Plantilla esperada: <code>name,category,supplier_cost_clp,supplier_shipping_clp,stock,dispatch_days,source_url,supplier</code>. Categoría: <code>perros</code> o <code>gatos</code>. Si tu CSV de Dropi usa otros encabezados, se pueden ajustar después de ver una muestra sin datos privados.
        </p>
        {loadingCatalog ? (
          <p className="mt-4 text-sm text-gold-200/50">Cargando catálogo…</p>
        ) : catalog.length === 0 ? (
          <p className="mt-4 text-sm text-gold-200/50">Todavía no hay productos importados.</p>
        ) : (
          <div className="mt-4 overflow-x-auto">
            <table className="w-full min-w-[760px] border-collapse text-left text-sm">
              <thead>
                <tr className="border-b border-gold-500/15 text-xs uppercase tracking-wider text-gold-300/55">
                  <th className="px-3 py-2">Producto</th>
                  <th className="px-3 py-2">Categoría</th>
                  <th className="px-3 py-2">Costo</th>
                  <th className="px-3 py-2">Despacho</th>
                  <th className="px-3 py-2">Stock</th>
                  <th className="px-3 py-2">Acciones</th>
                </tr>
              </thead>
              <tbody>
                {catalog.map((item) => (
                  <tr key={item.id} className="border-b border-gold-500/10 text-gold-100/80">
                    <td className="px-3 py-3 font-medium">{item.name}</td>
                    <td className="px-3 py-3 capitalize">{item.category}</td>
                    <td className="px-3 py-3">{formatClp(item.supplier_cost_clp)}</td>
                    <td className="px-3 py-3">{item.supplier_shipping_clp == null ? "Sin dato" : formatClp(item.supplier_shipping_clp)}</td>
                    <td className="px-3 py-3">{item.stock == null ? "Sin dato" : item.stock}</td>
                    <td className="px-3 py-3">
                      <div className="flex gap-2">
                        <button className="rounded-lg border border-gold-500/25 px-2.5 py-1 text-xs text-gold-200 hover:bg-ink-700" onClick={() => chooseCatalogItem(item)}>Analizar</button>
                        <button className="rounded-lg border border-red-400/20 px-2.5 py-1 text-xs text-red-300 hover:bg-red-500/10" onClick={() => void removeCatalogItem(item)}>Quitar</button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {result && (
        <div className="card space-y-4 p-5 md:p-6">
          <div className="flex flex-wrap items-start justify-between gap-3">
            <div>
              <h3 className="font-serif text-xl gold-text">Comparación: {result.product_name}</h3>
              <p className="mt-1 text-xs text-gold-200/55">
                {result.market_source} · {resultTime} · búsqueda: “{result.query}”
              </p>
            </div>
            <span className="rounded-full border border-gold-500/25 px-3 py-1 text-xs capitalize text-gold-200">{result.category}</span>
          </div>

          <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
            <StatCard label="Publicaciones encontradas" value={String(result.competitor_count)} detail="No equivale a ventas" />
            <StatCard label="Mediana de precios MLC" value={formatClp(result.median_competitor_price_clp)} detail="Referencia observada, no recomendación" />
            <StatCard label="Ganancia estimada por unidad" value={formatClp(result.economics.estimated_profit_clp)} detail={result.economics.price_basis === "mediana_competencia_mlc" ? "Escenario usando la mediana MLC" : "Escenario con tu precio"} />
            <StatCard label="Margen estimado" value={result.economics.estimated_margin_pct == null ? "No calculado" : `${result.economics.estimated_margin_pct}%`} detail="Solo con los costos ingresados" />
          </div>

          <div className="rounded-xl border border-gold-500/10 bg-ink-900/50 p-4 text-sm text-gold-200/70">
            <p><b className="text-gold-100">Punto de equilibrio:</b> {formatClp(result.economics.break_even_price_clp)}</p>
            <p className="mt-1"><b className="text-gold-100">Costos incluidos:</b> proveedor {formatClp(result.economics.supplier_cost_clp)}, despacho {formatClp(result.economics.supplier_shipping_clp)}, cargos {formatClp(result.economics.marketplace_fee_clp)}, reserva {formatClp(result.economics.return_reserve_clp)}, publicidad {formatClp(result.economics.advertising_cost_clp)}.</p>
            <p className="mt-1 text-xs">{result.economics.note}</p>
          </div>

          {result.missing_data.length > 0 && (
            <div className="rounded-xl border border-amber-300/20 bg-amber-400/5 p-4">
              <p className="font-semibold text-amber-100">Faltan datos para decidir</p>
              <ul className="mt-2 list-disc space-y-1 pl-5 text-sm text-amber-100/70">
                {result.missing_data.map((item) => <li key={item}>{item}</li>)}
              </ul>
            </div>
          )}

          <p className="rounded-xl border border-gold-500/10 bg-ink-900/50 p-4 text-xs leading-5 text-gold-200/55">{result.disclaimer}</p>

          <div>
            <h4 className="mb-3 font-semibold text-gold-100">Publicaciones comparables</h4>
            {result.competitors.length === 0 ? (
              <p className="text-sm text-gold-200/55">Mercado Libre no devolvió resultados. No se rellenaron con datos de demostración.</p>
            ) : (
              <div className="space-y-2">
                {result.competitors.map((item, index) => (
                  <div key={item.external_code || `${item.url}-${index}`} className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-gold-500/10 bg-ink-900/40 p-3">
                    <div className="min-w-0 flex-1">
                      <p className="font-medium text-gold-100">{item.title}</p>
                      <p className="mt-1 text-xs text-gold-200/45">
                        {item.sold_quantity == null ? "Ventas no informadas" : `${item.sold_quantity} ventas informadas`}
                        {item.available_quantity == null ? "" : ` · disponibilidad indicada: ${item.available_quantity}`}
                      </p>
                    </div>
                    <div className="text-right">
                      <p className="font-semibold text-gold-200">{item.price == null ? "Sin precio" : item.currency_id === "CLP" ? formatClp(item.price) : `${item.currency_id} ${item.price}`}</p>
                      <a href={item.url} target="_blank" rel="noopener noreferrer" className="text-xs text-gold-300 underline">Abrir publicación</a>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
