import fs from "fs";
import path from "path";
import matter from "gray-matter";
import ReactMarkdown from "react-markdown";
import { notFound } from "next/navigation";

interface BlogPageProps {
  params: Promise<{ slug: string }>;
}

export default async function BlogArticlePage({ params }: BlogPageProps) {
  const { slug } = await params;
  
  // CORRECCIÓN: Apuntamos exactamente a src/articulos
  const carpetaArticulos = path.join(process.cwd(), "src", "articulos");
  const rutaArchivo = path.join(carpetaArticulos, `${slug}.md`);

  // Si el archivo no existe, mandamos un error 404
  if (!fs.existsSync(rutaArchivo)) {
    notFound();
  }

  const contenidoCrudo = fs.readFileSync(rutaArchivo, "utf-8");
  const { content } = matter(contenidoCrudo);

  return (
    <article className="max-w-3xl mx-auto px-4 py-12 prose prose-slate lg:prose-xl">
      <div className="bg-white p-8 rounded-2xl shadow-sm border border-gray-100">
        <ReactMarkdown>{content}</ReactMarkdown>
      </div>
    </article>
  );
}

// Para que Next.js detecte los archivos en la compilación
export async function generateStaticParams() {
  const carpetaArticulos = path.join(process.cwd(), "src", "articulos");
  if (!fs.existsSync(carpetaArticulos)) return [];

  const archivos = fs.readdirSync(carpetaArticulos);
  return archivos
    .filter((archivo) => archivo.endsWith(".md"))
    .map((archivo) => ({
      slug: archivo.replace(".md", ""),
    }));
}