import { useEffect, useState } from "react";
import HowItWorksSection from "./components/HowItWorksSection";
import PetDropshippingSection from "./components/PetDropshippingSection";
import {
  connectAccount,
  createAutomation,
  generateCreative,
  generateRealLinks,
  getFilter,
  getHealth,
  getMe,
  getMercadoLibreOAuthStatus,
  getSummary,
  listAccounts,
  listAutomations,
  listInbox,
  login,
  preparePost,
  register,
  runResearch,
  runTick,
  saveFilter,
  searchLive,
  startMercadoLibreOAuth,
  toggleAutomation,
  type Account,
  type Automation,
  type FilterRules,
  type Health,
  type InboxItem,
  type LiveItem,
  type Me,
  type Summary,
} from "./lib/api";

const TOKEN_KEY = "yaz_token";

const NAV = [
  "Dashboard",
  "Cómo funciona",
  "Dropshipping Chile",
  "Inteligencia de tendencias",
  "Explorador de productos",
  "Oportunidades comerciales",
  "Plataformas afiliadas",
  "Gestor de enlaces",
  "Creative Studio",
  "Calendario editorial",
  "Publicaciones",
  "Campañas",
  "Conversiones",
  "Comisiones",
  "Finanzas",
  "Agentes IA",
  "Automatizaciones",
  "Historial de actividad",
  "Centro de alertas",
  "Conexiones",
  "Bandeja de afiliados",
  "Filtro personalizado",
  "Configuración",
  "Seguridad",
];

function useToken() {
  const [token, setToken] = useState<string | null>(() => localStorage.getItem(TOKEN_KEY));
  const save = (t: string | null) => {
    if (t) localStorage.setItem(TOKEN_KEY, t);
    else localStorage.removeItem(TOKEN_KEY);
    setToken(t);
  };
  return { token, save };
}

function Stat({ label, value }: { label: string; value: string | number }) {
  return (
    <div className="card p-5">
      <p className="text-xs uppercase tracking-widest text-gold-300/70">{label}</p>
      <p className="mt-2 font-serif text-3xl gold-text">{value}</p>
    </div>
  );
}

function Empty({ section }: { section: string }) {
  return (
    <div className="card p-8 text-center">
      <p className="font-serif text-2xl gold-text">{section}</p>
      <p className="mt-2 text-sm text-gold-200/60">
        Módulo preparado. Sin datos reales todavía — no se muestran cifras ficticias.
      </p>
    </div>
  );
}

function RobotControl({ token, onChanged }: { token: string; onChanged: () => void }) {
  const [auto, setAuto] = useState<Automation | null>(null);
  const [killed, setKilled] = useState(false);
  const [busy, setBusy] = useState(false);
  const [msg, setMsg] = useState("");

  async function load() {
    const data = await listAutomations(token);
    setKilled(data.killed);
    setAuto(data.automations[0] ?? null);
  }
  useEffect(() => {
    load().catch(() => setAuto(null));
  }, [token]);

  async function start() {
    setBusy(true);
    setMsg("");
    try {
      let a = auto;
      if (!a) a = await createAutomation(token, 15);
      await toggleAutomation(token, a.id, true);
      await load();
      setMsg("Robot iniciado. Revisará tendencias cada 15 min.");
      onChanged();
    } catch (e) {
      setMsg(String(e));
    } finally {
      setBusy(false);
    }
  }

  async function stop() {
    if (!auto) return;
    setBusy(true);
    try {
      await toggleAutomation(token, auto.id, false);
      await load();
      setMsg("Robot detenido.");
    } catch (e) {
      setMsg(String(e));
    } finally {
      setBusy(false);
    }
  }

  async function now() {
    setBusy(true);
    try {
      const r = await runTick(token);
      setMsg(`Revisión ejecutada: ${r.ran} automatización(es).`);
      await load();
      onChanged();
    } catch (e) {
      setMsg(String(e));
    } finally {
      setBusy(false);
    }
  }

  async function realLinks() {
    setBusy(true);
    try {
      const r = await generateRealLinks(token);
      setMsg(
        r.created > 0
          ? `Links reales generados: ${r.created} (${r.campaign ?? "Temu"}).`
          : r.note ?? "No se generaron links reales.",
      );
      onChanged();
    } catch (e) {
      setMsg(String(e));
    } finally {
      setBusy(false);
    }
  }

  const running = !!auto?.enabled && !killed;
  return (
    <div className="card p-6">
      <div className="flex items-center justify-between">
        <div>
          <h3 className="font-serif text-xl gold-text">Robot de afiliados</h3>
          <p className="text-sm text-gold-200/60">
            Estado:{" "}
            <b className={running ? "text-green-400" : "text-gold-300"}>
              {killed ? "DETENIDO (emergencia)" : running ? "EN MARCHA" : "DETENIDO"}
            </b>
          </p>
        </div>
        <span
          className={`h-4 w-4 rounded-full ${running ? "bg-green-400" : "bg-gold-600"}`}
        />
      </div>
      <div className="mt-4 flex flex-wrap gap-3">
        <button className="btn-gold" disabled={busy || running} onClick={start}>
          ▶ Iniciar robot
        </button>
        <button
          className="rounded-xl border border-gold-500/30 px-4 py-2.5 text-gold-200 hover:bg-ink-700 disabled:opacity-50"
          disabled={busy || !running}
          onClick={stop}
        >
          ■ Detener
        </button>
        <button
          className="rounded-xl border border-gold-500/30 px-4 py-2.5 text-gold-200 hover:bg-ink-700 disabled:opacity-50"
          disabled={busy}
          onClick={now}
        >
          ⟳ Revisar ahora
        </button>
        <button
          className="rounded-xl border border-gold-500/30 px-4 py-2.5 text-gold-200 hover:bg-ink-700 disabled:opacity-50"
          disabled={busy}
          onClick={realLinks}
        >
          🔗 Generar links reales
        </button>
      </div>
      {msg && <p className="mt-3 text-sm text-gold-200/80">{msg}</p>}
    </div>
  );
}

