import fs from "fs";
import path from "path";
import Link from "next/link";

export default function Home() {
  // Apuntamos a la ruta correcta dentro de src/articulos
  const carpetaArticulos = path.join(process.cwd(), "src", "articulos");
  
  // Leemos los archivos
  const archivos = fs.existsSync(carpetaArticulos) ? fs.readdirSync(carpetaArticulos) : [];
  const slugs = archivos.filter(f => f.endsWith(".md")).map(f => f.replace(".md", ""));

  return (
    <main className="max-w-4xl mx-auto p-12">
      <h1 className="text-4xl font-bold mb-8">Mi Blog SEO Automático</h1>
      <div className="grid gap-4">
        {slugs.length > 0 ? (
          slugs.map((slug) => (
            <Link
              key={slug}
              href={`/blog/${slug}`}
              className="p-6 border rounded-xl hover:bg-gray-50 transition-colors block text-xl font-medium"
            >
              {slug.replace(/_/g, " ").toUpperCase()}
            </Link>
          ))
        ) : (
          <p>Aún no hay artículos generados. ¡Ejecutá tu script de Python!</p>
        )}
      </div>
    </main>
  );
}