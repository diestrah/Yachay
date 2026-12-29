

type Tema = {
  id: number;
  nombre: string;
};

export const instant = false;

export default async function PaginaTemas({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const { id } = await params;
  const respuesta = await fetch(
    `http://127.0.0.1:8000/cursos/${id}/temas?universidad_id=1`,
    { cache: "no-store" },
  );

  const temas: Tema[] = await respuesta.json();

  return (
    <main className="p-8">
      <h1 className="text-2xl font-bold">Temas</h1>
      <ul>
        {temas.map((tema) => (
          <li key={tema.id}>{tema.nombre}</li>
        ))}
      </ul>
    </main>
  );
}