function DashboardSection({ token }: { token: string }) {
  const [summary, setSummary] = useState<Summary | null>(null);
  const [error, setError] = useState("");
  const [log, setLog] = useState<string[]>([]);
  const [busy, setBusy] = useState(false);

  async function refresh() {
    const s = await getSummary(token);
    setSummary(s);
  }

  useEffect(() => {
    refresh().catch((e) => setError(String(e)));
  }, [token]);

  async function runDemo() {
    setBusy(true);
    setError("");
    setLog([]);
    try {
      setLog((l) => [...l, "1) 🤖 Buscando producto de prueba…"]);
      const r = await runResearch(token);
      setLog((l) => [...l, `   → ${r.selected} seleccionado, ${r.discarded} descartado`]);

      setLog((l) => [...l, "2) ✍️  Escribiendo el anuncio…"]);
      const c = await generateCreative(token);
      setLog((l) => [...l, "   → Anuncio generado:"]);
      setLog((l) => [...l, `   “${c.content}”`]);

      setLog((l) => [...l, "3) 🔗 Preparando enlace y publicación…"]);
      const p = await preparePost(token);
      setLog((l) => [...l, `   → Modo: ${p.mode}`]);
      setLog((l) => [...l, `   Paquete listo: ${p.package}`]);

      await refresh();
      setLog((l) => [...l, "✅ Prueba de demostración completada. Los datos usados fueron de ejemplo, no datos de mercado."]);
    } catch (e) {
      setError(String(e));
    } finally {
      setBusy(false);
    }
  }

  if (error) return <p className="text-red-400">{error}</p>;
  if (!summary) return <p className="text-gold-200/60">Cargando…</p>;
  return (
    <div className="space-y-6">
      <RobotControl token={token} onChanged={refresh} />
      <div className="grid grid-cols-2 gap-4 md:grid-cols-3">
        <Stat label="Productos analizados" value={summary.products_analyzed} />
        <Stat label="Enlaces de afiliado" value={summary.affiliate_links} />
        <Stat label="Conversiones" value={summary.conversions} />
        <Stat label="Comisión pendiente" value={`$${summary.commission_pending}`} />
        <Stat label="Comisión aprobada" value={`$${summary.commission_approved}`} />
        <Stat label="Tareas en cola" value={summary.tasks_queued} />
      </div>

      <div className="card p-6">
        <h3 className="font-serif text-xl gold-text">Prueba del robot</h3>
        <p className="mb-4 text-sm text-gold-200/60">
          Pulsa el botón y mira cómo el robot busca, escribe y prepara todo, paso a paso.
        </p>
        <button className="btn-gold" disabled={busy} onClick={runDemo}>
          {busy ? "Trabajando…" : "▶ Ejecutar prueba del robot"}
        </button>

        {log.length > 0 && (
          <div className="mt-4 space-y-1 rounded-xl bg-ink-900/70 p-4 font-mono text-sm text-gold-100">
            {log.map((line, i) => (
              <p key={i}>{line}</p>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}

function ConnectionsSection({ token }: { token: string }) {
  const [accounts, setAccounts] = useState<Account[] | null>(null);
  const [mlOAuthConfigured, setMlOAuthConfigured] = useState<boolean | null>(null);
  const [error, setError] = useState("");
  const [tokenInput, setTokenInput] = useState("");
  const [hmId, setHmId] = useState("");
  const [hmSecret, setHmSecret] = useState("");
  const [aliKey, setAliKey] = useState("");
  const [aliSecret, setAliSecret] = useState("");
  const [aliTrack, setAliTrack] = useState("");
  const [tmSid, setTmSid] = useState("");
  const [tmToken, setTmToken] = useState("");
  const [busy, setBusy] = useState(false);
  const [msg, setMsg] = useState("");

  async function load() {
    const [a, oauth] = await Promise.all([
      listAccounts(token),
      getMercadoLibreOAuthStatus(token),
    ]);
    setAccounts(a);
    setMlOAuthConfigured(oauth.configured);
  }
  useEffect(() => {
    load().catch((e) => setError(String(e)));
  }, [token]);

  async function connectML() {
    setBusy(true);
    setMsg("");
    setError("");
    try {
      const r = await connectAccount(token, "mercadolibre", {
        access_token: tokenInput.trim(),
      });
      setMsg(
        r.status === "connected"
          ? "MercadoLibre conectado y verificado ✅"
          : `No conectado: ${r.note ?? "token inválido"}`
      );
      setTokenInput("");
      await load();
    } catch (e) {
      setError(String(e));
    } finally {
      setBusy(false);
    }
  }

  async function authorizeMercadoLibre() {
    setBusy(true);
    setMsg("");
    setError("");
    try {
      const result = await startMercadoLibreOAuth(token);
      window.location.assign(result.authorization_url);
    } catch (e) {
      setError(String(e));
      setBusy(false);
    }
  }

  async function connectHotmart() {
    setBusy(true);
    setMsg("");
    setError("");
    try {
      const r = await connectAccount(token, "hotmart", {
        client_id: hmId.trim(),
        client_secret: hmSecret.trim(),
      });
      setMsg(
        r.status === "connected"
          ? "Hotmart conectado y verificado ✅"
          : `No conectado: ${r.note ?? "credenciales inválidas"}`
      );
      setHmId("");
      setHmSecret("");
      await load();
    } catch (e) {
      setError(String(e));
    } finally {
      setBusy(false);
    }
  }

  async function connectAliExpress() {
    setBusy(true);
    setMsg("");
    setError("");
    try {
      const r = await connectAccount(token, "aliexpress", {
        app_key: aliKey.trim(),
        app_secret: aliSecret.trim(),
        tracking_id: aliTrack.trim(),
      });
      setMsg(
        r.status === "connected"
          ? "AliExpress conectado y verificado ✅"
          : `No conectado: ${r.note ?? "credenciales inválidas"}`
      );
      setAliKey("");
      setAliSecret("");
      setAliTrack("");
      await load();
    } catch (e) {
      setError(String(e));
    } finally {
      setBusy(false);
    }
  }

  async function connectTemu() {
    setBusy(true);
    setMsg("");
    setError("");
    try {
      const r = await connectAccount(token, "temu", {
        account_sid: tmSid.trim(),
        auth_token: tmToken.trim(),
      });
      setMsg(
        r.status === "connected"
          ? "Temu (Impact) conectado y verificado ✅"
          : `No conectado: ${r.note ?? "credenciales inválidas"}`
      );
      setTmSid("");
      setTmToken("");
      await load();
    } catch (e) {
      setError(String(e));
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="space-y-6">
      <div className="card max-w-xl p-6">
        <h3 className="font-serif text-xl gold-text">Conectar Temu (Impact)</h3>
        <p className="mb-3 mt-1 text-sm text-gold-200/70">
          Temu se gestiona vía Impact. Pega tu <b>Account SID</b> y{" "}
          <b>AuthToken</b> de Impact (se verifican de verdad y se guardan
          cifrados).
        </p>
        <div className="space-y-3">
          <input
            className="w-full rounded-xl border border-gold-500/20 bg-ink-700/60 px-4 py-2.5 outline-none focus:border-gold-400"
            placeholder="Account SID"
            value={tmSid}
            onChange={(e) => setTmSid(e.target.value)}
          />
          <input
            className="w-full rounded-xl border border-gold-500/20 bg-ink-700/60 px-4 py-2.5 outline-none focus:border-gold-400"
            placeholder="AuthToken"
            type="password"
            value={tmToken}
            onChange={(e) => setTmToken(e.target.value)}
          />
          <button
            className="btn-gold"
            disabled={busy || !tmSid.trim() || !tmToken.trim()}
            onClick={connectTemu}
          >
            {busy ? "Verificando…" : "Probar y conectar Temu"}
          </button>
        </div>
      </div>

      <div className="card max-w-xl p-6">
        <h3 className="font-serif text-xl gold-text">Conectar AliExpress</h3>
        <p className="mb-3 mt-1 text-sm text-gold-200/70">
          Pega tu <b>App Key</b>, <b>App Secret</b> y <b>Tracking ID</b> de
          AliExpress (se verifican de verdad y se guardan cifrados).
        </p>
        <div className="space-y-3">
          <input
            className="w-full rounded-xl border border-gold-500/20 bg-ink-700/60 px-4 py-2.5 outline-none focus:border-gold-400"
            placeholder="App Key"
            value={aliKey}
            onChange={(e) => setAliKey(e.target.value)}
          />
          <input
            className="w-full rounded-xl border border-gold-500/20 bg-ink-700/60 px-4 py-2.5 outline-none focus:border-gold-400"
            placeholder="App Secret"
            type="password"
            value={aliSecret}
            onChange={(e) => setAliSecret(e.target.value)}
          />
          <input
            className="w-full rounded-xl border border-gold-500/20 bg-ink-700/60 px-4 py-2.5 outline-none focus:border-gold-400"
            placeholder="Tracking ID (opcional, ej. default)"
            value={aliTrack}
            onChange={(e) => setAliTrack(e.target.value)}
          />
          <button
            className="btn-gold"
            disabled={busy || !aliKey.trim() || !aliSecret.trim()}
            onClick={connectAliExpress}
          >
            {busy ? "Verificando…" : "Probar y conectar AliExpress"}
          </button>
        </div>
      </div>

      <div className="card max-w-xl p-6">
        <h3 className="font-serif text-xl gold-text">Conectar Hotmart</h3>
        <p className="mb-3 mt-1 text-sm text-gold-200/70">
          Pega tu <b>Client ID</b> y <b>Client Secret</b> de Hotmart (se
          verifican de verdad y se guardan cifrados).
        </p>
        <div className="space-y-3">
          <input
            className="w-full rounded-xl border border-gold-500/20 bg-ink-700/60 px-4 py-2.5 outline-none focus:border-gold-400"
            placeholder="Client ID"
            value={hmId}
            onChange={(e) => setHmId(e.target.value)}
          />
          <input
            className="w-full rounded-xl border border-gold-500/20 bg-ink-700/60 px-4 py-2.5 outline-none focus:border-gold-400"
            placeholder="Client Secret"
            type="password"
            value={hmSecret}
            onChange={(e) => setHmSecret(e.target.value)}
          />
          <button
            className="btn-gold"
            disabled={busy || !hmId.trim() || !hmSecret.trim()}
            onClick={connectHotmart}
          >
            {busy ? "Verificando…" : "Probar y conectar Hotmart"}
          </button>
        </div>
      </div>

      <div className="card max-w-xl p-6">
        <h3 className="font-serif text-xl gold-text">Conectar MercadoLibre</h3>
        <p className="mb-3 mt-1 text-sm text-gold-200/70">
          Autoriza tu cuenta con OAuth. YAZ intercambia el código en el backend y
          guarda los tokens cifrados; nunca los muestra en esta pantalla.
        </p>
        <button
          className="btn-gold mb-4"
          disabled={busy || mlOAuthConfigured !== true}
          onClick={authorizeMercadoLibre}
        >
          {busy ? "Conectando…" : "Autorizar con Mercado Libre"}
        </button>
        {mlOAuthConfigured === false && (
          <p className="mb-3 text-sm text-gold-200/70">
            OAuth aún no está configurado en el backend. Se habilitará cuando se
            despliegue el callback HTTPS y se carguen las credenciales en el servidor.
          </p>
        )}
        <p className="mb-2 text-xs text-gold-200/60">
          Alternativa local: también puedes verificar un access token manualmente.
        </p>
        <div className="flex gap-3">
          <input
            className="flex-1 rounded-xl border border-gold-500/20 bg-ink-700/60 px-4 py-2.5 outline-none focus:border-gold-400"
            placeholder="Access Token (APP_USR-...)"
            value={tokenInput}
            onChange={(e) => setTokenInput(e.target.value)}
          />
          <button className="btn-gold" disabled={busy || !tokenInput.trim()} onClick={connectML}>
            {busy ? "Verificando…" : "Probar y conectar"}
          </button>
        </div>
        {msg && <p className="mt-2 text-sm text-gold-200/80">{msg}</p>}
        {error && <p className="mt-2 text-sm text-red-400">{error}</p>}
      </div>

      {accounts && accounts.length > 0 && (
        <div className="space-y-3">
          {accounts.map((a) => (
            <div key={a.id} className="card flex items-center justify-between p-4">
              <span className="font-medium">{a.platform}</span>
              <span className="rounded-full border border-gold-500/30 px-3 py-1 text-xs text-gold-200">
                {a.status}
              </span>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

function InboxSection({ token }: { token: string }) {
  const [items, setItems] = useState<InboxItem[] | null>(null);
  const [error, setError] = useState("");
  useEffect(() => {
    listInbox(token).then(setItems).catch((e) => setError(String(e)));
  }, [token]);
  if (error) return <p className="text-red-400">{error}</p>;
  if (!items) return <p className="text-gold-200/60">Cargando…</p>;
  if (items.length === 0)
    return (
      <Empty section="Bandeja de afiliados" />
    );
  return (
    <div className="space-y-3">
      {items.map((it) => (
        <div key={it.id} className="card p-4">
          <div className="flex items-center justify-between">
            <span className="font-medium">{it.title}</span>
            <span className="rounded-full border border-gold-500/30 px-3 py-1 text-xs text-gold-200">
              score {it.score}
            </span>
          </div>
          <p className="mt-1 text-xs text-gold-200/60">{it.platform}</p>
          <a
            href={it.affiliate_url}
            target="_blank"
            rel="noopener noreferrer"
            className="mt-2 block break-all font-mono text-xs text-gold-300 underline hover:text-gold-200"
          >
            {it.affiliate_url}
          </a>
        </div>
      ))}
    </div>
  );
}

function LiveSearchSection({ token }: { token: string }) {
  const [q, setQ] = useState("arenero gato");
  const [items, setItems] = useState<LiveItem[] | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [source, setSource] = useState("");

  async function run() {
    setBusy(true);
    setError("");
    try {
      const r = await searchLive(token, q);
      setItems(r.items);
      setSource(r.source);
    } catch (e) {
      setError(String(e));
    } finally {
      setBusy(false);
    }
  }

  const sourceLabel = source === "mercadolibre_mlc"
    ? "Mercado Libre Chile (MLC)"
    : source === "dummyjson_demo"
      ? "DEMO DummyJSON — no es mercado chileno"
      : source;
  const formatClp = (value: number) => new Intl.NumberFormat("es-CL", { style: "currency", currency: "CLP", maximumFractionDigits: 0 }).format(value);

  return (
    <div className="space-y-4">
      <div className="card p-5">
        <p className="mb-2 text-sm text-gold-200/70">
          Buscador heredado de Mercado Libre. Si la API no responde, puede mostrar una fuente de demostración claramente identificada. Para comparar Dropi y competencia, usa “Dropshipping Chile”.
        </p>
        <div className="flex gap-3">
          <input
            className="flex-1 rounded-xl border border-gold-500/20 bg-ink-700/60 px-4 py-2.5 outline-none focus:border-gold-400"
            value={q}
            onChange={(e) => setQ(e.target.value)}
            placeholder="¿Qué buscar? (ej. arenero gato, cama perro)"
          />
          <button className="btn-gold" disabled={busy} onClick={run}>
            {busy ? "Buscando…" : "🔎 Buscar real"}
          </button>
        </div>
        {error && <p className="mt-2 text-sm text-red-400">{error}</p>}
      </div>

      {items && items.length === 0 && (
        <p className="text-gold-200/60">Sin resultados para “{q}”.</p>
      )}
      {items && items.length > 0 && (
        <div className="space-y-3">
          <p className={`text-xs ${source === "dummyjson_demo" ? "text-amber-200/80" : "text-gold-200/50"}`}>
            {items.length} resultados · fuente: {sourceLabel}
          </p>
          {items.map((it) => (
            <div key={it.id} className="card p-4">
              <div className="flex items-center justify-between gap-3">
                <span className="font-medium">{it.title}</span>
                <span className="whitespace-nowrap text-gold-300">
                  {it.currency_id === "CLP" ? formatClp(it.price) : `${it.currency_id || "Moneda no informada"} ${it.price.toLocaleString()}`}
                </span>
              </div>
              <p className="mt-1 text-xs text-gold-200/50">
                {it.sold_quantity == null ? "ventas no informadas" : `${it.sold_quantity} ventas informadas`} · score orientativo (no valida margen)
              </p>
              <a
                href={it.url}
                target="_blank"
                rel="noreferrer"
                className="mt-2 block break-all font-mono text-xs text-gold-400 underline"
              >
                {it.url}
              </a>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

function FilterSection({ token }: { token: string }) {
  const [rules, setRules] = useState<FilterRules | null>(null);
  const [msg, setMsg] = useState("");
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    getFilter(token).then(setRules).catch((e) => setMsg(String(e)));
  }, [token]);

  function set<K extends keyof FilterRules>(k: K, v: FilterRules[K]) {
    setRules((r) => (r ? { ...r, [k]: v } : r));
  }

  async function save() {
    if (!rules) return;
    setBusy(true);
    setMsg("");
    try {
      const saved = await saveFilter(token, rules);
      setRules(saved);
      setMsg("Filtro guardado. El robot lo aplicará en la próxima búsqueda.");
    } catch (e) {
      setMsg(String(e));
    } finally {
      setBusy(false);
    }
  }

  if (!rules) return <p className="text-gold-200/60">Cargando…</p>;

  const num = (k: keyof FilterRules, label: string) => (
    <label className="block text-sm text-gold-200/70">
      {label}
      <input
        type="number"
        className="mt-1 w-full rounded-xl border border-gold-500/20 bg-ink-700/60 px-3 py-2 outline-none focus:border-gold-400"
        value={rules[k] as number}
        onChange={(e) => set(k, Number(e.target.value) as never)}
      />
    </label>
  );

  return (
    <div className="card max-w-xl space-y-4 p-6">
      <p className="text-sm text-gold-200/70">
        Filtra lo que el robot trae: enlaces verificables, comisiones razonables,
        precio tope y productos en tendencia. Ajusta y guarda cuando quieras.
      </p>
      <div className="grid grid-cols-2 gap-4">
        {num("min_price", "Precio mínimo")}
        {num("max_price", "Precio máximo (evita cursos carísimos)")}
        {num("min_sold", "Mín. vendidos (tendencia)")}
        {num("min_score", "Score mínimo")}
        {num("commission_min", "Comisión mínima %")}
        {num("commission_max", "Comisión máxima % (razonable)")}
      </div>
      <label className="flex items-center gap-2 text-sm text-gold-200/70">
        <input
          type="checkbox"
          checked={rules.require_verifiable}
          onChange={(e) => set("require_verifiable", e.target.checked)}
        />
        Exigir enlaces verificables
      </label>
      <button className="btn-gold" disabled={busy} onClick={save}>
        {busy ? "Guardando…" : "Guardar filtro"}
      </button>
      {msg && <p className="text-sm text-gold-200/80">{msg}</p>}
    </div>
  );
}

function Auth({ onAuth }: { onAuth: (t: string) => void }) {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function submit(mode: "login" | "register") {
    setError("");
    if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email)) {
      setError("Usa un correo válido, por ejemplo nombre@correo.cl.");
      return;
    }
    if (password.length < 6) {
      setError("La contraseña debe tener al menos 6 caracteres");
      return;
    }
    setBusy(true);
    try {
      const t = mode === "login" ? await login(email, password) : await register(email, password);
      onAuth(t);
    } catch (e) {
      setError(String(e));
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="flex min-h-screen items-center justify-center p-6">
      <div className="card w-full max-w-sm p-8">
        <h1 className="mb-1 font-serif text-3xl gold-text">YAZ AFFILIATE AI</h1>
        <p className="mb-6 text-sm text-gold-200/60">
          Acceso a la plataforma. La primera cuenta registrada es <b>owner</b>.
        </p>
        <input
          className="mb-3 w-full rounded-xl border border-gold-500/20 bg-ink-700/60 px-4 py-2.5 outline-none focus:border-gold-400"
          placeholder="Email"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
        />
        <input
          className="mb-3 w-full rounded-xl border border-gold-500/20 bg-ink-700/60 px-4 py-2.5 outline-none focus:border-gold-400"
          placeholder="Contraseña"
          type="password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
        />
        {error && <p className="mb-3 text-sm text-red-400">{error}</p>}
        <div className="flex gap-3">
          <button className="btn-gold flex-1" disabled={busy} onClick={() => submit("login")}>
            Entrar
          </button>
          <button
            className="flex-1 rounded-xl border border-gold-500/30 px-4 py-2.5 text-gold-200 hover:bg-ink-700"
            disabled={busy}
            onClick={() => submit("register")}
          >
            Crear cuenta
          </button>
        </div>
      </div>
    </div>
  );
}

function Shell({ token, onLogout }: { token: string; onLogout: () => void }) {
  const [section, setSection] = useState(NAV[0]);
  const [me, setMe] = useState<Me | null>(null);
  useEffect(() => {
    getMe(token).then(setMe).catch(() => setMe(null));
  }, [token]);

  return (
    <div className="flex min-h-screen">
      <aside className="w-64 shrink-0 border-r border-gold-500/10 bg-ink-900/60 p-5">
        <h1 className="font-serif text-xl gold-text">YAZ AFFILIATE AI</h1>
        <p className="mb-4 text-[11px] uppercase tracking-widest text-gold-300/50">
          {me?.role ?? "…"}
        </p>
        <nav className="max-h-[80vh] space-y-1 overflow-y-auto pr-1">
          {NAV.map((item) => (
            <button
              key={item}
              onClick={() => setSection(item)}
              className={`block w-full rounded-lg px-3 py-1.5 text-left text-sm transition ${
                section === item
                  ? "bg-gold-500/15 text-gold-100"
                  : "text-gold-200/70 hover:bg-ink-700"
              }`}
            >
              {item}
            </button>
          ))}
        </nav>
        <button
          onClick={onLogout}
          className="mt-4 w-full rounded-lg border border-gold-500/20 px-3 py-1.5 text-sm text-gold-200/70 hover:bg-ink-700"
        >
          Cerrar sesión
        </button>
      </aside>

      <main className="flex-1 p-8">
        <header className="mb-8 flex items-end justify-between">
          <div>
            <h2 className="font-serif text-3xl gold-text">{section}</h2>
            <p className="text-sm text-gold-200/50">
              Dropshipping y marketing para mascotas · Chile
            </p>
          </div>
          <span className="rounded-full border border-gold-500/30 px-3 py-1 text-xs text-gold-200">
            MVP
          </span>
        </header>

        {section === "Dashboard" && <DashboardSection token={token} />}
        {section === "Cómo funciona" && (
          <HowItWorksSection onNavigate={setSection} />
        )}
        {section === "Dropshipping Chile" && <PetDropshippingSection token={token} />}
        {section === "Conexiones" && <ConnectionsSection token={token} />}
        {section === "Bandeja de afiliados" && <InboxSection token={token} />}
        {section === "Explorador de productos" && <LiveSearchSection token={token} />}
        {section === "Filtro personalizado" && <FilterSection token={token} />}
        {![
          "Dashboard",
          "Cómo funciona",
          "Dropshipping Chile",
          "Conexiones",
          "Bandeja de afiliados",
          "Explorador de productos",
          "Filtro personalizado",
        ].includes(section) && <Empty section={section} />}
      </main>
    </div>
  );
}

export default function App() {
  const { token, save } = useToken();
  const [health, setHealth] = useState<Health | null>(null);
  const [failed, setFailed] = useState(false);

  useEffect(() => {
    getHealth().then(setHealth).catch(() => setFailed(true));
  }, []);

  if (failed)
    return (
      <div className="flex min-h-screen items-center justify-center text-red-400">
        No se puede conectar con el backend (puerto 8000).
      </div>
    );
  if (!health)
    return (
      <div className="flex min-h-screen items-center justify-center text-gold-200/70">
        Conectando con el backend…
      </div>
    );
  if (!token) return <Auth onAuth={save} />;
  return <Shell token={token} onLogout={() => save(null)} />;
}