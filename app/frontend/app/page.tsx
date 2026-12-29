import Link from "next/link";

type Curso = {
  id: number;
  nombre: string;
};

export const instant = false;

export default async function Inicio() {
  const respuesta = await fetch("http://127.0.0.1:8000/cursos", {
    cache: "no-store",
  });
  const cursos: Curso[] = await respuesta.json();

  return (
    <main className="p-8">
      <h1 className="text-2xl font-bold">Cursos</h1>
      <ul>
        {cursos.map((curso) => (
          <li key={curso.id}>
            <Link href={`/cursos/${curso.id}`}>{curso.nombre}</Link>
          </li>
        ))}
      </ul>
    </main>
  );
}
