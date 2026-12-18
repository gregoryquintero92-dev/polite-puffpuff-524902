import type { ReactNode } from "react";

type HowItWorksSectionProps = {
  onNavigate: (section: string) => void;
};

const flow = [
  {
    number: "01",
    title: "Crea tu cuenta o inicia sesión",
    body: "No hay una cuenta predeterminada. Si esta instalación aún no tiene cuentas, la primera que registres queda como owner.",
  },
  {
    number: "02",
    title: "Carga una ficha de proveedor",
    body: "En Dropshipping Chile completa los datos manualmente o importa un CSV. El catálogo queda guardado en la base de datos de YAZ y asociado a tu cuenta. La conexión API directa de Dropi no está configurada.",
  },
  {
    number: "03",
    title: "Busca publicaciones comparables",
    body: "YAZ consulta publicaciones públicas de Mercado Libre Chile (MLC) en modo de solo lectura. Revisa la fuente y la hora de consulta; ventas, stock y otros datos pueden no venir informados.",
  },
  {
    number: "04",
    title: "Revisa el escenario económico",
    body: "Ingresa el precio de venta que quieres probar y tus costos conocidos. Si dejas el precio vacío, la mediana de precios MLC en CLP puede usarse como referencia cuando hay comparables con precio.",
  },
];

function InfoCard({
  title,
  children,
}: {
  title: string;
  children: ReactNode;
}) {
  return (
    <div className="rounded-xl border border-gold-500/10 bg-ink-900/45 p-4">
      <h4 className="font-semibold text-gold-100">{title}</h4>
      <div className="mt-2 text-sm leading-6 text-gold-200/65">{children}</div>
    </div>
  );
}

export default function HowItWorksSection({ onNavigate }: HowItWorksSectionProps) {
  return (
    <div className="space-y-5">
      <section className="card flex flex-wrap items-end justify-between gap-4 p-5 md:p-6">
        <div className="max-w-3xl">
          <p className="text-[11px] uppercase tracking-[0.22em] text-gold-300/60">
            Guía de uso
          </p>
          <h3 className="mt-2 font-serif text-2xl gold-text md:text-3xl">
            Cómo funciona YAZ
          </h3>
          <p className="mt-2 text-sm leading-6 text-gold-200/65">
            YAZ conserva herramientas heredadas de afiliados y añade un flujo para investigar productos de mascotas en Chile. La parte de dropshipping ayuda a ordenar datos y probar escenarios; no ejecuta compras ni ventas por ti.
          </p>
        </div>
        <button
          className="btn-gold"
          onClick={() => onNavigate("Dropshipping Chile")}
        >
          Ir a Dropshipping Chile
        </button>
      </section>

      <section className="grid gap-4 md:grid-cols-2">
        {flow.map((step) => (
          <article key={step.number} className="card flex gap-4 p-5">
            <span className="flex h-10 w-10 shrink-0 items-center justify-center rounded-full border border-gold-400/25 bg-gold-500/10 font-serif text-lg text-gold-200">
              {step.number}
            </span>
            <div>
              <h4 className="font-semibold text-gold-100">{step.title}</h4>
              <p className="mt-2 text-sm leading-6 text-gold-200/60">
                {step.body}
              </p>
            </div>
          </article>
        ))}
      </section>

      <section className="card space-y-4 p-5 md:p-6">
        <div>
          <h3 className="font-serif text-xl gold-text">Qué significa el cálculo</h3>
          <p className="mt-1 text-sm leading-6 text-gold-200/55">
            Es una estimación por unidad basada solo en lo que ingresas. No es una proyección de ventas ni incluye cargos o impuestos que no hayas agregado.
          </p>
        </div>
        <div className="grid gap-3 md:grid-cols-2">
          <InfoCard title="Ganancia y margen estimados">
            Ganancia = precio de venta − producto − despacho proveedor − cargos de venta − reserva para devoluciones/fallas − publicidad. Margen = ganancia ÷ precio de venta.
          </InfoCard>
          <InfoCard title="Punto de equilibrio">
            Se calcula con producto + despacho + publicidad, ajustados por los porcentajes de cargos y reserva. Si falta el despacho del proveedor o los porcentajes suman 100% o más, no se muestra.
          </InfoCard>
          <InfoCard title="Campos que parten en cero">
            En el formulario, comisiones/cargos, reserva y publicidad parten en 0. YAZ los contará como cero: ingresa tus valores reales antes de usar el resultado para decidir.
          </InfoCard>
          <InfoCard title="Mediana MLC">
            Es la mediana de los precios CLP devueltos por esa búsqueda. Resume publicaciones observadas; no confirma ventas, demanda, disponibilidad ni un precio recomendado.
          </InfoCard>
        </div>
        <p className="rounded-lg border border-amber-300/15 bg-amber-400/5 p-3 text-xs leading-5 text-amber-100/75">
          Si no conoces el despacho del proveedor, déjalo vacío: YAZ marcará el dato como faltante y no calculará ganancia, margen ni punto de equilibrio.
        </p>
      </section>

      <section className="grid gap-4 lg:grid-cols-2">
        <div className="card p-5 md:p-6">
          <h3 className="font-serif text-xl gold-text">Importar un CSV</h3>
          <p className="mt-2 text-sm leading-6 text-gold-200/60">
            Descarga la plantilla dentro de Dropshipping Chile. El archivo se procesa en el navegador y los productos válidos se guardan en el catálogo de tu cuenta.
          </p>
          <code className="mt-3 block overflow-x-auto rounded-lg bg-ink-900/75 p-3 text-xs text-gold-200/75">
            name,category,supplier_cost_clp,supplier_shipping_clp,stock,dispatch_days,source_url,supplier
          </code>
          <ul className="mt-3 list-disc space-y-1 pl-5 text-xs leading-5 text-gold-200/50">
            <li>Obligatorios: nombre, categoría (perros/gatos) y costo del proveedor en CLP.</li>
            <li>Despacho, stock, plazo, enlace y nombre del proveedor son opcionales; no inventes datos que no tengas.</li>
            <li>Máximo 5 MB y 500 productos por importación. Si hay filas inválidas, corrígelas y vuelve a importar.</li>
          </ul>
        </div>

        <div className="card p-5 md:p-6">
          <h3 className="font-serif text-xl gold-text">Límites importantes</h3>
          <ul className="mt-3 list-disc space-y-2 pl-5 text-sm leading-6 text-gold-200/65">
            <li>Dropi se carga manualmente o por CSV; su API no está conectada.</li>
            <li>La comparación de Dropshipping Chile solo consulta MLC. Si Mercado Libre no responde, no rellena resultados con productos de demostración.</li>
            <li>YAZ no compra, crea pedidos, cobra pagos ni publica anuncios automáticamente desde este módulo.</li>
            <li>Confirma stock, despacho, comisiones, devoluciones e impuestos con tus fuentes antes de vender.</li>
          </ul>
        </div>
      </section>

      <section className="card space-y-4 p-5 md:p-6">
        <div>
          <h3 className="font-serif text-xl gold-text">Los módulos heredados</h3>
          <p className="mt-1 text-sm leading-6 text-gold-200/55">
            Estas herramientas son de afiliados: no son integraciones de Dropi ni forman parte del cálculo de dropshipping.
          </p>
        </div>
        <div className="grid gap-3 md:grid-cols-2">
          <InfoCard title="Dashboard">
            Muestra métricas y controles del robot de afiliados. El botón “Ejecutar prueba del robot” usa datos de ejemplo, no datos reales de mercado.
          </InfoCard>
          <InfoCard title="Explorador de productos">
            Busca en Mercado Libre primero; si no obtiene resultados, puede mostrar el catálogo DummyJSON con una etiqueta DEMO. Esos productos no representan el mercado chileno.
          </InfoCard>
          <InfoCard title="Conexiones">
            Permite probar credenciales de algunas plataformas de afiliados. Solo quedan conectadas si agregas credenciales válidas; esto no conecta Dropi.
          </InfoCard>
          <InfoCard title="Bandeja y filtro personalizado">
            La bandeja lista oportunidades de afiliados disponibles para tu cuenta. El filtro guarda criterios para las búsquedas del robot de afiliados.
          </InfoCard>
        </div>
        <div className="rounded-xl border border-gold-500/10 bg-ink-900/45 p-4">
          <h4 className="font-semibold text-gold-100">Módulos que siguen preparados</h4>
          <p className="mt-2 text-xs leading-5 text-gold-200/50">
            Inteligencia de tendencias, Oportunidades comerciales, Plataformas afiliadas, Gestor de enlaces, Creative Studio, Calendario editorial, Publicaciones, Campañas, Conversiones, Comisiones, Finanzas, Agentes IA, Automatizaciones, Historial de actividad, Centro de alertas, Configuración y Seguridad muestran “Módulo preparado. Sin datos reales todavía”. El Dashboard sí tiene controles del robot de afiliados, pero la entrada separada Automatizaciones aún no tiene una pantalla funcional.
          </p>
        </div>
      </section>

      <section className="card p-5 md:p-6">
        <h3 className="font-serif text-xl gold-text">Abrir YAZ en tu computador</h3>
        <div className="mt-3 grid gap-3 md:grid-cols-3">
          <InfoCard title="1. Extrae el ZIP">
            Descomprime la carpeta completa. No abras el HTML directamente ni ejecutes el lanzador dentro de la vista previa del ZIP.
          </InfoCard>
          <InfoCard title="2. Inicia la app">
            En Windows, ejecuta <code>Iniciar YAZ AFFILIATE AI.bat</code>. En Linux/macOS, ejecuta <code>python3 run_yaz.py</code>. Se requiere Python 3.10 o superior; la primera preparación necesita internet.
          </InfoCard>
          <InfoCard title="3. Abre el navegador">
            Si no se abre automáticamente, visita <code>http://127.0.0.1:8000</code>. Mantén abierta la ventana del servidor mientras usas YAZ.
          </InfoCard>
        </div>
      </section>
    </div>
  );
}
